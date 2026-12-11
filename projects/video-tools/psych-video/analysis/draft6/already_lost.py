"""ay 2 Dec 02:26: BLG had already lost series at Worlds 2026 (MKOI, TES), Gen.G hadn't. Do teams that reach a final
having already lost a series at that event do better than Elo expects, vs teams that arrive unbeaten?
Events = Worlds, MSI and domestic playoffs (same page). Finals = the last best-of-five on the page. Elo as peaking.py."""
import glob, json, pandas as pd, numpy as np
R = "/mnt/project-files/psych-video/analysis/lastpick/raw"
G = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(R + "/games_*.csv")]).drop_duplicates("GameId")
G["t"] = pd.to_datetime(G["DateTime UTC"]); G = G.sort_values("t").reset_index(drop=True)
elo, ly, pre = {}, {}, []
for r in G.itertuples():
    a, b, y = r.Team1, r.Team2, r.t.year
    for tm in (a, b):
        elo.setdefault(tm, 1500.0)
        if ly.get(tm, y) != y: elo[tm] = 1500 + (elo[tm] - 1500) * 0.75
        ly[tm] = y
    pre.append(1 / (1 + 10 ** ((elo[b] - elo[a]) / 400)))
    if r.WinTeam in (a, b):
        ea = pre[-1]; s = 1.0 if r.WinTeam == a else 0.0
        elo[a] += 28 * (s - ea); elo[b] -= 28 * (s - ea)
G["e1"] = pre
def p_bo5(p): q = 1 - p; return p ** 3 * (1 + 3 * q + 6 * q * q)
rows = []
for page, g in G.groupby("OverviewPage"):
    if not any(k in page for k in ("World Championship", "Mid-Season Invitational", "Playoffs")): continue
    ser = []
    for mid, m in g.groupby("MatchId"):
        teams = sorted(set(m.Team1) | set(m.Team2))
        if len(teams) != 2: continue
        w = {t: (m.WinTeam == t).sum() for t in teams}
        m = m.sort_values("t"); f = m.iloc[0]
        ser.append(dict(t=f.t, teams=teams, w=w, first=f, n=len(m)))
    ser.sort(key=lambda s: s["t"])
    fin = ser[-1] if ser else None
    if not fin or max(fin["w"].values()) != 3: continue
    lost_before = {t: sum(1 for s in ser[:-1] if t in s["teams"] and s["w"][t] < max(s["w"].values())) for t in fin["teams"]}
    a, b = fin["teams"]
    if (lost_before[a] > 0) == (lost_before[b] > 0): continue  # only finals where exactly one side had already lost
    lost = a if lost_before[a] else b
    f = fin["first"]; p = f.e1 if f.Team1 == lost else 1 - f.e1
    rows.append(dict(page=page, lost_team=lost, won=int(fin["w"][lost] == 3), exp=p_bo5(p)))
D = pd.DataFrame(rows)
rng = np.random.default_rng(1); v = (D.won - D.exp).values
ci = np.percentile([v[rng.integers(0, len(v), len(v))].mean() for _ in range(4000)], [2.5, 97.5])
out = dict(finals=len(D), already_lost_won=int(D.won.sum()), expected=round(D.exp.sum(), 1),
           won_pct=round(100 * D.won.mean(), 1), expected_pct=round(100 * D.exp.mean(), 1),
           above_per100=round(100 * v.mean(), 1), ci95=[round(100 * x, 1) for x in ci])
print(json.dumps(out, indent=1)); print(D.tail(8).to_string())
json.dump(out, open("/mnt/project-files/psych-video/analysis/draft6/already_lost.json", "w"), indent=1)
