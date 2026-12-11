"""Momentum check with Elo (1 Dec 2026): best-of-fives rebuilt from Leaguepedia games (raw/games_*.csv), the same
Elo as analyze.py, and for each swing the result compared with what Elo expected before that game."""
import glob, json, numpy as np, pandas as pd
G = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob("raw/games_*.csv")]).drop_duplicates("GameId")
G["t"] = pd.to_datetime(G["DateTime UTC"]); G = G.sort_values("t").reset_index(drop=True)
elo, ly, E = {}, {}, []
for r in G.itertuples():
    a, b, y = r.Team1, r.Team2, r.t.year
    for tm in (a, b):
        elo.setdefault(tm, 1500.0)
        if ly.get(tm, y) != y: elo[tm] = 1500 + (elo[tm] - 1500) * 0.75
        ly[tm] = y
    ea = 1 / (1 + 10 ** ((elo[b] - elo[a]) / 400)); E.append(ea)
    if r.WinTeam in (a, b):
        s = 1.0 if r.WinTeam == a else 0.0; elo[a] += 28 * (s - ea); elo[b] -= 28 * (s - ea)
G["e1"] = E
rows = []
for mid, g in G.groupby("MatchId"):
    g = g.sort_values("t")
    teams = sorted(set(g.Team1) | set(g.Team2))
    if len(teams) != 2: continue
    wins = {t: (g.WinTeam == t).sum() for t in teams}
    if max(wins.values()) != 3: continue  # best-of-fives only
    seq = list(g.WinTeam); x, y = teams
    pE = [(e if r1 == x else 1 - e) for e, r1 in zip(g.e1, g.Team1)]  # P(x wins) each game
    rows.append(dict(mid=mid, x=x, y=y, seq=seq, px=pE, t=g.t.iloc[0], page=g.OverviewPage.iloc[0]))
S = pd.DataFrame(rows); print("best-of-fives:", len(S))
def stat(name, sel):
    o, e = np.array([s[0] for s in sel]), np.array([s[1] for s in sel])
    B = [np.mean(o[i] - e[i]) for i in [np.random.default_rng(k).integers(0, len(o), len(o)) for k in range(2000)]]
    return dict(name=name, n=len(o), actual=float(o.mean()), expected=float(e.mean()), lo=float(np.percentile(B, 2.5)), hi=float(np.percentile(B, 97.5)))
# 0-2: did the trailing team win the series? expected = chance from Elo of winning 3 straight
c02, s22, g3 = [], [], []
for s in S.itertuples():
    q = s.seq
    for lead, trail in ((s.x, s.y), (s.y, s.x)):
        pt = [1 - p if lead == s.x else p for p in s.px]  # P(trail wins) per game
        if q[0] == lead and q[1] == lead:
            c02.append((int(q.count(trail) == 3), float(pt[2] ** 3)))
            if len(q) == 5 and q[2] == trail and q[3] == trail:
                s22.append((int(q[4] == lead), 1 - pt[4]))  # did the team that blew 2-0 win game 5
res = [stat("0-2 comeback (series)", c02), stat("2-0 then 2-2: blown team wins game 5", s22)]
json.dump(res, open("momentum_results.json", "w"), indent=1, default=str)
for r in res: print(r)
