"""N2b fair versions of the N2 'why' tests, so a pattern isn't just 'the better team on the day':
 1. Favourite vs underdog: big-game lane result vs own normal, MINUS the same split in normal games (difference in
    differences). Favourites' laners are ahead in every game, big or not.
 2. The moment (knockout series, game 2 onwards): lane result vs own normal, controlling for how the series has gone
    so far (the player's own lane in the earlier games and the team's gold at 15 in the earlier games), so a team that
    is facing elimination because it's having a bad day doesn't count as 'pressure'.
    Plus the team-result version against the learning null (M3): closing out vs facing elimination vs deciders.
 3. WHO, fairer: big minus normal within the same player AND year (meta and form held fixed), then averaged over
    the player's years (weights = big games). Split-half reliability by alternating years' games."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
rng = np.random.default_rng(182)
P = n0.load()
tk = P.drop_duplicates(["GameId", "Team"])[["GameId", "Team", "team_kills"]]
P = P.merge(tk.rename(columns={"Team": "opp_team", "team_kills": "team_deaths"}), on=["GameId", "opp_team"], how="left")
P = P[P.lane_res.notna()].copy()
P["dshare"] = np.where(P.team_deaths > 0, P.deaths / P.team_deaths, np.nan)
P["big"] = (P.playoff | P.intl).astype(int)
own = P[P.big == 0].groupby(["player", "year"]).agg(own_normal=("lane_res", "mean"), own_d=("dshare", "mean"), own_dmg=("damageshare", "mean"))
P = P.join(own, on=["player", "year"])
P["vs_own"] = P.lane_res - P.own_normal
P["fav"] = np.where(P.exp >= 0.6, "favourite", np.where(P.exp <= 0.4, "underdog", "even"))
def bm(x):
    x = x.dropna().values; bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(1000)]
    return dict(mean=round(float(x.mean()), 1), ci=[round(float(v), 1) for v in np.percentile(bs, [2.5, 97.5])], games=len(x))
out = {}
# 1. favourite DiD (normal-game residual vs own normal is by construction ~0 on average, so use raw lane_res for both)
tab = {}
for f in ("favourite", "even", "underdog"):
    a = P[(P.fav == f) & (P.big == 1)].lane_res; b = P[(P.fav == f) & (P.big == 0)].lane_res
    did = []
    for _ in range(800):
        did.append(a.sample(frac=1, replace=True).mean() - b.sample(frac=1, replace=True).mean())
    tab[f] = dict(big=round(a.mean()), normal=round(b.mean()), big_minus_normal=round(a.mean() - b.mean()), ci=[round(float(v)) for v in np.percentile(did, [2.5, 97.5])])
out["favourite_did"] = tab
# 2. the moment, controlling for the series so far
K = P[(P.big == 1) & (P.need >= 2) & P.own_normal.notna()].sort_values("t").copy()
K["k"] = K.groupby(["MatchId", "player"]).cumcount()
K["prev_res"] = K.groupby(["MatchId", "player"]).vs_own.transform(lambda s: s.shift().expanding().mean())
tg = K.drop_duplicates(["MatchId", "GameId", "Team"])[["MatchId", "GameId", "Team", "t", "team_gd15"]].sort_values("t")
tg["prev_team_gd"] = tg.groupby(["MatchId", "Team"]).team_gd15.transform(lambda s: s.shift().expanding().mean())
K = K.merge(tg[["GameId", "Team", "prev_team_gd"]], on=["GameId", "Team"], how="left")
K = K[(K.k >= 1) & K.prev_res.notna() & K.prev_team_gd.notna()].copy()
K["moment"] = np.select([(K.match_point == 1) & (K.facing_elim == 0), (K.facing_elim == 1) & (K.match_point == 0), (K.facing_elim == 1) & (K.match_point == 1)],
                        ["closing_out", "facing_elim", "decider"], "neither")
m = smf.ols("vs_own ~ prev_res + I(prev_team_gd/1000) + C(moment, Treatment('neither'))", data=K).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(K.MatchId)[0]})
out["moment_lane_controlled"] = {k.replace("C(moment, Treatment('neither'))[T.", "").rstrip("]"): dict(gold=round(float(v)), ci=[round(float(x)) for x in m.conf_int().loc[k]])
                                 for k, v in m.params.items()}
out["moment_lane_controlled"]["games"] = int(m.nobs)
out["moment_lane_raw"] = {k: bm(d.vs_own) for k, d in K.groupby("moment")}
# team results vs the learning null (M3 file: one row per game from team a's view; wa/wb = wins before the game)
S = pd.read_csv("series_games_with_learning_null.csv.gz")
S["need_a"] = S.need
rows = []
for side in ("a", "b"):
    y = S.y if side == "a" else 1 - S.y; p = S.p_learn if side == "a" else 1 - S.p_learn; pe = S.p_elo if side == "a" else 1 - S.p_elo
    w_me, w_op = (S.wa, S.wb) if side == "a" else (S.wb, S.wa)
    mo = np.select([(w_me == S.need - 1) & (w_op < S.need - 1), (w_op == S.need - 1) & (w_me < S.need - 1), (w_me == S.need - 1) & (w_op == S.need - 1)],
                   ["closing_out", "facing_elim", "decider"], "neither")
    rows.append(pd.DataFrame(dict(sid=S.sid, y=y, p_learn=p, p_elo=pe, moment=mo, need=S.need)))
R = pd.concat(rows); R = R[R.moment != "decider"].copy()
R["res"] = R.y - R.p_learn
res = {}
for mo_, d in R.groupby("moment"):
    sids = d.sid.unique(); g = d.groupby("sid").res.sum(); n = d.groupby("sid").size()
    bs = []
    for _ in range(800):
        s = rng.choice(sids, len(sids)); bs.append(g.reindex(s).sum() / n.reindex(s).sum())
    res[mo_] = dict(games=len(d), won=round(100 * d.y.mean(), 1), learning_expected=round(100 * d.p_learn.mean(), 1), elo_expected=round(100 * d.p_elo.mean(), 1),
                    diff=round(100 * d.res.mean(), 1), ci=[round(100 * float(x), 1) for x in np.percentile(bs, [2.5, 97.5])])
out["moment_team_results_vs_learning_null"] = res
# 3. WHO, within player-year
P["dmg_vs_own"] = 100 * (P.damageshare - P.own_dmg); P["d_vs_own"] = 100 * (P.dshare - P.own_d)
B = P[(P.big == 1)]
def who(col, min_big=40):
    g = B.groupby("player")[col].agg(["mean", "var", "count"]); g = g[g["count"] >= min_big].dropna()
    se2 = g["var"] / g["count"]; eff = g["mean"]
    w = 1 / se2; mu = np.sum(w * eff) / w.sum(); Q = np.sum(w * (eff - mu) ** 2)
    tau2 = max(0.0, (Q - (len(eff) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    post = mu + tau2 / (tau2 + se2) * (eff - mu); psd = np.sqrt(tau2 * se2 / (tau2 + se2))
    d = B[B.player.isin(g.index)].sort_values("t").copy(); d["half"] = d.groupby("player").cumcount() % 2
    h = d.groupby(["player", "half"])[col].mean().unstack().dropna(); r = h[0].corr(h[1])
    bs = [h.sample(len(h), replace=True, random_state=int(rng.integers(1e9))).corr().iloc[0, 1] for _ in range(1000)]
    # by career halves (first half of his big games vs second half): is it the same player over years?
    d["chalf"] = (d.groupby("player").cumcount() >= d.groupby("player")[col].transform("size") / 2).astype(int)
    h2 = d.groupby(["player", "chalf"])[col].mean().unstack().dropna(); r2 = h2[0].corr(h2[1])
    T = pd.DataFrame(dict(big_games=g["count"], raw=eff, lo=eff - 1.96 * np.sqrt(se2), hi=eff + 1.96 * np.sqrt(se2), shrunk=post,
                          shrunk_lo=post - 1.96 * psd, shrunk_hi=post + 1.96 * psd))
    return T, dict(players=len(g), average=round(mu, 2), real_sd=round(float(np.sqrt(tau2)), 2), luck_sd=round(float(np.sqrt(se2.mean())), 2),
                   split_half_odd_even_r=round(r, 3), ci=[round(float(x), 3) for x in np.percentile(bs, [2.5, 97.5])], early_vs_late_career_r=round(r2, 3),
                   credible_above=int((T.shrunk_lo > 0).sum()), credible_below=int((T.shrunk_hi < 0).sum()))
for col, lab in (("vs_own", "lane_gold"), ("d_vs_own", "death_share_pts"), ("dmg_vs_own", "damage_share_pts")):
    T, s = who(col); out[f"who_same_year_{lab}"] = s
    T = T.join(P.groupby("player").Role.agg(lambda x: x.value_counts().index[0]).rename("role"))
    T.round(2).sort_values("shrunk").to_csv(f"n2b_who_{lab}.csv")
    names = ["Chovy", "Faker", "knight (Zhuo Ding)", "ShowMaker", "Caps", "Ruler", "Deft", "Bin", "Zeus", "Keria", "Canyon", "Peyz", "Viper", "Gumayusi", "Kiin", "Oner", "Doran (Choi Hyeon-jun)", "Peanut", "Uzi", "Rookie", "Scout", "TheShy", "Rekkles", "Perkz", "Bdd", "Elk", "JackeyLove", "Meiko", "Ming", "Xun"]
    out[f"named_{lab}"] = T[T.index.isin(names)].round(1).sort_values("shrunk").reset_index().to_dict("records")
    out[f"top_{lab}"] = T.round(1).sort_values("shrunk").tail(10).reset_index().to_dict("records")
    out[f"bottom_{lab}"] = T.round(1).sort_values("shrunk").head(10).reset_index().to_dict("records")
json.dump(out, open("n2b_fair_checks.json", "w"), indent=1, default=str)
for k, v in out.items():
    if k.startswith(("named", "top", "bottom")):
        print(k); print(pd.DataFrame(v)[["player", "role", "big_games", "raw", "lo", "hi", "shrunk", "shrunk_lo", "shrunk_hi"]].to_string())
    else:
        print(k, json.dumps(v))
