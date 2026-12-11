"""M1 Elo calibration (does our Elo mean what it says?) and M2 pressure index (Tango's Leverage Index for a series).
M1: bin every game by the favourite's Elo chance; actual vs said, per stage. Logistic recalibration slope by stage:
    slope 1 = Elo's gaps hold; slope < 1 = favourites win less than Elo says (the gap 'shrinks', what choking predicts).
M2: leverage of a game = P(win series | win this game) - P(win series | lose it), from the pre-series game chance.
    Game 5 of a best-of-five = the maximum. Leverage Index (LI) = leverage / its average over all series games.
    Test: favourite's actual minus expected by LI band, and logistic y ~ logit(p) + logit(p):LI (+ stage dummies).
    If pressure makes favourites freeze, the interaction is negative (the favourite's edge shrinks as LI rises)."""
import sys, json, numpy as np, pandas as pd, statsmodels.api as sm
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
G = base.games(); S = base.series()
rng = np.random.default_rng(7)
G["pf"] = np.maximum(G.e1, 1 - G.e1); G["yf"] = np.where(G.e1 >= 0.5, G.y1, 1 - G.y1)
G["stage"] = np.select([G.final, (G.need == 3), G.playoff], ["finals", "other best-of-fives", "other playoffs"], "regular season")

def boot_gap(o, e, n=2000):
    v = o - e; b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(n)]
    return [round(100 * x, 1) for x in np.percentile(b, [2.5, 97.5])]

out = {}
# ---------- M1 calibration
bins = [0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 1.0]
G["bin"] = pd.cut(G.pf, bins, include_lowest=True)
cal = {}
for st, d in [("all", G), ("regular season", G[G.stage == "regular season"]), ("best-of-fives and finals", G[G.need == 3])]:
    t = d.groupby("bin", observed=True).agg(games=("yf", "size"), said=("pf", "mean"), won=("yf", "mean"))
    cal[st] = [dict(bin=str(i), games=int(r.games), elo_said=round(100 * r.said, 1), won=round(100 * r.won, 1)) for i, r in t.iterrows()]
out["calibration"] = cal
G17 = G[G.year >= 2017]
out["brier_2017_on"] = round(float(np.mean((G17.e1 - G17.y1) ** 2)), 4)
out["brier_coinflip"] = 0.25
lg = lambda p: np.log(p / (1 - p))
slopes = {}
for st in ["regular season", "other playoffs", "other best-of-fives", "finals"]:
    d = G[G.stage == st]
    m = sm.Logit(d.yf.values, sm.add_constant(lg(d.pf.values))).fit(disp=0)
    slopes[st] = dict(games=len(d), slope=round(m.params[1], 2), ci=[round(x, 2) for x in m.conf_int()[1]])
out["recalibration_slope_by_stage"] = slopes

# ---------- M2 leverage index inside series (best-of-3 and best-of-5)
rows = []
for s in S[S.need >= 2].itertuples():
    p = s.pa_game; n = 2 * s.need - 1; wa = wb = 0
    for k, (ya, ba) in enumerate(zip(s.seq, s.blue_a)):
        # chance A wins the series from (wa, wb) if A wins / loses this game
        def win_from(x, y):
            need = s.need; from math import comb
            ra, rb = need - x, need - y
            if ra <= 0: return 1.0
            if rb <= 0: return 0.0
            return sum(comb(ra - 1 + j, j) * p ** ra * (1 - p) ** j for j in range(rb))
        lev = win_from(wa + 1, wb) - win_from(wa, wb + 1)
        fav_is_a = p >= 0.5
        rows.append(dict(mid=s.mid, need=s.need, final=s.final, intl=s.intl, k=k + 1, lev=lev,
                         pf=max(p, 1 - p), yf=ya if fav_is_a else 1 - ya, blue_f=ba if fav_is_a else 1 - ba,
                         score=f"{wa}-{wb}"))
        wa += ya; wb += 1 - ya
L = pd.DataFrame(rows)
L["LI"] = L.lev / L.lev.mean()
L["band"] = pd.cut(L.LI, [0, 0.75, 1.25, 1.75, 10], labels=["low (under 0.75)", "normal (0.75-1.25)", "high (1.25-1.75)", "maximum (1.75+)"])
band = {}
for b, d in L.groupby("band", observed=True):
    band[str(b)] = dict(games=len(d), fav_said=round(100 * d.pf.mean(), 1), fav_won=round(100 * d.yf.mean(), 1),
                        gap=round(100 * (d.yf - d.pf).mean(), 1), ci=boot_gap(d.yf.values, d.pf.values),
                        mean_LI=round(d.LI.mean(), 2))
out["leverage_bands"] = band
X = pd.DataFrame({"lp": lg(L.pf), "lpLI": lg(L.pf) * L.LI, "blue": L.blue_f, "final": L.final.astype(int)})
m = sm.Logit(L.yf.values, sm.add_constant(X)).fit(disp=0, cov_type="cluster", cov_kwds={"groups": pd.factorize(L.mid)[0]})
out["leverage_logit"] = dict(games=len(L), coef={k: round(v, 3) for k, v in m.params.items()},
                             ci={k: [round(a, 3), round(b, 3)] for k, (a, b) in m.conf_int().iterrows()})
# what the interaction means in plain terms: a 65% favourite at LI 0.5 vs LI 2.0
def pred(pf, li, blue=0.5, fin=0):
    x = np.array([1, lg(pf), lg(pf) * li, blue, fin]); return float(1 / (1 + np.exp(-x @ m.params.values)))
out["leverage_example_65pct_fav"] = {f"LI {li}": round(100 * pred(0.65, li), 1) for li in (0.5, 1.0, 2.0, 2.4)}
# max leverage games only: game 5 of best-of-5 and game 3 of best-of-3, finals vs not
for lab, d in [("game 5 of a best-of-five", L[(L.need == 3) & (L.k == 5)]), ("game 3 of a best-of-three", L[(L.need == 2) & (L.k == 3)]),
               ("game 5 of a final", L[(L.need == 3) & (L.k == 5) & L.final])]:
    out[lab] = dict(games=len(d), fav_said=round(100 * d.pf.mean(), 1), fav_won=round(100 * d.yf.mean(), 1),
                    gap=round(100 * (d.yf - d.pf).mean(), 1), ci=boot_gap(d.yf.values, d.pf.values))
L.to_csv("leverage_games.csv.gz", index=False)
json.dump(out, open("m1_m2_pressure.json", "w"), indent=1)
print(json.dumps(out, indent=1))
