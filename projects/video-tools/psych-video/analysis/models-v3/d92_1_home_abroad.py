import sys, pandas as pd, numpy as np
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
P = pd.read_pickle(base.CACHE + "/c7_rated.pkl")
P["player"] = base.canon(P.player)
M = P[P.Role == "Mid"].copy()
pct = lambda v: round(float((M.skill < v).mean() * 100))
rng = np.random.default_rng(1)
def boot(x, B=2000):
    x = np.asarray(x); i = rng.integers(0, len(x), (B, len(x))); m = x[i].mean(1); return np.percentile(m, [5, 95]).round(2)
c = M[M.player == "Chovy"]
rows = []
for y in range(2019, 2027):
    for intl in (False, True):
        s = c[(c.year == y) & (c.intl == intl)]
        if len(s): rows.append(dict(year=y, where="abroad" if intl else "LCK", games=len(s), skill=round(s.skill.mean(), 2), pct=pct(s.skill.mean()), win=round(s.win.mean() * 100)))
T = pd.DataFrame(rows); print(T.to_string(index=False))
T.to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_1_chovy_home_abroad_by_year.csv", index=False)
# final
f = c[c.OverviewPage.str.contains("2026 Season World Championship") & c.final].sort_values("t")
print(f[["Champion", "win", "skill", "skill_vs_own"]].round(2).to_string()); print("final mean", round(f.skill.mean(), 2), pct(f.skill.mean()))
# rank of final games among all Worlds 2026 mid games
w = M[M.OverviewPage.str.contains("2026 Season World Championship")]
print("worlds26 mid games", len(w), "final games pct within worlds26 mids:", [round(float((w.skill < v).mean()*100)) for v in f.skill])
# peers 2022-26 abroad minus home
X = M[M.year >= 2022]
g = X.groupby(["player", "intl"]).skill.agg(["mean", "size"]).unstack()
g = g[(g[("size", True)] >= 30) & (g[("size", False)] >= 100)]
g["gap"] = g[("mean", True)] - g[("mean", False)]
out = pd.DataFrame({"home": g[("mean", False)].round(2), "abroad": g[("mean", True)].round(2), "intl_games": g[("size", True)].astype(int), "gap": g.gap.round(2)}).sort_values("gap")
print(out.to_string()); out.to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_1_mids_abroad_minus_home_2022_26.csv")
ch = c[c.year >= 2022]; a = ch[ch.intl].skill.values; h = ch[~ch.intl].skill.values
bb = [rng.choice(a, len(a)).mean() - rng.choice(h, len(h)).mean() for _ in range(3000)]
print("Chovy gap 2022-26", round(a.mean() - h.mean(), 2), np.percentile(bb, [5, 95]).round(2))
