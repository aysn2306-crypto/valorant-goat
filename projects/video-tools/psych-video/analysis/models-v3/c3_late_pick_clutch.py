"""C3 (ay note 19, asked in draft 6 n33/n34 and again 2 Dec): late in the draft in clutch games, is a comfort pick
better than a high-spread first-time pick?
Late = picks 7-10 (second pick phase). Clutch = important games (playoffs, knockouts, finals, Worlds/MSI, any game a
loss ends the season); a stricter 'decider' set = important games where either team is one loss from going out of the series.
Groups: comfort (10+ earlier pro games on the champion), first time high-spread (0 earlier games, champion spread
above average: only good in the right matchup, MachineLoLing's idea), first time blind-safe (spread below average).
Two comparisons, as N4:
  'what it looks like': win rate above Elo, different players mixed together
  'fair': linear model with player-and-month fixed effects (each pro compared with himself that month), Elo + side held.
Outcomes: win (points of win chance) and lane gold at 15 vs the lane model. Clustered by game.
Examples: one comfort late pick and one first-time high-spread late pick, both in a decider, both won."""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
P = n0.load(); P = P[(P.year >= 2017) & P.slot.notna() & P.spread.notna()].copy()
P["spread_z"] = (P.spread - P.spread.mean()) / P.spread.std()
P["grp"] = np.select([P.prior_champ >= 10, (P.prior_champ == 0) & (P.spread_z > 0), (P.prior_champ == 0) & (P.spread_z <= 0)],
                     ["comfort", "first_high_spread", "first_blind_safe"], "other")
P["late"] = P.slot >= 7
P["decider"] = ((P.facing_elim == 1) | (P.match_point == 1)).astype(int)
P["pm"] = P.player + "_" + P.t.dt.strftime("%Y-%m")
P["wae"] = P.win - P.exp
out = {}
def fit(d, y, label):
    d = d[d.grp != "other"].dropna(subset=[y, "elo_logit"])
    d = d[d.groupby("pm").grp.transform("nunique") > 1]          # player-months with more than one kind of pick
    m = smf.ols(f"{y} ~ C(grp, Treatment('comfort')) + elo_logit + C(side) + C(pm)", data=d).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.GameId)[0]})
    r = {}
    for g in ("first_high_spread", "first_blind_safe"):
        k = f"C(grp, Treatment('comfort'))[T.{g}]"; s = 100 if y == "win" else 1
        r[g] = dict(effect=round(s * m.params[k], 1), lo=round(s * m.conf_int().loc[k, 0], 1), hi=round(s * m.conf_int().loc[k, 1], 1), p=round(m.pvalues[k], 3))
    r["picks"] = d.grp.value_counts().to_dict(); return r
for lab, d in (("late_important", P[P.late & (P.important == 1)]), ("late_decider", P[P.late & (P.decider == 1) & (P.important == 1)]), ("late_normal", P[P.late & (P.important == 0)])):
    looks = d[d.grp != "other"].groupby("grp").agg(picks=("win", "size"), win_rate=("win", "mean"), elo_expected=("exp", "mean"), above_elo=("wae", "mean"), lane15=("lane_res", "mean")).round(3)
    out[lab] = dict(looks_like=looks.reset_index().to_dict("records"), fair_win=fit(d, "win", lab), fair_lane=fit(d.assign(lane=d.lane_res), "lane", lab))
# graph csv: late picks in important games, three groups, looks-like vs fair (points vs comfort)
rows = []
for lab in ("late_important", "late_decider"):
    lk = {r["grp"]: r for r in out[lab]["looks_like"]}
    for g in ("first_high_spread", "first_blind_safe"):
        rows.append(dict(games=lab, pick=g, looks_like_pts_vs_comfort=round(100 * (lk[g]["above_elo"] - lk["comfort"]["above_elo"]), 1),
                         fair_pts_vs_comfort=out[lab]["fair_win"][g]["effect"], fair_lo=out[lab]["fair_win"][g]["lo"], fair_hi=out[lab]["fair_win"][g]["hi"],
                         lane_gold_vs_comfort=out[lab]["fair_lane"][g]["effect"], picks=lk[g]["picks"], comfort_picks=lk["comfort"]["picks"]))
pd.DataFrame(rows).to_csv("c3_graph_late_clutch_comfort_vs_first_time.csv", index=False)
# examples: deciders, late pick, won, big names first
cols = ["t", "OverviewPage", "MatchId", "n", "player", "Team", "opp_team", "Champion", "opp_champ", "prior_champ", "slot", "spread_z", "golddiffat15", "exp", "win"]
E = P[P.late & (P.decider == 1) & (P.important == 1) & (P.win == 1)].assign(t=lambda d: d.t.astype(str))
E[E.grp == "comfort"].sort_values("t", ascending=False)[cols].round(2).to_csv("c3_examples_comfort_late_decider_won.csv", index=False)
E[E.grp == "first_high_spread"].sort_values("t", ascending=False)[cols].round(2).to_csv("c3_examples_first_time_high_spread_late_decider_won.csv", index=False)
json.dump(out, open("c3_late_pick_clutch.json", "w"), indent=1, default=str)
for lab in out: print(lab, json.dumps(out[lab]["looks_like"]), "\n fair win", out[lab]["fair_win"], "\n fair lane", out[lab]["fair_lane"])
print(pd.read_csv("c3_graph_late_clutch_comfort_vs_first_time.csv").to_string())
