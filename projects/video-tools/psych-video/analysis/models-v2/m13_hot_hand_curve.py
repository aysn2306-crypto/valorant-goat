"""M13 Hot-hand curve for the momentum graph (Jxmy NBA Myths E-F0qcmdWRA g05 'The hot hand effect' layout:
difference between actual and expected after 1, 2, 3, 4 straight wins).
Across a team's own games in order (any stage, same year): after N straight game wins (and N straight losses),
actual win % minus the Elo chance before that game. Elo updates after every game, so the expectation already
'knows' the streak's games. Bootstrap 95% ranges over games."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
G = base.games().sort_values("t")
rows = []; streak = {}
for r in G.itertuples():
    for tm, y, p in ((r.Team1, r.y1, r.e1), (r.Team2, 1 - r.y1, 1 - r.e1)):
        k = (tm, r.year); s = streak.get(k, 0)
        rows.append(dict(s=s, won=y, exp=p))
        streak[k] = (s + 1 if s >= 0 else 1) if y else (s - 1 if s <= 0 else -1)
D = pd.DataFrame(rows); rng = np.random.default_rng(23); out = {}
for lab, cond in [("after_%d_straight_wins" % n, D.s == n) for n in (1, 2, 3, 4)] + [("after_5plus_straight_wins", D.s >= 5)] + \
                 [("after_%d_straight_losses" % n, D.s == -n) for n in (1, 2, 3, 4)] + [("after_5plus_straight_losses", D.s <= -5)]:
    d = D[cond]; v = (d.won - d.exp).values
    b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    out[lab] = dict(games=len(d), won=round(100 * d.won.mean(), 1), elo_said=round(100 * d.exp.mean(), 1),
                    diff=round(100 * v.mean(), 1), ci=[round(100 * x, 1) for x in np.percentile(b, [2.5, 97.5])])
json.dump(out, open("m13_hot_hand_curve.json", "w"), indent=1); print(json.dumps(out, indent=1))
