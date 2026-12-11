import sys, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
P = pd.read_pickle(base.CACHE + "/c7_rated.pkl"); P["player"] = base.canon(P.player)
S = base.series(); S = S[S.need == 3]
Sx = pd.concat([S.assign(Team=S.a, p=S.pa_series, won=(S.wa > S.wb).astype(int)), S.assign(Team=S.b, p=1 - S.pa_series, won=(S.wb > S.wa).astype(int))])
M = P[P.MatchId.isin(S.mid)]
role = P.groupby("player").Role.agg(lambda x: x.value_counts().index[0])
col = "skill_vs_own"
tm = M.groupby(["MatchId", "Team", "player"])[col].mean().reset_index()
tot = tm.groupby(["MatchId", "Team"])[col].transform("sum"); cnt = tm.groupby(["MatchId", "Team"])[col].transform("count")
tm["mates"] = (tot - tm[col]) / (cnt - 1); tm = tm[cnt >= 5]
D = tm.merge(Sx[["mid", "Team", "p", "won"]], left_on=["MatchId", "Team"], right_on=["mid", "Team"])
D["gap"] = D[col] - D.mates; D["role"] = D.player.map(role)
def table(sub, MIN, roles=None):
    g = sub.groupby("player").agg(n=("gap", "size"), own=(col, "mean"), mates=("mates", "mean"), gap=("gap", "mean"), sd=("gap", "std"))
    g["role"] = g.index.map(role); g = g[g.n >= MIN]
    if roles: g = g[g.role.isin(roles)]
    g = g.sort_values("gap"); g["rank_worst_first"] = np.arange(1, len(g) + 1)
    g["ratio"] = g.own / g.mates
    return g
out = []
for lab, sub in (("lost_as_fav", D[(D.won == 0) & (D.p > 0.5)]), ("all_losses", D[D.won == 0]), ("all_series", D)):
    for MIN in (5, 8, 10, 15, 20, 40):
        for roles, rl in ((["Mid"], "mids"), (None, "all roles")):
            g = table(sub, MIN, roles)
            if "Chovy" in g.index:
                c = g.loc["Chovy"]
                out.append(dict(group=lab, min_series=MIN, pool=rl, players=len(g), chovy_rank_worst_first=int(c.rank_worst_first), chovy_n=int(c.n), chovy_gap=round(c.gap, 3), median_gap=round(g.gap.median(), 3)))
O = pd.DataFrame(out); print(O.to_string(index=False))
O.to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_3_chovy_rank_by_pool.csv", index=False)
g = table(D[(D.won == 0) & (D.p > 0.5)], 8, ["Mid"]); print(g.round(3).to_string())
g5 = table(D[(D.won == 0) & (D.p > 0.5)], 5, ["Mid"]); print(len(g5)); print(g5.round(3).head(12).to_string())
g5.round(3).to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_3_mids_gap_lost_as_fav_min5.csv")
ga = table(D[(D.won == 0) & (D.p > 0.5)], 8, None); ga.round(3).to_csv("/mnt/project-files/psych-video/analysis/models-v3/d92_3_all_roles_gap_lost_as_fav_min8.csv")
print(ga.head(10).round(3).to_string())
