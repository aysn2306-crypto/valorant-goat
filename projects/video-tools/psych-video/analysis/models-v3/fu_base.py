"""Shared set-up for the FEARLESS-UPSETS.md scripts (6 Dec 2026, thread "Explain why Fearless causes more upsets").
Same games and the same Elo as every psych number (models-v2/base.py: Leaguepedia LCK/LPL/LEC/LCS/Worlds/MSI, K 28,
25% pull to 1500 each new year). Series set used here:
  - 2015-2026 (2014 left out: every team starts at 1500 that year),
  - promotion/relegation and qualifier series left out (challenger teams have almost no games, so their Elo is a guess),
  - the LPL 2024 Summer Placements left out (the LPL's fearless trial),
  - fearless = 2025-26 (checked from the picks in c15: no champion repeats in any series from 2025).
Big favourite = Elo series chance 80%+ (uncorrected, the same number c29 and line F4 used)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
from scipy.special import expit
from math import comb
BAD = "Promotion|Qualifier|LPL/2024 Season/Summer Placements"
def lg(p): p = np.clip(p, 1e-4, 1 - 1e-4); return np.log(p / (1 - p))
def league(p):
    if p.startswith(("LCK", "Champions")): return "LCK"
    if p.startswith("LPL"): return "LPL"
    if p.startswith(("LEC", "EU LCS")): return "LEC"
    if p.startswith(("LCS", "NA LCS")): return "LCS"
    if "World" in p: return "Worlds"
    if "Mid-Season" in p: return "MSI"
    return "other"
def window(y): s = y - (y - 2015) % 2; return f"{s}-{str(s + 1)[2:]}"
def series(G=None):
    S = base.series(G) if G is not None else base.series()
    S = S.copy(); S["year"] = S.t.dt.year
    S = S[~S.page.str.contains(BAD, regex=True) & (S.year >= 2015)].copy()
    fa = S.pa_series >= 0.5
    S["fav"] = np.where(fa, S.a, S.b); S["dog"] = np.where(fa, S.b, S.a)
    S["pf"] = np.where(fa, S.pa_series, 1 - S.pa_series)          # Elo series chance of the favourite
    S["pg"] = np.where(fa, S.pa_game, 1 - S.pa_game)              # Elo game chance of the favourite (before game 1)
    S["fw"] = np.where(fa, S.wa, S.wb); S["dw"] = np.where(fa, S.wb, S.wa)
    S["fav_won"] = (S.fw > S.dw).astype(int); S["ya"] = (S.wa > S.wb).astype(int)
    S["F"] = (S.year >= 2025).astype(int)
    S["era"] = np.where(S.F == 1, "fearless 2025-26", np.where(S.year >= 2021, "2021-24", "2015-20"))
    S["lg"] = S.page.map(league); S["lpl"] = (S.lg == "LPL").astype(int); S["win"] = S.year.map(window)
    S["xg"] = lg(S.pa_game.values); S["fseq"] = [[int(v == (1 if p >= 0.5 else 0)) for v in s] for s, p in zip(S.seq, S.pa_series)]
    return S
def pbo(p, n):
    need = n // 2 + 1; q = 1 - p
    return sum(comb(need - 1 + k, k) * p ** need * q ** k for k in range(need))
GH_X, GH_W = np.polynomial.hermite.hermgauss(40)
def p_series_model(x, beta, sigma, n=5):
    """series chance under the series-form model: game chance expit(beta*x + u), u ~ N(0, sigma) shared by the whole series"""
    z = np.sqrt(2) * sigma * GH_X
    return float((GH_W * pbo(expit(beta * x + z), n)).sum() / np.sqrt(np.pi))
