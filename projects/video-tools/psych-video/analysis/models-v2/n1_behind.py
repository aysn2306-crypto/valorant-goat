"""N1 (ay note 14): do some mid laners turn losing games around more than others?
Chovy said anxiety makes him misplay when a game goes badly. Measured on every game his team was behind at 15 minutes.
 1. Win chance from 15 minutes: logistic model of the result on the team's gold lead at 15 (slope per era, gold was
    worth more in some eras) + the pre-game Elo gap (the same Elo as every psych number). One row per game.
 2. For each mid laner: comeback wins above what the model expected, per 10 games behind by 1,000+ gold at 15.
    Empirical-Bayes shrinkage (DerSimonian-Laird) pulls small samples to the middle; split-half reliability says
    whether 'turns games around' is a stable thing about a player or mostly luck.
 3. 'Takes the fights when behind': the player's kill participation and damage share in games behind at 15, minus
    his own numbers in games not behind, minus the change every mid shows (behind teams' mids carry more of the damage).
Mid laners: 25+ best-of-five series and 40+ games behind 1,000+ at 15 with gold data. Oracle's Elixir has no LPL gold
at 15 for 2022-2025, so LPL mids count 2014-2021 and 2026 plus internationals."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
rng = np.random.default_rng(14)
P = n0.load()
P = P[P.team_gd15.notna()].copy()
P["gd"] = P.team_gd15 / 1000
P["era"] = pd.cut(P.year, [2013, 2017, 2021, 2026], labels=["14-17", "18-21", "22-26"]).astype(str)
T = P.drop_duplicates(["GameId", "Team"])
fit = T.drop_duplicates("GameId")
m = smf.logit("win ~ gd:C(era) + C(era) + elo_logit", data=fit).fit(disp=0)
P["p15"] = m.predict(P)
out = {"model": dict(games=len(fit), params={k: round(v, 3) for k, v in m.params.items()},
                     brier=round(float(((m.predict(fit) - fit.win) ** 2).mean()), 4))}
# calibration in the games we use (behind by 1,000+)
B = P[P.team_gd15 <= -1000]
TB = B.drop_duplicates(["GameId", "Team"])
out["behind_1000_games"] = dict(team_games=len(TB), won_pct=round(100 * TB.win.mean(), 1), model_said_pct=round(100 * TB.p15.mean(), 1))
# bo5 series per mid
G = base.games()
bo5 = G[G.need == 3][["GameId", "MatchId"]]
M = n0.load(); M = M[M.Role == "Mid"]
nbo5 = M[M.GameId.isin(bo5.GameId)].groupby("player").MatchId.nunique()
mid = B[B.Role == "Mid"].copy(); mid["ae"] = mid.win - mid.p15
agg = mid.groupby("player").agg(behind_games=("ae", "size"), wins=("win", "sum"), expected=("p15", "sum"),
                                ae_mean=("ae", "mean"), var_i=("p15", lambda p: float(np.mean(p * (1 - p)))), first=("year", "min"), last=("year", "max"))
agg["bo5_series"] = nbo5.reindex(agg.index).fillna(0).astype(int)
key = agg[(agg.bo5_series >= 25) & (agg.behind_games >= 40)].copy()
# DerSimonian-Laird across ALL mids with 40+ behind games (bigger pool for the spread estimate)
pool = agg[agg.behind_games >= 40].copy()
pool["se2"] = pool.var_i / pool.behind_games
w = 1 / pool.se2; mu = np.sum(w * pool.ae_mean) / w.sum()
Q = np.sum(w * (pool.ae_mean - mu) ** 2); tau2 = max(0.0, (Q - (len(pool) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
out["between_player_spread"] = dict(mids=len(pool), luck_sd_per10=round(10 * float(np.sqrt(pool.se2.mean())), 2),
                                    observed_sd_per10=round(10 * float(pool.ae_mean.std()), 2), real_sd_per10=round(10 * float(np.sqrt(tau2)), 2))
# bootstrap the tau (players resampled)
taus = []
for _ in range(1000):
    s = pool.sample(len(pool), replace=True, random_state=int(rng.integers(1e9)))
    w_ = 1 / s.se2; mu_ = np.sum(w_ * s.ae_mean) / w_.sum(); Q_ = np.sum(w_ * (s.ae_mean - mu_) ** 2)
    taus.append(np.sqrt(max(0.0, (Q_ - (len(s) - 1)) / (w_.sum() - (w_ ** 2).sum() / w_.sum()))))
out["between_player_spread"]["real_sd_per10_ci"] = [round(10 * float(x), 2) for x in np.percentile(taus, [2.5, 97.5])]
# split-half reliability (odd vs even behind games, in time order)
mid = mid.sort_values("t"); mid["half"] = mid.groupby("player").cumcount() % 2
h = mid[mid.player.isin(pool.index)].groupby(["player", "half"]).ae.mean().unstack()
r = h[0].corr(h[1]); out["split_half"] = dict(players=len(h), r=round(r, 3), spearman_brown=round(2 * r / (1 + r), 3))
bs = [h.sample(len(h), replace=True, random_state=int(rng.integers(1e9))).corr().iloc[0, 1] for _ in range(2000)]
out["split_half"]["r_ci"] = [round(float(x), 3) for x in np.percentile(bs, [2.5, 97.5])]
# shrunk estimates for the key mids
key["se2"] = key.var_i / key.behind_games
key["raw_per10"] = 10 * key.ae_mean
key["shrunk_per10"] = 10 * (mu + (tau2 / (tau2 + key.se2)) * (key.ae_mean - mu)) if tau2 > 0 else 10 * mu
key["ci_lo"] = 10 * (key.ae_mean - 1.96 * np.sqrt(key.se2)); key["ci_hi"] = 10 * (key.ae_mean + 1.96 * np.sqrt(key.se2))
key["win_rate_behind"] = key.wins / key.behind_games; key["expected_rate"] = key.expected / key.behind_games
# --- 3. takes the fights when behind: kill participation and damage share, behind vs not behind
Mm = P[(P.Role == "Mid") & P.damageshare.notna() & (P.team_kills > 0)].copy()
Mm["kp"] = (Mm.kills + Mm.assists) / Mm.team_kills
Mm["behind"] = (Mm.team_gd15 <= -1000).astype(int)
avg = Mm.groupby("behind")[["kp", "damageshare"]].mean()
out["all_mids_behind_vs_not"] = dict(kill_participation=[round(100 * avg.kp[0], 1), round(100 * avg.kp[1], 1)],
                                     damage_share=[round(100 * avg.damageshare[0], 1), round(100 * avg.damageshare[1], 1)])
d_all = avg.loc[1] - avg.loc[0]
st = Mm.groupby(["player", "behind"])[["kp", "damageshare"]].agg(["mean", "count", "std"])
rows = []
for p in key.index:
    try:
        a, b = st.loc[(p, 1)], st.loc[(p, 0)]
    except KeyError:
        continue
    for col in ("kp", "damageshare"):
        diff = (a[(col, "mean")] - b[(col, "mean")]) - d_all[col]
        se = np.sqrt(a[(col, "std")] ** 2 / a[(col, "count")] + b[(col, "std")] ** 2 / b[(col, "count")])
        rows.append(dict(player=p, stat=col, behind=round(100 * a[(col, "mean")], 1), not_behind=round(100 * b[(col, "mean")], 1),
                         step_up_vs_other_mids=round(100 * diff, 1), ci=[round(100 * (diff - 1.96 * se), 1), round(100 * (diff + 1.96 * se), 1)], games_behind=int(a[(col, "count")])))
SU = pd.DataFrame(rows)
# reliability of the step-up stat (odd/even halves, all mids with 40+ behind games)
Mm = Mm.sort_values("t"); Mm["half"] = Mm.groupby(["player", "behind"]).cumcount() % 2
q = Mm.groupby(["player", "half", "behind"]).damageshare.mean().unstack()
q = (q[1] - q[0]).unstack()
ok = Mm[Mm.behind == 1].groupby("player").size(); q = q[q.index.isin(ok[ok >= 40].index)].dropna()
out["step_up_damage_share_split_half_r"] = round(q[0].corr(q[1]), 3)
q2 = Mm.groupby(["player", "half", "behind"]).kp.mean().unstack(); q2 = (q2[1] - q2[0]).unstack()
q2 = q2[q2.index.isin(ok[ok >= 40].index)].dropna(); out["step_up_kill_participation_split_half_r"] = round(q2[0].corr(q2[1]), 3)
out["step_up_players"] = len(q)
# big games only for the key mids (playoffs + internationals), raw, for colour
bigm = mid[(mid.playoff | mid.intl) & mid.player.isin(key.index)].groupby("player").agg(big_behind_games=("ae", "size"), big_ae_per10=("ae", lambda x: round(10 * x.mean(), 2)))
key = key.join(bigm)
cols = ["bo5_series", "behind_games", "wins", "expected", "win_rate_behind", "expected_rate", "raw_per10", "ci_lo", "ci_hi", "shrunk_per10", "big_behind_games", "big_ae_per10", "first", "last"]
key = key[cols].sort_values("shrunk_per10", ascending=False)
key.round(3).to_csv("n1_comebacks_mids.csv")
SU.to_csv("n1_step_up_mids.csv", index=False)
out["key_mids"] = key.round(2).reset_index().to_dict("records")
out["step_up"] = rows
json.dump(out, open("n1_behind.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k not in ("key_mids", "step_up")}, indent=1, default=str))
print(key.round(2).to_string())
print(SU[SU.stat == "kp"].sort_values("step_up_vs_other_mids").to_string())
print(SU[SU.stat == "damageshare"].sort_values("step_up_vs_other_mids").to_string())
