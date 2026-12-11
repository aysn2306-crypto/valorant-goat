"""C18 (ay 3 Dec 05:25): DECIDING games only (game 3 of a best of three, game 5 of a best of five).
ay's theory: in a decider, fearless has used up the comfort champions, players are on champions they know less, nerves
are highest, so the game is safer and slower, more of a stalemate, and scaling champions are worth more.
Tests, each fearless (2025-26) vs before (2017-23; 2024 left out because of the LPL fearless trial):
 a) the same series' game 1 vs its decider (paired, so the two teams are the same): minutes, kills a minute, kills before
    15, size of the gold gap at 15, share of games over 35 minutes, and players' earlier stage games on their champion.
 b) scaling champions: each champion's scaling score = its win rate above Elo in long games (35+ min) minus short games
    (under 28 min), from NON-decider games only (so the test games are never used to make the score), shrunk by sample.
    Team scaling = average of its five champions. Does more scaling than the enemy win more in deciders than in game 1s?
 c) examples: a top-scaling champion picked late (picks 7-10) in a decider of a playoff or international series, won.
Data: Leaguepedia games, picks, players (n0) + Oracle's Elixir kills at 15. Elo as in every psych number."""
import sys, glob, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
G = base.games(); P = n0.load()
G = G[G.year >= 2017].copy()
G["era"] = np.select([G.year >= 2025, G.year <= 2023], ["fearless 2025-26", "before 2017-23"], "2024")
G["decider"] = (G.need >= 2) & (G.n == 2 * G.need - 1)
G["fmt"] = G.need.map({2: "best of three", 3: "best of five"})
# game-level measures
tk = P.drop_duplicates(["GameId", "Team"]).groupby("GameId").agg(kills=("team_kills", "sum"), gap15=("team_gd15", lambda s: s.abs().max()))
exp_ = P.groupby("GameId").prior_champ.mean().rename("avg_prior_games_on_champ")
low = P.assign(lowp=P.prior_champ <= 4).groupby("GameId").lowp.sum().rename("players_on_low_played_champ")
D = pd.concat([pd.read_csv(f, low_memory=False, usecols=["gameid", "position", "teamname", "killsat15"]) for f in glob.glob("/mnt/project-files/psych-video/analysis/oracles-elixir-full/oe_at15_*.csv.gz")])
k15 = D[D.position == "team"].groupby("gameid").killsat15.sum().rename("kills_by_15")
gid = P.drop_duplicates("GameId").set_index("GameId").gameid
G = G.join(tk, on="GameId").join(exp_, on="GameId").join(low, on="GameId")
G["gameid"] = G.GameId.map(gid); G = G.join(k15, on="gameid")
G["kpm"] = G.kills / G.len; G["over35"] = (G.len >= 35).astype(float)
MEAS = {"len": "minutes", "kpm": "kills a minute", "kills_by_15": "kills before 15 min", "gap15": "gold gap at 15 (size)",
        "over35": "share over 35 min", "avg_prior_games_on_champ": "players' earlier stage games on their champion", "players_on_low_played_champ": "players on a champion they'd played 0-4 times"}
rng = np.random.default_rng(18)
def paired(era, fmt):
    g = G[(G.era == era) & (G.fmt == fmt)]
    last = 2 * (2 if fmt == "best of three" else 3) - 1
    a = g[g.n == 1].set_index("MatchId"); b = g[g.n == last].set_index("MatchId"); ids = a.index.intersection(b.index)
    r = {"series": int(len(ids))}
    for c, lab in MEAS.items():
        x, y = a.loc[ids, c].astype(float), b.loc[ids, c].astype(float); ok = x.notna() & y.notna(); d = (y - x)[ok].values
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
        r[lab] = dict(game1=round(float(x[ok].mean()), 3), decider=round(float(y[ok].mean()), 3), diff=round(float(d.mean()), 3),
                      ci=[round(float(q), 3) for q in np.percentile(bs, [2.5, 97.5])])
    return r
out = {"a_game1_vs_decider_same_series": {f"{fmt}, {era}": paired(era, fmt) for era in ("before 2017-23", "fearless 2025-26") for fmt in ("best of three", "best of five")}}
# also: decider vs all non-decider games of the same era, unpaired (for the graph)
rows = []
for (era, fmt, n), g in G[G.need >= 2].groupby(["era", "fmt", "n"]):
    if era == "2024": continue
    rows.append(dict(era=era, fmt=fmt, game=int(n), games=len(g), minutes=round(g.len.mean(), 2), kills_per_min=round(g.kpm.mean(), 3),
                     kills_by_15=round(g.kills_by_15.mean(), 2), gold_gap15=round(g.gap15.mean()), over35_pct=round(100 * g.over35.mean(), 1),
                     avg_prior_games_on_champ=round(g.avg_prior_games_on_champ.mean(), 1), low_played_players=round(g.players_on_low_played_champ.mean(), 2)))
pd.DataFrame(rows).to_csv("c18_graph_by_game_number.csv", index=False)
# ---- b) scaling ----
Q = P[P.GameId.isin(G.GameId) & P.gamelength.notna()].copy()
Q = Q.merge(G[["GameId", "decider", "era"]], on="GameId")
Q["mins"] = Q.gamelength / 60; Q["res"] = Q.win - Q.exp
nd = Q[~Q.decider]
def score(d):
    lo, hi = d[d.mins < 28], d[d.mins >= 35]
    if len(lo) < 30 or len(hi) < 30: return pd.Series({"score": np.nan, "n": len(d), "long_games": len(hi), "short_games": len(lo), "raw": np.nan})
    raw = hi.res.mean() - lo.res.mean(); sh = (len(lo) * len(hi) / (len(lo) + len(hi))) / ((len(lo) * len(hi) / (len(lo) + len(hi))) + 40)
    return pd.Series({"score": raw * sh, "n": len(d), "long_games": len(hi), "short_games": len(lo), "raw": raw})
SC = nd.groupby(["Role", "Champion"]).apply(score).reset_index().dropna(subset=["score"]).sort_values("score", ascending=False)
SC.round(3).to_csv("c18_champion_scaling_scores.csv", index=False)
out["top_scalers_by_role"] = {r: SC[SC.Role == r].head(6)[["Champion", "score", "n"]].round(3).to_dict("records") for r in ["Top", "Jungle", "Mid", "Bot", "Support"]}
out["least_scaling_by_role"] = {r: SC[SC.Role == r].tail(4)[["Champion", "score", "n"]].round(3).to_dict("records") for r in ["Top", "Jungle", "Mid", "Bot", "Support"]}
Q = Q.merge(SC[["Role", "Champion", "score"]], on=["Role", "Champion"], how="left"); Q["score"] = Q.score.fillna(0)
T = Q.groupby(["GameId", "Team"]).agg(sc=("score", "mean"), win=("win", "first"), exp=("exp", "first"), decider=("decider", "first"), era=("era", "first"),
                                     need=("need", "first"), elo=("elo_logit", "first")).reset_index()
T = T[T.need >= 2]
T = T.merge(T[["GameId", "Team", "sc"]].rename(columns={"Team": "oT", "sc": "osc"}), on="GameId"); T = T[T.Team != T.oT]
T = T.loc[T.groupby("GameId").sample(1, random_state=4).index]
T["scd"] = (T.sc - T.osc) / (T.sc - T.osc).std()
T["dec"] = T.decider.astype(int); T["fear"] = (T.era == "fearless 2025-26").astype(int)
res_b = {}
for lab, d in (("all eras", T[T.era != "2024"]), ("before 2017-23", T[T.era == "before 2017-23"]), ("fearless 2025-26", T[T.era == "fearless 2025-26"])):
    m = smf.logit("win ~ elo + scd + scd:dec + dec", data=d).fit(disp=0)
    f = 25  # points of win chance per log-odds near 50%
    res_b[lab] = {"games": int(len(d)), "deciders": int(d.dec.sum()),
                  "more_scaling_1sd_in_other_games_pts": round(f * m.params.scd, 1), "ci": [round(f * x, 1) for x in m.conf_int().loc["scd"]],
                  "extra_in_deciders_pts": round(f * m.params["scd:dec"], 1), "ci_extra": [round(f * x, 1) for x in m.conf_int().loc["scd:dec"]],
                  "p_extra": round(m.pvalues["scd:dec"], 3)}
out["b_scaling_in_deciders"] = res_b
# deciders: are games with a big scaling edge longer?
dd = T[T.dec == 1].merge(G[["GameId", "len"]], on="GameId")
out["b_deciders_scaling_edge_and_length"] = round(float(np.corrcoef(dd.scd.abs(), dd.len)[0, 1]), 3)
# ---- c) examples ----
E = Q[Q.decider & (Q.need >= 2) & (Q.slot >= 7) & (Q.win == 1) & (Q.important == 1)].merge(SC[["Role", "Champion"]].assign(top=True).groupby("Role").head(12), on=["Role", "Champion"], how="inner")
E = E.sort_values("t", ascending=False)[["t", "OverviewPage", "MatchId", "n", "player", "Team", "opp_team", "Role", "Champion", "opp_champ", "slot", "prior_champ", "gamelength", "exp", "score"]]
E["t"] = E.t.astype(str).str[:10]; E["minutes"] = (E.gamelength / 60).round(1); E["exp"] = E.exp.round(2)
E.drop(columns="gamelength").to_csv("c18_examples_late_scaler_won_decider.csv", index=False)
out["c_examples_count"] = int(len(E))
out["c_examples_top"] = E[E.OverviewPage.str.contains("World|Mid-Season|Playoffs|Finals", na=False)].head(25).drop(columns="gamelength").to_dict("records")
json.dump(out, open("c18_deciders.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k != "c_examples_top"}, indent=1, default=str)[:12000])
print(pd.DataFrame(out["c_examples_top"]).to_string())
