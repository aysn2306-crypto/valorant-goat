"""FU1 (6 Dec 2026, ay's draft 9.7 note P25 on F4): do big favourites lose best of fives more since fearless?
Every two-year window 2015-26, not just 2021-24 vs 2025-26 (c29). Raw Elo as in c29, plus league split, best of threes,
logistic tests with and without the LPL, and Elo with other K values. Writes fu1_*.csv and fu1_upsets_by_era.json."""
import sys, json, os, glob, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v3"); import fu_base as fb
base = fb.base
S = fb.series(); out = {}
B5 = S[S.need == 3]; B3 = S[S.need == 2]
def tab(d, by):
    g = d.groupby(by).agg(series=("fav_won", "size"), upsets=("fav_won", lambda x: int((1 - x).sum())), elo_expected=("pf", lambda x: round(float((1 - x).sum()), 1)),
                          elo_series_chance=("pf", "mean"))
    g["upset_rate"] = (g.upsets / g.series).round(3); g["one_in"] = (g.series / g.upsets).round(1); g["vs_elo"] = (g.upsets / g.elo_expected).round(2)
    return g.round(3)
# 1) the c29 comparison, reproduced on the clean set
out["c29_repro_80plus"] = tab(B5[(B5.pf >= 0.8) & (B5.year >= 2021)], "era").reset_index().to_dict("records")
# 2) every window, big favourites 80%+ (graph csv) and other cut-offs
w = tab(B5[B5.pf >= 0.8], "win").reset_index(); w.to_csv("fu1_graph_big_fav_upsets_by_window.csv", index=False)
out["bo5_80plus_by_window"] = w.to_dict("records")
out["bo5_80plus_by_era"] = tab(B5[B5.pf >= 0.8], "era").reset_index().to_dict("records")
out["bo5_by_cutoff"] = {f"{c:.2f}+": tab(B5[B5.pf >= c], "era").reset_index().to_dict("records") for c in (0.7, 0.75, 0.8, 0.85, 0.9)}
out["bo5_all_favourites_by_era"] = tab(B5, "era").reset_index().to_dict("records")
out["bo5_by_band_fearless_vs_2015_24"] = tab(B5.assign(band=pd.cut(B5.pf, [0.5, 0.65, 0.8, 1.0]).astype(str), e2=np.where(B5.F == 1, "fearless", "2015-24")), ["band", "e2"]).reset_index().to_dict("records")
# 3) league split
lgt = tab(B5[B5.pf >= 0.8].assign(e2=lambda x: np.where(x.F == 1, "fearless", "2015-24")), ["lg", "e2"]).reset_index(); lgt.to_csv("fu1_big_fav_by_league.csv", index=False)
out["bo5_80plus_by_league"] = lgt.to_dict("records")
# 4) best of threes
out["bo3_80plus_by_window"] = tab(B3[B3.pf >= 0.8], "win").reset_index().to_dict("records")
# 5) logistic tests: favourite won ~ its Elo series chance (log-odds) + fearless (+ LPL)
B5 = B5.assign(xf=fb.lg(B5.pf.values)); B3 = B3.assign(xf=fb.lg(B3.pf.values))
tests = {}
for fmt, d in (("bo5", B5), ("bo3", B3)):
    for lab, dd in (("all favourites", d), ("favourites 70%+", d[d.pf >= 0.7]), ("favourites 80%+", d[d.pf >= 0.8])):
        for spec in ("fav_won ~ xf + F", "fav_won ~ xf + F + lpl"):
            m = smf.logit(spec, dd).fit(disp=0)
            # turn the fearless term into extra upsets per 100 series at that group's average chance
            p0 = m.predict(dd.assign(F=0)).mean(); p1 = m.predict(dd.assign(F=1)).mean()
            tests[f"{fmt} | {lab} | {spec}"] = dict(series=int(len(dd)), fearless_logit=round(m.params.F, 3), p=round(m.pvalues.F, 3),
                                                   ci=[round(x, 3) for x in m.conf_int().loc["F"]], extra_upsets_per_100=round(100 * (p0 - p1), 1),
                                                   lpl=(round(m.params.lpl, 3), round(m.pvalues.lpl, 3)) if "lpl" in spec else None)
out["logistic_tests"] = tests
# 6) Elo with other K values (same pull), big favourites 80%+
def games_k(K):
    G = pd.concat([pd.read_csv(x, dtype=str) for x in glob.glob(base.R + "/games_*.csv")]).drop_duplicates("GameId")
    G["t"] = pd.to_datetime(G["DateTime UTC"]); G = G.sort_values("t").reset_index(drop=True)
    elo, ly, E = {}, {}, []
    for r in G.itertuples():
        a, b, y = r.Team1, r.Team2, r.t.year
        for tm in (a, b):
            elo.setdefault(tm, 1500.0)
            if ly.get(tm, y) != y: elo[tm] = 1500 + (elo[tm] - 1500) * base.PULL
            ly[tm] = y
        ea = 1 / (1 + 10 ** ((elo[b] - elo[a]) / 400)); E.append(ea)
        if r.WinTeam in (a, b):
            s = 1.0 if r.WinTeam == a else 0.0; elo[a] += K * (s - ea); elo[b] -= K * (s - ea)
    G["e1"] = E; G = G[(G.WinTeam == G.Team1) | (G.WinTeam == G.Team2)].copy()
    G["y1"] = (G.WinTeam == G.Team1).astype(int); G["len"] = pd.to_numeric(G["Gamelength Number"], errors="coerce")
    G["n"] = pd.to_numeric(G["N GameInMatch"], errors="coerce")
    w = G.groupby(["MatchId", "WinTeam"]).size().groupby("MatchId").max(); G["need"] = G.MatchId.map(w)
    pg = G.OverviewPage.str.lower() + " " + G.MatchId.str.lower()
    G["intl"] = pg.str.contains("world championship|mid-season"); G["final"] = pg.str.contains("final") & (G.need == 3); G["year"] = G.t.dt.year
    return G
ksens = {}
keep = base.CACHE
for K in (20, 28, 40):
    base.CACHE = f"/tmp/fu-k{K}"; os.makedirs(base.CACHE, exist_ok=True)     # never overwrite the shared series cache
    SK = fb.series(games_k(K)); d = SK[(SK.need == 3) & (SK.pf >= 0.8)].assign(e2=lambda x: np.where(x.F == 1, "fearless", "2015-24"))
    ksens[f"K {K}"] = tab(d, "e2").reset_index().to_dict("records")
base.CACHE = keep
out["elo_k_sensitivity_bo5_80plus"] = ksens
# 7) every big-favourite upset, for the fan check
U = S[(S.need == 3) & (S.pf >= 0.8) & (S.fav_won == 0)][["t", "page", "fav", "dog", "fw", "dw", "pf", "era"]].copy()
U["score"] = U.fw.astype(str) + "-" + U.dw.astype(str); U["t"] = U.t.dt.strftime("%Y-%m-%d"); U.drop(columns=["fw", "dw"]).round(3).to_csv("fu1_big_fav_upsets_list.csv", index=False)
out["upset_scores_by_era"] = {e: d.score.value_counts().to_dict() for e, d in U.groupby("era")}
json.dump(out, open("fu1_upsets_by_era.json", "w"), indent=1, default=str)
print(json.dumps({k: out[k] for k in ("bo5_80plus_by_window", "bo5_80plus_by_era", "elo_k_sensitivity_bo5_80plus")}, indent=0, default=str)[:4000])
for k, v in tests.items(): print(k, v)
