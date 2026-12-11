"""FU4 (6 Dec 2026): line F5 (which teams handled fearless best of fives better). Each series' expected result comes from
the 2015-24 Elo + series-form model (FU2: beta 0.953, sigma 0.514), so big-favourite overconfidence is already removed.
Then: is "series won above expectation" a real team trait? Split-half reliability within each era (random halves of a
team's series, teams with 10+, 500 splits, Spearman-Brown), team spread vs pure-luck spread, and 2021-24 vs fearless."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v3"); import fu_base as fb
fm = json.load(open("fu2_series_form.json"))["model"]["2015-24"]; BETA, SIG = fm["beta"], fm["sigma"]
S = fb.series(); S = S[S.need == 3].copy()
S["p_model"] = [fb.p_series_model(x, BETA, SIG) for x in S.xg]
L = pd.concat([S.assign(team=S.a, won=S.ya, exp=S.p_model), S.assign(team=S.b, won=1 - S.ya, exp=1 - S.p_model)]); L["res"] = L.won - L.exp
out = {"model": dict(beta=BETA, sigma=SIG)}; rng = np.random.default_rng(5); rel = {}
for era in ("2015-20", "2021-24", "fearless 2025-26"):
    d = L[L.era == era]; cnt = d.groupby("team").size(); tms = cnt[cnt >= 10].index; d = d[d.team.isin(tms)]; rs = []
    for _ in range(500):
        h = rng.random(len(d)) < 0.5; a = d[h].groupby("team").res.mean(); b = d[~h].groupby("team").res.mean(); j = a.index.intersection(b.index)
        rs.append(np.corrcoef(a[j], b[j])[0, 1])
    r = float(np.mean(rs)); v = d.groupby("team").apply(lambda x: pd.Series({"per10": 10 * x.res.mean(), "luck_sd": 10 * np.sqrt((x.exp * (1 - x.exp)).sum()) / len(x)}), include_groups=False)
    rel[era] = dict(teams=int(len(tms)), split_half_r=round(r, 3), reliability=round(2 * r / (1 + r), 3), spread_per10=round(float(v.per10.std()), 2), luck_alone_per10=round(float(np.sqrt((v.luck_sd ** 2).mean())), 2))
out["reliability"] = rel
c = L[L.era.isin(["2021-24", "fearless 2025-26"])].groupby(["team", "era"]).agg(n=("res", "size"), won=("won", "sum"), exp=("exp", "sum")).unstack()
c = c[(c[("n", "2021-24")] >= 10) & (c[("n", "fearless 2025-26")] >= 10)]
T = pd.DataFrame({"series_2021_24": c[("n", "2021-24")], "won_2021_24": c[("won", "2021-24")], "expected_2021_24": c[("exp", "2021-24")].round(1),
                  "series_fearless": c[("n", "fearless 2025-26")], "won_fearless": c[("won", "fearless 2025-26")], "expected_fearless": c[("exp", "fearless 2025-26")].round(1)})
T["per10_2021_24"] = (10 * (T.won_2021_24 - T.expected_2021_24) / T.series_2021_24).round(2); T["per10_fearless"] = (10 * (T.won_fearless - T.expected_fearless) / T.series_fearless).round(2)
T["change"] = (T.per10_fearless - T.per10_2021_24).round(2); T = T.sort_values("change"); T.to_csv("fu4_teams_bo5_vs_model.csv")
out["teams"] = T.reset_index().to_dict("records"); out["cross_era_corr"] = round(float(np.corrcoef(T.per10_2021_24, T.per10_fearless)[0, 1]), 3)
# how big a change does luck alone make? simulate every team's results from the model, same series, 2000 times
sims = []
for _ in range(2000):
    w = (rng.random(len(S)) < S.p_model.values).astype(int); Ls = pd.concat([pd.DataFrame({"team": S.a.values, "won": w, "exp": S.p_model.values, "era": S.era.values}),
                                                                        pd.DataFrame({"team": S.b.values, "won": 1 - w, "exp": 1 - S.p_model.values, "era": S.era.values})])
    g = Ls[Ls.team.isin(T.index) & Ls.era.isin(["2021-24", "fearless 2025-26"])].groupby(["team", "era"]).apply(lambda x: 10 * (x.won - x.exp).mean(), include_groups=False).unstack()
    ch = g["fearless 2025-26"] - g["2021-24"]; sims.append((ch.std(), ch.abs().max()))
sims = np.array(sims)
out["luck_check"] = dict(real_change_sd=round(float(T.change.std()), 2), luck_change_sd_median=round(float(np.median(sims[:, 0])), 2), share_of_luck_runs_with_bigger_spread=round(float((sims[:, 0] >= T.change.std()).mean()), 3),
                         real_biggest_change=round(float(T.change.abs().max()), 2), luck_biggest_change_median=round(float(np.median(sims[:, 1])), 2))
json.dump(out, open("fu4_teams.json", "w"), indent=1, default=float)
print(json.dumps({k: out[k] for k in ("reliability", "cross_era_corr", "luck_check")}, indent=1)); print(T.to_string())
