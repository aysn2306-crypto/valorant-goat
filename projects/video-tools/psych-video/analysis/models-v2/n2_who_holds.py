"""N2 (ay note 18): which players hold up under pressure and which don't, and why. Player-level, not team results.
Measure: lane gold at 15 against the player opposite, minus what the lane model (M5) expected for that pair ('lane
leftover'), plus two later-game measures (share of team deaths, share of team damage), every game 2014-2026 with
Oracle's Elixir data. Pressure levels: normal (regular season), big (playoffs, knockouts, Worlds/MSI), and
season-on-the-line (facing elimination in a knockout).
Tests:
 1. WHO: per player, big minus normal, shrunk (DerSimonian-Laird); split-half reliability for each measure.
 2. WHY, experience: the drop in big games by how many big games the player had played before (0-9, 10-29, 30-59,
    60+), each player against his own normal games that same year.
 3. WHY, expectation: favourite (Elo 60%+) vs underdog players, big vs normal.
 4. WHY, the moment: closing out (team on match point) vs facing elimination vs neither, in knockout series.
 5. WHY, role."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
rng = np.random.default_rng(18)
P = n0.load()
tk = P.drop_duplicates(["GameId", "Team"])[["GameId", "Team", "team_kills"]]
P = P.merge(tk.rename(columns={"Team": "opp_team", "team_kills": "team_deaths"}), on=["GameId", "opp_team"], how="left")
P = P[P.lane_res.notna()].copy()
P["dshare"] = np.where(P.team_deaths > 0, P.deaths / P.team_deaths, np.nan)
P["big"] = (P.playoff | P.intl).astype(int)
P = P.sort_values("t")
# big-game experience before this game (merged names): count of earlier big games
P["prior_big"] = P.groupby("player").big.cumsum() - P.big
out = {}
# ---------- 1. WHO
def who(col, scale, min_big=30):
    d = P[P[col].notna()]
    g = d.groupby(["player", "big"])[col].agg(["mean", "var", "count"]).unstack()
    g = g[(g[("count", 1)] >= min_big) & (g[("count", 0)] >= 60)]
    eff = g[("mean", 1)] - g[("mean", 0)]
    se2 = g[("var", 1)] / g[("count", 1)] + g[("var", 0)] / g[("count", 0)]
    w = 1 / se2; mu = np.sum(w * eff) / w.sum(); Q = np.sum(w * (eff - mu) ** 2)
    tau2 = max(0.0, (Q - (len(eff) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    post = mu + tau2 / (tau2 + se2) * (eff - mu); post_sd = np.sqrt(tau2 * se2 / (tau2 + se2)) if tau2 > 0 else 0 * se2
    # split-half: odd/even games within big and within normal
    d = d.copy(); d["half"] = d.groupby(["player", "big"]).cumcount() % 2
    h = d[d.player.isin(eff.index)].groupby(["player", "half", "big"])[col].mean().unstack()
    h = (h[1] - h[0]).unstack().dropna()
    r = h[0].corr(h[1])
    bs = [h.sample(len(h), replace=True, random_state=int(rng.integers(1e9))).corr().iloc[0, 1] for _ in range(1000)]
    T = pd.DataFrame(dict(big_games=g[("count", 1)], normal_games=g[("count", 0)], raw=eff * scale, raw_ci_lo=(eff - 1.96 * np.sqrt(se2)) * scale,
                          raw_ci_hi=(eff + 1.96 * np.sqrt(se2)) * scale, shrunk=post * scale, shrunk_lo=(post - 1.96 * post_sd) * scale, shrunk_hi=(post + 1.96 * post_sd) * scale))
    summ = dict(players=len(eff), average=round(mu * scale, 2), luck_sd=round(float(np.sqrt(se2.mean())) * scale, 2), observed_sd=round(float(eff.std()) * scale, 2),
                real_sd=round(float(np.sqrt(tau2)) * scale, 2), split_half_r=round(r, 3), split_half_ci=[round(float(x), 3) for x in np.percentile(bs, [2.5, 97.5])],
                players_whose_raw_range_misses_zero=int(((T.raw_ci_lo > 0) | (T.raw_ci_hi < 0)).sum()), expected_by_luck=round(0.05 * len(eff), 1))
    return T, summ
W = {}
for col, scale, lab in (("lane_res", 1, "lane_gold_at15_vs_model"), ("dshare", 100, "share_of_team_deaths_pct"), ("damageshare", 100, "share_of_team_damage_pct")):
    T, s = who(col, scale); W[lab] = T; out[f"who_{lab}"] = s
W["lane_gold_at15_vs_model"].round(1).sort_values("shrunk").to_csv("n2_who_lane.csv")
W["share_of_team_deaths_pct"].round(2).sort_values("shrunk").to_csv("n2_who_deaths.csv")
# ---------- 2. WHY: experience (player vs his own normal games the same year)
own = P[P.big == 0].groupby(["player", "year"]).lane_res.mean().rename("own_normal")
B = P[P.big == 1].join(own, on=["player", "year"]); B = B[B.own_normal.notna()]
B["drop"] = B.lane_res - B.own_normal
B["exp_bin"] = pd.cut(B.prior_big, [-1, 9, 29, 59, 9999], labels=["0-9", "10-29", "30-59", "60+"])
def boot_mean(x):
    x = x.dropna().values; bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(1500)]
    return round(float(x.mean())), [round(float(v)) for v in np.percentile(bs, [2.5, 97.5])], len(x)
exp_rows = []
for b, d in B.groupby("exp_bin", observed=True):
    m, ci, n = boot_mean(d["drop"]); exp_rows.append(dict(big_games_before=str(b), games=n, lane_vs_own_normal=m, ci=ci))
out["why_experience"] = exp_rows
# same thing for deaths share
ownd = P[P.big == 0].groupby(["player", "year"]).dshare.mean().rename("own_d")
Bd = B.join(ownd, on=["player", "year"]); Bd["ddrop"] = 100 * (Bd.dshare - Bd.own_d)
out["why_experience_deaths"] = [dict(big_games_before=str(b), games=len(d), death_share_vs_own_pts=round(float(d.ddrop.mean()), 2),
                                     ci=[round(float(np.percentile([d.ddrop.dropna().sample(frac=1, replace=True, random_state=k).mean() for k in range(400)], q)), 2) for q in (2.5, 97.5)])
                                for b, d in Bd.groupby("exp_bin", observed=True)]
# regression version with the player's normal level and year as controls, cluster by player
B["log_prior_big"] = np.log1p(B.prior_big)
rm = smf.ols("drop ~ log_prior_big", data=B).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(B.player)[0]})
out["why_experience_regression"] = dict(per_doubling_of_big_games=round(float(rm.params["log_prior_big"] * np.log(2)), 1),
                                        ci=[round(float(x * np.log(2)), 1) for x in rm.conf_int().loc["log_prior_big"]], p=round(float(rm.pvalues["log_prior_big"]), 4))
# first ever big series games (first 5 big games) vs the rest
f5 = B.prior_big < 5
out["first_5_big_games"] = dict(first5=boot_mean(B[f5]["drop"]), rest=boot_mean(B[~f5]["drop"]))
# ---------- 3. WHY: expectation (favourite vs underdog)
P["fav"] = np.where(P.exp >= 0.6, "favourite", np.where(P.exp <= 0.4, "underdog", "even"))
P = P.join(own, on=["player", "year"]); P["vs_own"] = P.lane_res - P.own_normal
fav = P[P.big == 1].groupby("fav").vs_own.apply(boot_mean)
out["why_expectation_big_games"] = {k: dict(lane_vs_own_normal=v[0], ci=v[1], games=v[2]) for k, v in fav.items()}
# ---------- 4. WHY: the moment, knockout series only
K = P[(P.big == 1) & (P.need >= 2)].copy()
K["moment"] = np.select([(K.match_point == 1) & (K.facing_elim == 0), (K.facing_elim == 1) & (K.match_point == 0), (K.facing_elim == 1) & (K.match_point == 1)],
                        ["closing out", "facing elimination", "decider (both)"], "neither")
mo = K.groupby("moment").vs_own.apply(boot_mean)
out["why_moment_lane"] = {k: dict(lane_vs_own_normal=v[0], ci=v[1], games=v[2]) for k, v in mo.items()}
# team result in those moments vs the learning null (M2/M3): does closing out cost the team?
S = pd.read_csv("series_games_with_learning_null.csv.gz")
out["learning_null_columns"] = list(S.columns)
# ---------- 5. role
ro = P[P.big == 1].groupby("Role").vs_own.apply(boot_mean)
out["why_role_lane"] = {k: dict(lane_vs_own_normal=v[0], ci=v[1], games=v[2]) for k, v in ro.items()}
sd = P.groupby(["Role", "big"]).vs_own.std().unstack().round(0)
out["why_role_spread_sd_normal_vs_big"] = sd.to_dict("index")
pd.DataFrame(exp_rows).to_csv("n2_why_experience.csv", index=False)
json.dump(out, open("n2_who_holds.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
for k, T in W.items():
    print(k); print(T.round(1).sort_values("shrunk").head(8).to_string()); print(T.round(1).sort_values("shrunk").tail(8).to_string())
