"""M6 Win chance at 15 minutes (logistic win-probability model, the same family as broadcast win-probability bars):
P(win) = 1 / (1 + exp(-(a + b * gold lead at 15))), fitted on every Oracle's Elixir game 2024-2026 in the major
leagues and internationals. Calibration checked by bins. Then Los Ratones' 11 LEC Versus 2026 games: expected wins,
the full chance distribution of their win count (Poisson-binomial, exact), and the Vitality game."""
import sys, json, numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
d = base.oe()
T = d.groupby(["gameid", "teamname"]).agg(gd15=("golddiffat15", "sum"), result=("result", "first"), league=("league", "first"),
                                          year=("year", "first"), date=("date", "first"), n=("golddiffat15", "count")).reset_index()
T = T[T.n == 5]
MAJ = ["LCK", "LPL", "LEC", "LCS", "LTA N", "WLDs", "MSI", "FST", "EWC"]
fit = T[T.league.isin(MAJ) & T.year.between(2024, 2026)]
fit = fit.drop_duplicates("gameid")          # one row per game (the other team is the mirror image)
m = sm.Logit(fit.result, sm.add_constant(fit.gd15 / 1000)).fit(disp=0)
out = dict(games=len(fit), a=round(m.params.iloc[0], 3), b_per_1000_gold=round(m.params.iloc[1], 3))
P = lambda gd: float(1 / (1 + np.exp(-(m.params.iloc[0] + m.params.iloc[1] * gd / 1000))))
out["win_chance_at"] = {str(g): round(100 * P(g), 1) for g in (-3000, -2000, -1000, -500, 0, 500, 1000, 2000, 2994, 3000)}
fit = fit.assign(p=m.predict(sm.add_constant(fit.gd15 / 1000)))
fit["bin"] = pd.cut(fit.p, [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1])
out["calibration"] = [dict(bin=str(i), games=int(r.games), said=round(100 * r.said, 1), won=round(100 * r.won, 1))
                      for i, r in fit.groupby("bin", observed=True).agg(games=("p", "size"), said=("p", "mean"), won=("result", "mean")).iterrows()]
out["brier"] = round(float(np.mean((fit.p - fit.result) ** 2)), 4)
# Los Ratones
LR = T[T.teamname.str.contains("Ratones", na=False) & (T.year == 2026)].sort_values("date").copy()
opp = T[T.gameid.isin(LR.gameid) & ~T.teamname.str.contains("Ratones", na=False)][["gameid", "teamname"]].rename(columns={"teamname": "opp"})
LR = LR.merge(opp, on="gameid"); LR["p"] = LR.gd15.map(P)
out["los_ratones_games"] = [dict(date=str(r.date.date()), opp=r.opp, gold15=int(r.gd15), won=int(r.result), win_chance=round(100 * r.p)) for r in LR.itertuples()]
p = LR.p.values
dist = np.zeros(len(p) + 1); dist[0] = 1
for q in p: dist = np.r_[dist[:-1] * (1 - q), 0] + np.r_[0, dist[:-1] * q] if False else np.convolve(dist, [1 - q, q])[: len(p) + 1]
out["los_ratones_summary"] = dict(games=len(LR), behind_at_15=int((LR.gd15 < 0).sum()), wins=int(LR.result.sum()),
    wins_while_behind=int(((LR.gd15 < 0) & (LR.result == 1)).sum()), expected_wins=round(p.sum(), 2),
    sd_of_wins_by_luck=round(float(np.sqrt(np.sum(p * (1 - p)))), 2),
    chance_a_normal_team_wins_5_or_more_pct=round(100 * dist[5:].sum(), 1),
    chance_of_exactly=[round(100 * x, 1) for x in dist])
# the comeback games only: games they were behind
B = LR[LR.gd15 < 0]; pb = B.p.values
db = np.array([1.0])
for q in pb: db = np.convolve(db, [1 - q, q])
out["los_ratones_when_behind"] = dict(games=len(B), won=int(B.result.sum()), expected=round(pb.sum(), 2),
                                      chance_5_or_more_pct=round(100 * db[5:].sum(), 1))
json.dump(out, open("m6_winprob15.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
