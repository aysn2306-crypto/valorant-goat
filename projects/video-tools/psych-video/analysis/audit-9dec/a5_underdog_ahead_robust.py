"""A5 (audit 9 Dec): line 39 says an underdog that gets ahead early in a big game wins 5% less often than with the same
lead in a normal game (c4b: logit win ~ gold lead by era + Elo + big, 7,254 underdog-ahead team-games, -5.0 pts, p .0003).
Robustness checks, same data and model as c4b:
 1) domestic playoffs only (no cross-region games, so Elo's region blind spot can't cause it);
 2) internationals only; 3) Elo recalibrated (d92 found Elo over-confident for big favourites: logit slope ~0.72);
 4) a placebo: favourites ahead (c4b: -0.3, nothing) and underdogs behind (c4b: +0.5, nothing);
 5) by era. Reports the effect in win-chance points at the normal-game rate, with 95% ranges."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
P = n0.load(); T = P.drop_duplicates(["GameId", "Team"]).copy()
T = T[T.team_gd15.notna()].copy(); T["gd"] = T.team_gd15 / 1000
T["intl"] = T.intl.astype(bool); T["playoff"] = T.playoff.astype(bool)
T["big"] = (T.playoff | T.intl).astype(int)
T["era"] = pd.cut(T.year, [2013, 2017, 2021, 2026], labels=["a", "b", "c"]).astype(str)
T["dog"] = (T.exp < 0.5).astype(int)
T["elo_logit_cal"] = 0.72 * T.elo_logit
f = lambda x: 1 / (1 + np.exp(-x))
def fit(d, formula="win ~ gd:C(era) + C(era) + elo_logit + big", term="big"):
    m = smf.logit(formula, data=d).fit(disp=0)
    b, (lo, hi) = m.params[term], m.conf_int().loc[term]
    p0 = d[d[term] == 0].win.mean(); bl = np.log(p0 / (1 - p0))
    return dict(team_games=int(len(d)), big_games=int(d[term].sum()), pts=round(100 * (f(bl + b) - p0), 1),
                pts_ci=[round(100 * (f(bl + lo) - p0), 1), round(100 * (f(bl + hi) - p0), 1)], p=round(float(m.pvalues[term]), 4))
UA = T[(T.dog == 1) & (T.gd > 0)]
out = {"c4b_reproduced_underdog_ahead": fit(UA)}
out["domestic_playoffs_vs_regular_only"] = fit(UA[~UA.intl])
out["internationals_vs_regular"] = fit(UA[~UA.playoff | UA.intl].assign(big=lambda d: d.intl.astype(int)))
out["elo_recalibrated"] = fit(UA, "win ~ gd:C(era) + C(era) + elo_logit_cal + big")
out["with_gold_x_big_interaction"] = fit(UA, "win ~ gd:C(era) + C(era) + elo_logit + big + gd:big")
for era, lab in (("a", "2014-17"), ("b", "2018-21"), ("c", "2022-26")):
    d = UA[UA.era == era]; out[f"era_{lab}"] = fit(d, "win ~ gd + elo_logit + big")
out["placebo_favourite_ahead"] = fit(T[(T.dog == 0) & (T.gd > 0)])
out["placebo_underdog_behind"] = fit(T[(T.dog == 1) & (T.gd < 0)])
json.dump(out, open("/mnt/project-files/psych-video/analysis/audit-9dec/a5_underdog_ahead_robust.json", "w"), indent=1)
for k, v in out.items(): print(f"{k:40s} {v}")
