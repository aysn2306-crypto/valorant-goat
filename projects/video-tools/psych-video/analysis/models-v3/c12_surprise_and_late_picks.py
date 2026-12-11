"""C12 (plan 9, items 4 and 5).
Item 4, surprise picks: same definition and code path as research/mind-games/mg_tests.py (a champion with 0 picks in
LCK/LPL/LEC/LCS/MSI/Worlds in the previous 60 days, from March 2017), with counts, and a check that the +3.9 doesn't
hang on the 60-day window (30 and 90 days too). Expected win = Elo + the average blue-side edge.
Item 5 (ay: high-spread = played fewer than about 5 times, not 'first time'): late picks (7-10) in important games,
comfort (10+ earlier pro games on the champion) vs low-played (0-4 earlier games) high-spread champions (spread above
average) and low-played blind-safe ones. Same 'fair' model as c3: player-and-month fixed effects, Elo + side held,
clustered by game. Also the stricter decider set (either team one loss from going out)."""
import sys, glob, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
from collections import defaultdict, deque
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
G = base.games().copy()
G["lp"] = np.log(G.e1 / (1 - G.e1))
X = np.c_[np.ones(len(G)), G.lp.values]; yv = G.y1.values.astype(float); beta = np.zeros(2)
for _ in range(25):
    pr = 1 / (1 + np.exp(-X @ beta)); Wt = pr * (1 - pr); beta += np.linalg.solve(X.T @ (X * Wt[:, None]), X.T @ (yv - pr))
G["p_blue_adj"] = 1 / (1 + np.exp(-(beta[0] + beta[1] * G.lp)))
def ci(x, p):
    x, p = np.asarray(x, float), np.asarray(p, float); n = len(x)
    d = 100 * (x.mean() - p.mean()); se = 100 * np.sqrt((p * (1 - p)).sum()) / n
    return dict(n=int(n), actual=round(100 * x.mean(), 1), expected=round(100 * p.mean(), 1), above=round(d, 1), ci=[round(d - 1.96 * se, 1), round(d + 1.96 * se, 1)])
P = pd.concat([pd.read_csv(f, dtype=str) for f in glob.glob(base.R + "/picks_*.csv")]).drop_duplicates("GameId")
P = P.merge(G[["GameId", "t", "y1", "p_blue_adj", "intl", "playoff", "year"]], on="GameId")
rows = []
for side_, pre in (("blue", "Team1"), ("red", "Team2")):
    for k in range(1, 6):
        rows.append(pd.DataFrame({"GameId": P.GameId, "t": P.t, "champ": P[f"{pre}Pick{k}"], "side": side_,
                                  "win": np.where(side_ == "blue", P.y1, 1 - P.y1), "exp": np.where(side_ == "blue", P.p_blue_adj, 1 - P.p_blue_adj),
                                  "big": P.intl | P.playoff, "intl": P.intl, "year": P.year}))
K = pd.concat(rows).dropna(subset=["champ"]).sort_values("t").reset_index(drop=True); K["champ"] = K.champ.str.strip()
hist = defaultdict(deque); c30, c60, c90 = [], [], []
for r in K.itertuples():
    h = hist[r.champ]
    while h and (r.t - h[0]).days > 90: h.popleft()
    d = [(r.t - x).days for x in h]
    c30.append(sum(x <= 30 for x in d)); c60.append(sum(x <= 60 for x in d)); c90.append(len(d)); h.append(r.t)
K["p30"], K["p60"], K["p90"] = c30, c60, c90
K = K[K.t >= "2017-03-01"]
out = {"item4_surprise": {"definition": "a champion with 0 picks in LCK, LPL, LEC, LCS, MSI or Worlds in the previous 60 days (March 2017 to Nov 2026)",
                          "all_picks": int(len(K)), "surprise_picks_all": int((K.p60 == 0).sum()), "surprise_picks_big_games": int(((K.p60 == 0) & K.big).sum()),
                          "surprise_picks_regular_season": int(((K.p60 == 0) & ~K.big).sum()),
                          "surprise_picks_at_worlds_msi": int(((K.p60 == 0) & K.intl).sum())}}
for w in ("p30", "p60", "p90"):
    TG = K.groupby(["GameId", "side"]).agg(win=("win", "first"), exp=("exp", "first"), big=("big", "first"), s=(w, lambda s: (s == 0).any())).reset_index()
    out["item4_surprise"][f"window_{w[1:]}_days"] = dict(big=ci(TG[TG.s & TG.big].win, TG[TG.s & TG.big].exp), regular=ci(TG[TG.s & ~TG.big].win, TG[TG.s & ~TG.big].exp))
# ---- item 5 ----
Q = n0.load(); Q = Q[(Q.year >= 2017) & Q.slot.notna() & Q.spread.notna()].copy()
Q["spread_z"] = (Q.spread - Q.spread.mean()) / Q.spread.std()
Q["grp"] = np.select([Q.prior_champ >= 10, (Q.prior_champ <= 4) & (Q.spread_z > 0), (Q.prior_champ <= 4) & (Q.spread_z <= 0)],
                     ["comfort", "lowplayed_high_spread", "lowplayed_blind_safe"], "other")
Q["late"] = Q.slot >= 7; Q["decider"] = ((Q.facing_elim == 1) | (Q.match_point == 1)).astype(int)
Q["pm"] = Q.player + "_" + Q.t.dt.strftime("%Y-%m"); Q["wae"] = Q.win - Q.exp
def fit(d, y):
    d = d[d.grp != "other"].dropna(subset=[y, "elo_logit"]); d = d[d.groupby("pm").grp.transform("nunique") > 1]
    m = smf.ols(f"{y} ~ C(grp, Treatment('comfort')) + elo_logit + C(side) + C(pm)", data=d).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.GameId)[0]})
    r = {}
    for g in ("lowplayed_high_spread", "lowplayed_blind_safe"):
        k = f"C(grp, Treatment('comfort'))[T.{g}]"; s = 100 if y == "win" else 1
        r[g] = dict(effect=round(s * m.params[k], 1), lo=round(s * m.conf_int().loc[k, 0], 1), hi=round(s * m.conf_int().loc[k, 1], 1), p=round(m.pvalues[k], 3))
    r["picks_used"] = d.grp.value_counts().to_dict(); return r
res = {}
for lab, d in (("late_big_games", Q[Q.late & (Q.important == 1)]), ("late_deciders", Q[Q.late & (Q.decider == 1) & (Q.important == 1)]),
               ("late_regular", Q[Q.late & (Q.important == 0)])):
    looks = d[d.grp != "other"].groupby("grp").agg(picks=("win", "size"), win_rate=("win", "mean"), elo_expected=("exp", "mean"), above_elo=("wae", "mean"), lane15=("lane_res", "mean")).round(3)
    res[lab] = dict(looks_like=looks.reset_index().to_dict("records"), fair_win_pts_vs_comfort=fit(d, "win"), fair_lane_gold_vs_comfort=fit(d.assign(lane=d.lane_res), "lane"))
out["item5_late_picks"] = res
rows = []
for lab in ("late_big_games", "late_deciders", "late_regular"):
    lk = {r["grp"]: r for r in res[lab]["looks_like"]}
    for g in ("lowplayed_high_spread", "lowplayed_blind_safe"):
        f = res[lab]["fair_win_pts_vs_comfort"][g]
        rows.append(dict(games=lab, pick=g, picks=lk[g]["picks"], comfort_picks=lk["comfort"]["picks"],
                         looks_like_pts_vs_comfort=round(100 * (lk[g]["above_elo"] - lk["comfort"]["above_elo"]), 1),
                         fair_pts_vs_comfort=f["effect"], fair_lo=f["lo"], fair_hi=f["hi"], lane_gold_vs_comfort=res[lab]["fair_lane_gold_vs_comfort"][g]["effect"]))
pd.DataFrame(rows).to_csv("c12_graph_late_comfort_vs_lowplayed.csv", index=False)
json.dump(out, open("c12_surprise_and_late_picks.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
