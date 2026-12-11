"""C4 (ay note 16, editing thread (e)): do the favourites and 'nothing to lose' chapters agree?
[8j] favourites win finals games as often as Elo says. [8k] in big games the favourite's laners win lanes by more.
ay: if favourites are under more pressure, why do they win as expected? And does having nothing to lose help anyone?
One row per team per game (Leaguepedia + Oracle's Elixir), shared Elo (K 28).
1. Underdog (Elo chance under 50%) wins vs Elo expected, by context: regular season, playoffs, finals, Worlds/MSI,
   elimination games (a loss ends the series and the event), game 5s. Big underdogs (under 35%) too.
2. Lanes: the favourite's lane gold at 15 vs the lane model, big vs normal games (REPORT-2's +49/-44).
3. After 15 minutes: does the underdog win more than its gold at 15 says (win chance from 15 model) in big games?
   That's where 'nothing to lose' would show if lanes go worse but results don't.
4. Worlds and MSI knockouts, series level: underdog series wins vs expected."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
P = n0.load()
T = P.drop_duplicates(["GameId", "Team"]).copy()
T["big"] = ((T.playoff) | (T.intl)).astype(int)
T["dog"] = (T.exp < 0.5).astype(int)
# win chance from 15 (as N1/N7)
W = T[T.team_gd15.notna()].copy(); W["gd"] = W.team_gd15 / 1000
W["era"] = pd.cut(W.year, [2013, 2017, 2021, 2026], labels=["a", "b", "c"]).astype(str)
m = smf.logit("win ~ gd:C(era) + C(era) + elo_logit", data=W[W.big == 0].drop_duplicates("GameId")).fit(disp=0)   # fitted on normal games only
T.loc[W.index, "p15"] = m.predict(W)
D = T[T.dog == 1].copy()
D["ctx"] = np.select([D.final, D.intl & D.playoff, D.intl, D.playoff, D.facing_elim == 1], ["final", "Worlds/MSI knockout", "Worlds/MSI other", "league playoffs", "elimination (regular)"], "regular season")
def summ(d):
    return pd.Series(dict(games=len(d), won=d.win.mean() * 100, expected=d.exp.mean() * 100, above=(d.win - d.exp).mean() * 100, ci=196 * (d.win - d.exp).std() / np.sqrt(len(d))))
out = {}
out["underdogs_by_context"] = D.groupby("ctx").apply(summ).round(1).reset_index().to_dict("records")
out["underdogs_facing_elimination_big"] = summ(D[(D.facing_elim == 1) & (D.big == 1)]).round(1).to_dict()
out["underdogs_game5_big"] = summ(D[(D.n == 5) & (D.need == 3) & (D.big == 1)]).round(1).to_dict()
out["big_underdogs_lt35_big"] = summ(D[(D.exp < 0.35) & (D.big == 1)]).round(1).to_dict()
out["big_underdogs_lt35_normal"] = summ(D[(D.exp < 0.35) & (D.big == 0)]).round(1).to_dict()
out["underdogs_big_all"] = summ(D[D.big == 1]).round(1).to_dict(); out["underdogs_normal_all"] = summ(D[D.big == 0]).round(1).to_dict()
# 2. lanes: favourite's players' lane_res, big vs normal (player level)
L = P[P.lane_res.notna()].copy(); L["big"] = ((L.playoff) | (L.intl)).astype(int); L["fav"] = (L.exp >= 0.5).astype(int)
out["lane_res_by_fav_big"] = L.groupby(["fav", "big"]).lane_res.agg(["mean", "count"]).round(1).reset_index().to_dict("records")
# 3. after 15: underdogs' wins vs the win-chance-from-15 model, big vs normal, and when behind at 15
X = D[D.p15.notna()].copy(); X["beh"] = (X.team_gd15 <= -1000).astype(int)
def s15(d): return pd.Series(dict(games=len(d), won=d.win.mean() * 100, expected_from_15=d.p15.mean() * 100, above=(d.win - d.p15).mean() * 100, ci=196 * (d.win - d.p15).std() / np.sqrt(len(d))))
out["underdogs_after_15"] = X.groupby(["big", "beh"]).apply(s15).round(1).reset_index().to_dict("records")
F = T[(T.dog == 0) & T.p15.notna()]
out["favourites_after_15"] = F.groupby("big").apply(s15).round(1).reset_index().to_dict("records")
# 4. Worlds/MSI knockout series
S = base.series(); S = S[S.intl & (S.need == 3)].copy()
S["dog_won"] = np.where(S.pa_series < 0.5, S.wa > S.wb, S.wb > S.wa).astype(int); S["dog_p"] = np.minimum(S.pa_series, 1 - S.pa_series)
out["intl_bo5_underdogs"] = dict(series=len(S), won=int(S.dog_won.sum()), expected=round(S.dog_p.sum(), 1), ci=round(1.96 * np.sqrt((S.dog_p * (1 - S.dog_p)).sum()), 1))
# graph csv: underdog above Elo by context (points), with CI
g = pd.DataFrame(out["underdogs_by_context"]); g.to_csv("c4_graph_underdogs_vs_elo_by_context.csv", index=False)
pd.DataFrame(out["underdogs_after_15"]).to_csv("c4_underdogs_after_15.csv", index=False)
json.dump(out, open("c4_underdogs.json", "w"), indent=1, default=str); print(json.dumps(out, indent=1, default=str))
