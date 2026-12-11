"""A5b: is the international part of line 39's effect (a5: -9.9 pts at Worlds/MSI, -1.1 in domestic playoffs) Elo's region
blind spot? Re-run c4b on international + regular-season games with the underdog decided and Elo replaced by A4's
region-corrected expectation (offsets learned only from earlier international games)."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
src = open("/mnt/project-files/psych-video/analysis/audit-9dec/a4_regions_oos.py").read().split("R = pd.concat(rows)")[0]
ns = {"__doc__": ""}; exec(compile(src, "a4_part", "exec"), ns)
R = pd.concat(ns["rows"])[["gid", "team", "exp_corr"]].rename(columns={"gid": "GameId", "team": "Team"})
P = n0.load(); T = P.drop_duplicates(["GameId", "Team"]).copy()
T = T[T.team_gd15.notna()].copy(); T["gd"] = T.team_gd15 / 1000
T["intl"] = T.intl.astype(bool); T["playoff"] = T.playoff.astype(bool)
T = T.merge(R, on=["GameId", "Team"], how="left")
T["exp2"] = np.where(T.intl & T.exp_corr.notna(), T.exp_corr, T.exp)
T["elo2_logit"] = np.log(T.exp2 / (1 - T.exp2))
T["era"] = pd.cut(T.year, [2013, 2017, 2021, 2026], labels=["a", "b", "c"]).astype(str)
T = T[T.year >= 2017]
f = lambda x: 1 / (1 + np.exp(-x)); out = {}
for lab, dogcol, elocol in (("plain_elo_2017_26", "exp", "elo_logit"), ("region_corrected_2017_26", "exp2", "elo2_logit")):
    d = T[(T[dogcol] < 0.5) & (T.gd > 0) & (~T.playoff | T.intl)].copy(); d["big"] = d.intl.astype(int)
    m = smf.logit(f"win ~ gd:C(era) + C(era) + {elocol} + big", data=d).fit(disp=0)
    b, (lo, hi) = m.params["big"], m.conf_int().loc["big"]; p0 = d[d.big == 0].win.mean(); bl = np.log(p0 / (1 - p0))
    out[lab] = dict(team_games=int(len(d)), intl_games=int(d.big.sum()), pts=round(100 * (f(bl + b) - p0), 1), pts_ci=[round(100 * (f(bl + lo) - p0), 1), round(100 * (f(bl + hi) - p0), 1)], p=round(float(m.pvalues["big"]), 4))
json.dump(out, open("/mnt/project-files/psych-video/analysis/audit-9dec/a5b_underdog_ahead_region.json", "w"), indent=1)
print(json.dumps(out, indent=1))
