"""FU1b (6 Dec 2026): is Elo worse at calling LPL best of fives, before fearless too? Game-level calibration slope
(1.0 = Elo's game chances are right; under 1 = too sure of itself), pre-game Elo, best-of-five and best-of-three games,
LPL vs everywhere else, 2015-24 vs fearless. Same series set as fu_base (no promotion/qualifier, no LPL 2024 trial)."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v3"); import fu_base as fb
S = fb.series(); G = fb.base.games(); G = G[G.MatchId.isin(S.mid)].copy()
G["x"] = fb.lg(G.e1.values); G["F"] = (G.year >= 2025).astype(int); G["lpl"] = G.OverviewPage.str.startswith("LPL").astype(int)
out = {}
for need, fmt in ((3, "bo5"), (2, "bo3")):
    for lpl in (1, 0):
        for F in (0, 1):
            d = G[(G.need == need) & (G.lpl == lpl) & (G.F == F)]
            m = smf.logit("y1 ~ x", d).fit(disp=0)
            out[f"{fmt} {'LPL' if lpl else 'not LPL'} {'fearless' if F else '2015-24'}"] = dict(games=int(len(d)), slope=round(m.params.x, 3), ci=[round(v, 3) for v in m.conf_int().loc["x"]])
# the one fearless big favourite c29 had that the clean set drops
B = fb.base.series(); B = B[(B.need == 3) & (B.t.dt.year >= 2025)]; pf = np.maximum(B.pa_series, 1 - B.pa_series)
drop = B[(pf >= 0.8) & ~B.mid.isin(S.mid)]; out["c29_series_not_in_clean_set"] = drop[["mid", "page"]].to_dict("records")
json.dump(out, open("fu1b_lpl_elo.json", "w"), indent=1); print(json.dumps(out, indent=1))
