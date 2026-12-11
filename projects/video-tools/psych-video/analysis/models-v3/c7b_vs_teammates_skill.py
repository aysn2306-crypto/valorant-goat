"""C7b: the c1 test (is Chovy worse than his own teammates when Gen.G loses as the favourite?) redone with the GOAT
model's Skill rating and lane win probability added (c7_skill_wpa.py) instead of CS/min, gold share and KDA z-scores.
Per best-of-five: each player's rating vs his own normal that year, minus his four teammates' average.
Luck test: DerSimonian-Laird real spread across players with 8+ such series; where Chovy ranks among mids."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
P = pd.read_pickle(base.CACHE + "/c7_rated.pkl")
S = base.series(); S = S[S.need == 3]
Sx = pd.concat([S.assign(Team=S.a, p=S.pa_series, won=(S.wa > S.wb).astype(int)), S.assign(Team=S.b, p=1 - S.pa_series, won=(S.wb > S.wa).astype(int))])
M = P[P.MatchId.isin(S.mid)]
role = P.groupby("player").Role.agg(lambda x: x.value_counts().index[0])
out = {}
for col in ("skill_vs_own", "wpa_vs_own"):
    tm = M.groupby(["MatchId", "Team", "player"])[col].mean().reset_index()
    tot = tm.groupby(["MatchId", "Team"])[col].transform("sum"); cnt = tm.groupby(["MatchId", "Team"])[col].transform("count")
    tm["mates"] = (tot - tm[col]) / (cnt - 1); tm = tm[cnt >= 5]
    D = tm.merge(Sx[["mid", "Team", "p", "won", "page", "t"]], left_on=["MatchId", "Team"], right_on=["mid", "Team"])
    D["gap"] = D[col] - D.mates; D["role"] = D.player.map(role)
    D["grp"] = np.select([(D.won == 0) & (D.p > 0.5), D.won == 0], ["lost_as_fav", "lost_as_dog"], "won")
    res = {}
    for lab, sub in (("lost_as_fav", D[D.grp == "lost_as_fav"]), ("won", D[D.won == 1])):
        g = sub.groupby("player").agg(n=("gap", "size"), own=(col, "mean"), mates=("mates", "mean"), gap=("gap", "mean"), v=("gap", "var"))
        g = g[g.n >= (8 if lab == "lost_as_fav" else 20)]
        se2 = (g.v.fillna(g.v.median()) / g.n).clip(lower=1e-6); w = 1 / se2
        mu = float((w * g.gap).sum() / w.sum()); Q = float((w * (g.gap - mu) ** 2).sum())
        tau2 = max(0.0, (Q - (len(g) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
        g["lo"] = g.gap - 1.96 * np.sqrt(se2); g["hi"] = g.gap + 1.96 * np.sqrt(se2); g["role"] = g.index.map(role)
        g = g.sort_values("gap")
        mids = g[g.role == "Mid"]
        r = dict(players=int(len(g)), real_sd=round(float(np.sqrt(tau2)), 3), luck_sd=round(float(np.sqrt(se2.mean())), 3), Q=round(Q, 1), df=int(len(g) - 1))
        for p in ("Chovy", "Faker", "knight (Zhuo Ding)", "ShowMaker", "Caps", "Bdd", "Zeka (Kim Geon-woo)"):
            if p in g.index:
                x = g.loc[p]; r[p] = dict(series=int(x.n), own=round(x.own, 2), mates=round(x.mates, 2), gap=round(x.gap, 2), ci=[round(x.lo, 2), round(x.hi, 2)],
                                          rank_among_mids_worst_first=f"{list(mids.index).index(p) + 1} of {len(mids)}" if p in mids.index else None)
        res[lab] = r
        if lab == "lost_as_fav":
            mids[["n", "own", "mates", "gap", "lo", "hi"]].round(3).to_csv(f"c7b_graph_mids_{col}_gap_lost_as_fav.csv")
    out[col] = res
json.dump(out, open("c7b_vs_teammates_skill.json", "w"), indent=1)
print(json.dumps(out, indent=1))
