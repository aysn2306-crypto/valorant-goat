"""ay 2 Dec 01:30: is Gen.G the favourite going into Worlds and T1 not? Elo (same as peaking.py) just before each Worlds' first game."""
import glob, json, pandas as pd
R = "/mnt/project-files/psych-video/analysis/lastpick/raw"
G = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(R + "/games_*.csv")]).drop_duplicates("GameId")
G["t"] = pd.to_datetime(G["DateTime UTC"]); G = G.sort_values("t").reset_index(drop=True)
elo, ly, snap = {}, {}, {}
for r in G.itertuples():
    a, b, y = r.Team1, r.Team2, r.t.year
    if "World Championship" in str(r.OverviewPage) and y not in snap:
        snap[y] = dict(elo)
    for tm in (a, b):
        elo.setdefault(tm, 1500.0)
        if ly.get(tm, y) != y: elo[tm] = 1500 + (elo[tm] - 1500) * 0.75
        ly[tm] = y
    if r.WinTeam in (a, b):
        ea = 1 / (1 + 10 ** ((elo[b] - elo[a]) / 400)); s = 1.0 if r.WinTeam == a else 0.0
        elo[a] += 28 * (s - ea); elo[b] -= 28 * (s - ea)
W = G[G.OverviewPage.str.contains("World Championship", na=False)]
out = {}
for y in range(2018, 2027):
    if y not in snap: continue
    teams = set(W[W.t.dt.year == y].Team1) | set(W[W.t.dt.year == y].Team2)
    rk = sorted(((snap[y].get(t, 1500), t) for t in teams), reverse=True)
    rank = {t: i + 1 for i, (_, t) in enumerate(rk)}
    out[y] = dict(top3=[(t, round(e)) for e, t in rk[:3]], T1=rank.get("T1"), GenG=rank.get("Gen.G"))
    print(y, out[y])
json.dump(out, open("favourite.json", "w"), indent=1, default=str)
