"""Draft 6 momentum (ay 2 Dec: segment too short). Game to game inside a series: after winning the last game, do
teams win the next one more often than the pre-series Elo says? Pre-series Elo is fixed for the whole series, so the
test isn't fooled by Elo moving after each game. Also: after a lost game, and after a 'stomp' loss (lost a short game)."""
import glob, json, pandas as pd, numpy as np
R = "/mnt/project-files/psych-video/analysis/lastpick/raw"
G = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(R + "/games_*.csv")]).drop_duplicates("GameId")
G["t"] = pd.to_datetime(G["DateTime UTC"]); G = G.sort_values("t").reset_index(drop=True)
G["len"] = pd.to_numeric(G["Gamelength Number"], errors="coerce")
elo, ly, pre = {}, {}, []
for r in G.itertuples():
    a, b, y = r.Team1, r.Team2, r.t.year
    for tm in (a, b):
        elo.setdefault(tm, 1500.0)
        if ly.get(tm, y) != y: elo[tm] = 1500 + (elo[tm] - 1500) * 0.75
        ly[tm] = y
    pre.append((elo[a], elo[b]))
    if r.WinTeam in (a, b):
        ea = 1 / (1 + 10 ** ((elo[b] - elo[a]) / 400)); s = 1.0 if r.WinTeam == a else 0.0
        elo[a] += 28 * (s - ea); elo[b] -= 28 * (s - ea)
G["ea"], G["eb"] = zip(*pre)
rows = []
for mid, g in G.groupby("MatchId"):
    g = g.sort_values("t")
    teams = sorted(set(g.Team1) | set(g.Team2))
    if len(teams) != 2 or len(g) < 2: continue
    f = g.iloc[0]
    E = {f.Team1: f.ea, f.Team2: f.eb}
    t0 = teams[0]; p = 1 / (1 + 10 ** ((E[teams[1]] - E[t0]) / 400))
    prev = None
    for k, r in enumerate(g.itertuples()):
        if r.WinTeam not in teams: prev = None; continue
        w = 1.0 if r.WinTeam == t0 else 0.0
        if prev is not None:
            # from the view of the team that won the previous game
            pw, plen = prev
            if pw == 1.0: rows.append(dict(won=w, exp=p, stomp=plen < 27, game=k + 1, bo=len(g)))
            else: rows.append(dict(won=1 - w, exp=1 - p, stomp=plen < 27, game=k + 1, bo=len(g)))
        prev = (w, r.len)
D = pd.DataFrame(rows)
rng = np.random.default_rng(1)
def ci(d):
    v = (d.won - d.exp).values
    b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    return [round(100 * x, 1) for x in np.percentile(b, [2.5, 97.5])]
out = {}
for lab, d in [("after_winning_last_game", D), ("after_a_stomp_win_under_27min", D[D.stomp])]:
    out[lab] = dict(games=len(d), won_pct=round(100 * d.won.mean(), 1), expected_pct=round(100 * d.exp.mean(), 1),
                    above_per100=round(100 * (d.won - d.exp).mean(), 1), ci95=ci(d))
print(json.dumps(out, indent=1))
json.dump(out, open("/mnt/project-files/psych-video/analysis/draft6/momentum_g2g.json", "w"), indent=1)
