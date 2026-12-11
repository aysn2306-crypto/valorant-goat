"""C25b (scores out-of-fold, 5 folds by game): re-run the c18 decider test with the c25 late score (built from NON-decider games only, so test games never make
the score). Does out-scaling the enemy win more in deciders than in other games? Before (2017-23) vs fearless (2025-26)."""
import sys, json, numpy as np, pandas as pd, statsmodels.api as sm, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
P = n0.load(); P = P[(P.year >= 2017) & P.exp.between(0.01, 0.99)].copy()
P["era"] = np.select([P.year >= 2025, P.year <= 2023], ["fearless 2025-26", "before 2017-23"], "2024")
P["decider"] = (P.need >= 2) & (P.n == 2 * P.need - 1)
P["elo"] = np.log(P.exp / (1 - P.exp))
H = P[P.team_gd15.notna()].copy(); T0 = H.drop_duplicates(["GameId", "Team"])
m15 = sm.Logit(T0.win, sm.add_constant(pd.DataFrame({"elo": T0.elo, "gd": T0.team_gd15 / 1000}))).fit(disp=0)
H["res"] = H.win - m15.predict(sm.add_constant(pd.DataFrame({"elo": H.elo, "gd": H.team_gd15 / 1000})))
# out-of-fold: every game's champion scores come from the OTHER 4 folds of non-decider games (no game scores itself)
P["fold"] = pd.util.hash_pandas_object(P.GameId.astype(str), index=False) % 5; H["fold"] = pd.util.hash_pandas_object(H.GameId.astype(str), index=False) % 5
parts = []
for k in range(5):
    nd = H[(~H.decider) & (H.fold != k)]
    S = nd.groupby(["Role", "Champion"]).res.agg(["mean", "size"]).reset_index(); S["score"] = S["mean"] * S["size"] / (S["size"] + 150)
    parts.append(P[P.fold == k].merge(S[["Role", "Champion", "score"]], on=["Role", "Champion"], how="left"))
Q = pd.concat(parts); Q["score"] = Q.score.fillna(0)
T = Q.groupby(["GameId", "Team"]).agg(sc=("score", "mean"), win=("win", "first"), decider=("decider", "first"), era=("era", "first"), need=("need", "first"), elo=("elo", "first")).reset_index()
T = T[T.need >= 2]
T = T.merge(T[["GameId", "Team", "sc"]].rename(columns={"Team": "oT", "sc": "osc"}), on="GameId"); T = T[T.Team != T.oT]
T = T.loc[T.groupby("GameId").sample(1, random_state=4).index]
T["scd"] = (T.sc - T.osc) / (T.sc - T.osc).std(); T["dec"] = T.decider.astype(int)
out = {}
f = 25
for lab, d in (("before 2017-23", T[T.era == "before 2017-23"]), ("fearless 2025-26", T[T.era == "fearless 2025-26"]), ("all eras", T[T.era != "2024"])):
    m = smf.logit("win ~ elo + scd + scd:dec + dec", data=d).fit(disp=0)
    out[lab] = {"games": int(len(d)), "deciders": int(d.dec.sum()),
                "other_games_pts_per_1sd": round(f * m.params.scd, 1), "ci": [round(f * x, 1) for x in m.conf_int().loc["scd"]],
                "deciders_pts_per_1sd": round(f * (m.params.scd + m.params["scd:dec"]), 1),
                "extra_in_deciders_pts": round(f * m.params["scd:dec"], 1), "ci_extra": [round(f * x, 1) for x in m.conf_int().loc["scd:dec"]], "p_extra": round(m.pvalues["scd:dec"], 3)}
for lab, d in (("fearless deciders only", T[(T.era == "fearless 2025-26") & (T.dec == 1)]), ("fearless other games only", T[(T.era == "fearless 2025-26") & (T.dec == 0)])):
    m = smf.logit("win ~ elo + scd", data=d).fit(disp=0)
    out[lab] = {"games": int(len(d)), "pts_per_1sd": round(f * m.params.scd, 1), "ci": [round(f * x, 1) for x in m.conf_int().loc["scd"]]}
json.dump(out, open("c25b_deciders_new_score.json", "w"), indent=1)
print(json.dumps(out, indent=1))
