"""P7 (audit, ay approved 9 Dec): does a break before Worlds help? Team-level rest test (like NBA rest-vs-rust studies).
For every team at Worlds 2016-2026: days from its last game outside Worlds (domestic league, playoffs, regional
qualifier, MSI) to its first Worlds game (Play-In or Main Event). Result = Worlds wins minus Elo's expected wins, per 100
games (same Elo as every psych number: models-v2/base.py). Split by rest length; bootstrap CI by team-event."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
G = base.games().copy(); G["t"] = pd.to_datetime(G["t"])
G["worlds"] = G.OverviewPage.str.contains("World Championship", na=False)
G["wyear"] = G.year
rows = []
for y in range(2016, 2027):
    W = G[G.worlds & (G.year == y)]
    if W.empty: continue
    for tm in set(W.Team1) | set(W.Team2):
        w = W[(W.Team1 == tm) | (W.Team2 == tm)]
        first = w.t.min()
        prev = G[(~G.worlds) & ((G.Team1 == tm) | (G.Team2 == tm)) & (G.t < first)]
        if prev.empty: continue
        rest = (first - prev.t.max()).days
        won = np.where(w.Team1 == tm, w.y1, 1 - w.y1); exp = np.where(w.Team1 == tm, w.e1, 1 - w.e1)
        rows.append(dict(year=y, team=tm, rest_days=rest, games=len(w), above=float((won - exp).sum())))
R = pd.DataFrame(rows)
R = R[R.rest_days <= 120]  # a team with no game in 4 months = data gap, not a break
bins = [(0, 20), (21, 35), (36, 60), (61, 120)]
rng = np.random.default_rng(7); out = {}
for a, b in bins:
    s = R[(R.rest_days >= a) & (R.rest_days <= b)]
    if s.empty: continue
    v = 100 * s.above.sum() / s.games.sum()
    bs = [100 * s.iloc[i].above.sum() / s.iloc[i].games.sum() for i in [rng.integers(0, len(s), len(s)) for _ in range(2000)]]
    out[f"{a}-{b} days"] = dict(teams=len(s), games=int(s.games.sum()), above_per100=round(v, 1), ci95=[round(float(np.percentile(bs, 2.5)), 1), round(float(np.percentile(bs, 97.5)), 1)])
r = np.corrcoef(R.rest_days, R.above / R.games)[0, 1]
out["corr_rest_vs_above_per_game"] = round(float(r), 3); out["teams_total"] = len(R)
print(json.dumps(out, indent=1)); R.to_csv("p7_rest_teams.csv", index=False); json.dump(out, open("p7_rest.json", "w"), indent=1)
print(R.sort_values("rest_days").tail(8).to_string())
