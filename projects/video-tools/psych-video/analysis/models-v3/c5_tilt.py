"""C5 (ay note 21 + note 15): pros don't tilt. Uses M3's learning null (models-v2/m3_series_re.py): a model that knows
each team's Elo AND learns from the games already played in the series that the team may be stronger or weaker than
Elo thought. It has NO tilt or momentum in it. If real teams match it after bad moments, there's no tilt to see.
 1. Down 0-2 in a best-of-five: comebacks, actual vs the learning null (and vs plain Elo, which looks like tilt).
 2. Up 2-0, pegged back to 2-2: does the team that blew the lead win game 5 as often as expected?
 3. 'One game at a time' ([19b]): after losing a game in a series, is the next one won as often as expected?
 All series 2014-2026 (LCK, LPL, LEC, LCS, Worlds, MSI), and big series only (playoffs, Worlds, MSI)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
S = base.series(); S = S[S.need >= 2].reset_index(drop=True)
S["big"] = (S.intl | S.page.str.lower().str.contains("playoff|knockout|bracket|final|regional")).astype(int)
Gm = pd.read_csv("/mnt/project-files/psych-video/analysis/models-v2/series_games_with_learning_null.csv.gz")
Gm = Gm.merge(S[["big"]], left_on="sid", right_index=True)
out = {}
def pp(d, ycol, pcol, pelo):
    a = d[ycol].mean() * 100; e = d[pcol].mean() * 100; el = d[pelo].mean() * 100
    se = np.sqrt((d[pcol] * (1 - d[pcol])).sum()) / len(d) * 100
    return dict(games=len(d), actual=round(a, 1), learning_null=round(e, 1), plain_elo=round(el, 1), above=round(a - e, 1), ci=round(1.96 * se, 1))
# per game, from the trailing/leading team's point of view
rows = []
for sid, g in Gm.groupby("sid"):
    g = g.sort_values("k"); wa = wb = 0; hist = []
    for r in g.itertuples():
        rows.append(dict(sid=sid, k=r.k, need=r.need, big=r.big, wa=wa, wb=wb, y=r.y, p_learn=r.p_learn, p_elo=r.p_elo, path=tuple(hist)))
        hist.append(r.y); wa += r.y; wb += 1 - r.y
R = pd.DataFrame(rows)
def view(d, team_is_a):
    """flip to the chosen team's view"""
    return pd.DataFrame(dict(y=np.where(team_is_a, d.y, 1 - d.y), p_learn=np.where(team_is_a, d.p_learn, 1 - d.p_learn), p_elo=np.where(team_is_a, d.p_elo, 1 - d.p_elo), big=d.big.values, sid=d.sid.values))
bo5 = R[R.need == 3]
# 1. 0-2 down: series-level comeback = win games 3, 4 and 5. Posterior predictive needs the whole path, so use per-game product of p_learn
first2 = bo5[bo5.k == 3]; down = first2[(first2.wa == 0) & (first2.wb == 2) | (first2.wa == 2) & (first2.wb == 0)].copy()
down["trail_is_a"] = down.wa == 0
cb = []
for r in down.itertuples():
    g = bo5[bo5.sid == r.sid].sort_values("k"); t = r.trail_is_a
    ys = [(x.y if t else 1 - x.y) for x in g.itertuples() if x.k >= 3]
    cb.append(dict(sid=r.sid, big=r.big, came_back=int(len(ys) == 3 and all(ys))))
CB = pd.DataFrame(cb)
m3 = json.load(open("/mnt/project-files/psych-video/analysis/models-v2/m3_series_re.json"))
out["comeback_from_0_2_all"] = dict(m3["comeback_from_0_2"], note="from M3 posterior predictive")
out["comeback_from_0_2_big_series_actual"] = dict(series=int(CB[CB.big == 1].shape[0]), came_back=int(CB[CB.big == 1].came_back.sum()), pct=round(100 * CB[CB.big == 1].came_back.mean(), 1))
# per-game version for 0-2 down teams: games 3, 4, 5 won vs expected (any big)
g3 = bo5[(bo5.k >= 3)].copy()
# 2. reverse sweep risk: 2-0 up then 2-2, game 5 from the blown-lead team's view
g5 = bo5[(bo5.k == 5)].copy(); g5["blew_is_a"] = g5.path.map(lambda h: h[:2] == (1, 1)); g5["blew_is_b"] = g5.path.map(lambda h: h[:2] == (0, 0))
bl = g5[g5.blew_is_a | g5.blew_is_b]
V = view(bl, bl.blew_is_a.values)
out["blown_2_0_lead_game5_all"] = pp(V, "y", "p_learn", "p_elo"); out["blown_2_0_lead_game5_big"] = pp(V[V.big == 1], "y", "p_learn", "p_elo")
# the team that came back from 0-2 to 2-2 (the other side), for completeness
# 3. after losing the previous game (k >= 2), any series
nx = R[R.k >= 2].copy(); nx["prev_a"] = nx.path.map(lambda h: h[-1])
lostA = nx[nx.prev_a == 0]; lostB = nx[nx.prev_a == 1]
VL = pd.concat([view(lostA, np.ones(len(lostA), bool)), view(lostB, np.zeros(len(lostB), bool))])
out["after_losing_a_game_all"] = pp(VL, "y", "p_learn", "p_elo"); out["after_losing_a_game_big"] = pp(VL[VL.big == 1], "y", "p_learn", "p_elo")
# after losing TWO in a row inside a series
two = nx[nx.path.map(lambda h: len(h) >= 2 and h[-1] == h[-2])]
VT = pd.concat([view(two[two.path.map(lambda h: h[-1] == 0)], np.ones(int((two.path.map(lambda h: h[-1] == 0)).sum()), bool)),
                view(two[two.path.map(lambda h: h[-1] == 1)], np.zeros(int((two.path.map(lambda h: h[-1] == 1)).sum()), bool))])
out["after_losing_two_in_a_row_all"] = pp(VT, "y", "p_learn", "p_elo"); out["after_losing_two_in_a_row_big"] = pp(VT[VT.big == 1], "y", "p_learn", "p_elo")
rows = [dict(moment=k, **v) for k, v in out.items() if isinstance(v, dict) and "learning_null" in v and "games" in v]
pd.DataFrame(rows).to_csv("c5_graph_tilt_moments_vs_model.csv", index=False)
json.dump(out, open("c5_tilt.json", "w"), indent=1, default=str); print(json.dumps(out, indent=1, default=str))
