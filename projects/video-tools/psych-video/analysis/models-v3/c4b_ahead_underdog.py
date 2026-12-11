"""C4b: underdogs that get AHEAD at 15 in big games: do they convert less than the same lead in a normal game?
(Los Ratones' Vitality game, [39]-[40]: 3,000 up at 15 with playoffs on the line, and lost.)
Logistic regression on underdog games ahead at 15 (team gold 0+): win ~ gold lead (per 1,000, by era) + Elo + big game.
Same for favourites ahead, as the comparison. Clustered by game."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
P = n0.load(); T = P.drop_duplicates(["GameId", "Team"]).copy()
T = T[T.team_gd15.notna()].copy(); T["gd"] = T.team_gd15 / 1000; T["big"] = (T.playoff | T.intl).astype(int)
T["era"] = pd.cut(T.year, [2013, 2017, 2021, 2026], labels=["a", "b", "c"]).astype(str)
T["dog"] = (T.exp < 0.5).astype(int)
out = {}
for lab, d in (("underdog_ahead", T[(T.dog == 1) & (T.gd > 0)]), ("favourite_ahead", T[(T.dog == 0) & (T.gd > 0)]), ("underdog_ahead_2k", T[(T.dog == 1) & (T.gd >= 2)]),
               ("underdog_behind", T[(T.dog == 1) & (T.gd < 0)])):
    m = smf.logit("win ~ gd:C(era) + C(era) + elo_logit + big", data=d).fit(disp=0)
    b, lo, hi = m.params["big"], *m.conf_int().loc["big"]
    p0 = d[d.big == 0].win.mean(); f = lambda x: 1 / (1 + np.exp(-x))
    base_l = np.log(p0 / (1 - p0))
    out[lab] = dict(games=len(d), big_games=int(d.big.sum()), win_rate_normal=round(100 * p0, 1), win_rate_big=round(100 * d[d.big == 1].win.mean(), 1),
                    big_effect_logit=round(b, 3), ci=[round(lo, 3), round(hi, 3)], p=round(m.pvalues["big"], 4),
                    big_effect_pts_at_normal_rate=round(100 * (f(base_l + b) - p0), 1), pts_ci=[round(100 * (f(base_l + lo) - p0), 1), round(100 * (f(base_l + hi) - p0), 1)])
pd.DataFrame(out).T.to_csv("c4b_graph_ahead_at_15_big_vs_normal.csv")
json.dump(out, open("c4b_ahead_underdog.json", "w"), indent=1); print(pd.DataFrame(out).T.to_string())
