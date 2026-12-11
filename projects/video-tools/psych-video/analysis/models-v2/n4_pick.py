"""N4 (ay note 34): late in the draft, is it better to pick comfort, or a better or higher-spread champion with fewer
games on it? 'Important' = every playoff, knockout and final game (game 1s, 2s and 3s too, not only 4s and 5s), every
Worlds/MSI game, and any game where a loss ends the season. Late = the second pick phase (picks 7-10).
Every pick 2017-2026 (Leaguepedia pick order, merged player names), one row per player per game:
  experience = his earlier pro games on that champion (0 = first time, 1-4 = still new, 5-9, 10+ = comfort)
  matchup edge = how that champion did into the champion opposite in all OTHER pro games (shrunk to 50%)
  spread = how much the champion's matchups swing (MachineLoLing's 'blindable vs high-spread')
  meta form = the champion's results above Elo in that role over +-30 days (this game left out)
Models: logistic regression of the game result on the Elo chance + side + experience + matchup edge + spread + meta
form, with experience and matchup edge allowed to matter differently in important games (standard errors clustered
by game). Same with lane gold at 15 vs the lane model. Then the decision: how good does a new pick's matchup have to
be to match a comfort pick? And MachineLoLing's idea tested: are high-spread champions better picked late than early?"""
import sys, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
rng = np.random.default_rng(34)
P = n0.load()
P = P[(P.year >= 2017) & P.slot.notna() & P.matchup_edge.notna() & P.spread.notna() & P.champ_form.notna()].copy()
P["xp"] = pd.cut(P.prior_champ, [-1, 0, 4, 9, 9999], labels=["first", "new1_4", "x5_9", "comfort10"]).astype(str)
P["late"] = (P.slot >= 7).astype(int)
P["edge10"] = P.matchup_edge * 10          # per 10 win-rate points of matchup edge
P["spread_z"] = (P.spread - P.spread.mean()) / P.spread.std()
P["form10"] = P.champ_form * 10
L = P[P.late == 1].copy()
out = dict(picks_all=len(P), late_picks=len(L), late_important=int(L.important.sum()),
           share_late_first_time=round(100 * (L.xp == "first").mean(), 1), share_late_new1_4=round(100 * (L.xp == "new1_4").mean(), 1),
           share_late_comfort10=round(100 * (L.xp == "comfort10").mean(), 1))
f = "win ~ elo_logit + blue + C(xp, Treatment('comfort10')) * important + edge10 * important + spread_z + form10"
m = smf.logit(f, data=L).fit(disp=0, cov_type="cluster", cov_kwds={"groups": pd.factorize(L.GameId)[0]})
out["logit_late"] = {k: dict(b=round(v, 4), lo=round(m.conf_int().loc[k, 0], 4), hi=round(m.conf_int().loc[k, 1], 4), p=round(m.pvalues[k], 4)) for k, v in m.params.items()}
# predicted win chance in scenarios, at an even game (Elo 50%), side averaged, average spread and form
def pred(mod, xp, imp, edge):
    d = pd.DataFrame(dict(elo_logit=[0.0, 0.0], blue=[0, 1], xp=[xp, xp], important=[imp, imp], edge10=[edge, edge], spread_z=[0.0, 0.0], form10=[0.0, 0.0]))
    return float(mod.predict(d).mean())
# bootstrap by game
games = L.GameId.unique(); gi = {g: i for i, g in enumerate(games)}
L["gidx"] = L.GameId.map(gi); idx_by_game = L.groupby("gidx").indices
SC = [("comfort10", 0.0), ("first", 0.0), ("new1_4", 0.0), ("first", 0.5), ("new1_4", 0.5), ("first", 1.0), ("new1_4", 1.0)]
base_pred = {imp: {f"{x}_edge{int(e*10)}": pred(m, x, imp, e) for x, e in SC} for imp in (0, 1)}
boots = {imp: {k: [] for k in base_pred[imp]} for imp in (0, 1)}; be = {0: [], 1: []}
for b in range(150):
    pick = rng.integers(0, len(games), len(games))
    rows = np.concatenate([idx_by_game[i] for i in pick])
    d = L.iloc[rows]
    try:
        mb = smf.logit(f, data=d).fit(disp=0)
    except Exception:
        continue
    for imp in (0, 1):
        for x, e in SC:
            boots[imp][f"{x}_edge{int(e*10)}"].append(pred(mb, x, imp, e))
        # break-even edge for a first-time pick to match comfort (in win-rate points of matchup edge)
        bx = mb.params.get("C(xp, Treatment('comfort10'))[T.first]", 0) + imp * mb.params.get("C(xp, Treatment('comfort10'))[T.first]:important", 0)
        bedge = mb.params["edge10"] + imp * mb.params["edge10:important"]
        be[imp].append(-bx / bedge * 10 if bedge > 0 else np.nan)
out["scenarios_even_game_win_pct"] = {("important" if imp else "normal"): {k: dict(win=round(100 * v, 1), ci=[round(100 * float(np.percentile(boots[imp][k], 2.5)), 1), round(100 * float(np.percentile(boots[imp][k], 97.5)), 1)])
                                                                         for k, v in base_pred[imp].items()} for imp in (0, 1)}
for imp in (0, 1):
    bx = m.params["C(xp, Treatment('comfort10'))[T.first]"] + imp * m.params["C(xp, Treatment('comfort10'))[T.first]:important"]
    bedge = m.params["edge10"] + imp * m.params["edge10:important"]
    arr = np.array(be[imp]); arr = arr[np.isfinite(arr)]
    out[f"break_even_matchup_edge_first_time_{'important' if imp else 'normal'}"] = dict(points=round(-bx / bedge * 10, 1), ci=[round(float(np.percentile(arr, 2.5)), 1), round(float(np.percentile(arr, 97.5)), 1)])
# raw tables (no model): late picks, important vs normal, by experience: win rate, Elo expected, wins above expected
L["wae"] = L.win - L.exp
tab = L.groupby(["important", "xp"]).agg(picks=("win", "size"), won=("win", "mean"), elo_expected=("exp", "mean"), above=("wae", "mean"), lane=("lane_res", "mean")).reset_index()
tab[["won", "elo_expected", "above"]] *= 100
out["raw_late_by_experience"] = tab.round(1).to_dict("records")
tab.round(1).to_csv("n4_graph_late_picks_by_experience.csv", index=False)
# do players pick better matchups when they go new late? (is the 'new' pick usually a counter?)
out["late_matchup_edge_by_experience_pts"] = (L.groupby("xp").matchup_edge.mean() * 100).round(2).to_dict()
# lane version
fl = "lane_res ~ C(xp, Treatment('comfort10')) * important + edge10 * important + spread_z + form10 + blue"
ml = smf.ols(fl, data=L[L.lane_res.notna()]).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(L[L.lane_res.notna()].GameId)[0]})
out["lane_late"] = {k: dict(b=round(v, 1), lo=round(ml.conf_int().loc[k, 0], 1), hi=round(ml.conf_int().loc[k, 1], 1)) for k, v in ml.params.items()}
# ---- MachineLoLing's idea: high-spread champions are better late (you can counter) than early (blind)
P["early"] = (P.slot <= 3).astype(int)
P["phase"] = np.where(P.slot <= 3, "early", np.where(P.slot >= 7, "late", "middle"))
P["sp_t"] = pd.qcut(P.spread, 3, labels=["low spread (blindable)", "mid", "high spread"]).astype(str)
ph = P[P.phase != "middle"].groupby(["sp_t", "phase"]).agg(picks=("win", "size"), above=("wae", "mean"), edge=("matchup_edge", "mean"), lane=("lane_res", "mean")).reset_index()
ph[["above", "edge"]] *= 100
out["machinelol_spread_by_phase"] = ph.round(2).to_dict("records")
mm = smf.logit("win ~ elo_logit + blue + spread_z * late", data=P[P.phase != "middle"]).fit(disp=0, cov_type="cluster", cov_kwds={"groups": pd.factorize(P[P.phase != "middle"].GameId)[0]})
out["machinelol_interaction_spread_x_late"] = dict(b=round(mm.params["spread_z:late"], 4), ci=[round(x, 4) for x in mm.conf_int().loc["spread_z:late"]], p=round(mm.pvalues["spread_z:late"], 4))
me = smf.ols("matchup_edge ~ spread_z * late", data=P[P.phase != "middle"]).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(P[P.phase != "middle"].GameId)[0]})
out["machinelol_edge_spread_x_late_pts"] = dict(b=round(100 * me.params["spread_z:late"], 2), ci=[round(100 * x, 2) for x in me.conf_int().loc["spread_z:late"]])
ph.round(2).to_csv("n4_graph_spread_early_vs_late.csv", index=False)
json.dump(out, open("n4_pick.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
# lane version of MachineLoLing's idea (controls for side, since early picks are mostly red)
Q = P[(P.phase != "middle") & P.lane_res.notna()]
ml2 = smf.ols("lane_res ~ blue + spread_z * late", data=Q).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(Q.GameId)[0]})
out["machinelol_lane_spread_x_late_gold_per_sd"] = dict(b=round(ml2.params["spread_z:late"], 1), ci=[round(x, 1) for x in ml2.conf_int().loc["spread_z:late"]], p=round(ml2.pvalues["spread_z:late"], 5))
# side-balanced view: the same table with the win result adjusted for side by the model
Q2 = P[P.phase != "middle"].copy()
mb2 = smf.logit("win ~ elo_logit + blue", data=Q2).fit(disp=0); Q2["wae_side"] = Q2.win - mb2.predict(Q2)
ph2 = Q2.groupby(["sp_t", "phase"]).agg(picks=("win", "size"), above_side_adj=("wae_side", "mean"), lane=("lane_res", "mean")).reset_index()
ph2["above_side_adj"] *= 100
out["machinelol_spread_by_phase_side_adjusted"] = ph2.round(2).to_dict("records")
ph2.round(2).to_csv("n4_graph_spread_early_vs_late.csv", index=False)
json.dump(out, open("n4_pick.json", "w"), indent=1, default=str)
print(out["machinelol_lane_spread_x_late_gold_per_sd"]); print(ph2.round(2).to_string())
# ======== WITHIN-PLAYER CHECK (added after the first run): the comfort gap above compares DIFFERENT players. Players
# who first-time a lot are, on average, weaker than their team's Elo says. So: the same models with each player's own
# average taken out (player-and-month fixed effects: his form that month is held fixed), linear probability, results
# in win-chance points; clustered by game.
Wd = P.copy()
mb3 = smf.logit("win ~ elo_logit + blue", data=Wd).fit(disp=0); Wd["wae"] = 100 * (Wd.win - mb3.predict(Wd))
for c in ("first", "new1_4", "x5_9"): Wd[c] = (Wd.xp == c).astype(float)
for c in ("first", "new1_4", "x5_9", "edge10"): Wd[c + "_imp"] = Wd[c] * Wd.important
Wd["pm"] = Wd.player + "|" + Wd.t.dt.strftime("%Y-%m")
def fe(d, y, cols):
    X = d[cols + [y]].copy(); X = X - X.groupby(d.pm).transform("mean")
    r = smf.ols(f"{y} ~ " + "+".join(cols) + " - 1", data=X).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(d.GameId)[0]})
    return {k: dict(b=round(r.params[k], 2), ci=[round(x, 2) for x in r.conf_int().loc[k]]) for k in cols}
cols = ["first", "new1_4", "x5_9", "first_imp", "new1_4_imp", "x5_9_imp", "edge10", "edge10_imp", "form10", "spread_z", "important"]
out["within_player_late_wins_pts"] = fe(Wd[Wd.late == 1], "wae", cols)
out["within_player_all_wins_pts"] = fe(Wd, "wae", cols)
Lw = Wd[Wd.lane_res.notna()]
out["within_player_late_lane_gold"] = fe(Lw[Lw.late == 1], "lane_res", cols)
out["between_players_late_wins_pts_no_fe"] = {k: round(v, 2) for k, v in smf.ols("wae ~ " + "+".join(cols), data=Wd[Wd.late == 1]).fit().params.items() if k in cols}
json.dump(out, open("n4_pick.json", "w"), indent=1, default=str)
for k in ("within_player_late_wins_pts", "within_player_all_wins_pts", "within_player_late_lane_gold", "between_players_late_wins_pts_no_fe"):
    print(k, json.dumps(out[k]))
# direct estimates per game type (no interaction terms): first-time / 1-4 / 5-9 vs the same player's comfort picks
for c in ("first", "new1_4", "x5_9"):
    Wd[c + "_N"] = Wd[c] * (1 - Wd.important); Wd[c + "_I"] = Wd[c] * Wd.important
cols2 = ["first_N", "first_I", "new1_4_N", "new1_4_I", "x5_9_N", "x5_9_I", "edge10", "form10", "spread_z", "important"]
out["within_player_late_wins_pts_by_type"] = fe(Wd[Wd.late == 1], "wae", cols2)
out["within_player_all_wins_pts_by_type"] = fe(Wd, "wae", cols2)
out["within_player_late_lane_by_type"] = fe(Lw.assign(**{c: Wd.loc[Lw.index, c] for c in cols2[:6]})[Lw.late == 1], "lane_res", cols2)
# the same rows without fixed effects, for the 'looks like' version
out["between_players_late_wins_pts_by_type"] = {k: dict(b=round(v, 2), ci=[round(x, 2) for x in ci]) for k, v, ci in
    (lambda r: [(k, r.params[k], r.conf_int().loc[k]) for k in cols2[:6]])(smf.ols("wae ~ " + "+".join(cols2), data=Wd[Wd.late == 1]).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(Wd[Wd.late == 1].GameId)[0]}))}
rows = []
for k in cols2[:6]:
    rows.append(dict(pick=k.split("_")[0] if not k.startswith("new") else "new1_4", game=("important" if k.endswith("_I") else "normal"),
                     looks_like_pts=out["between_players_late_wins_pts_by_type"][k]["b"], looks_like_ci=out["between_players_late_wins_pts_by_type"][k]["ci"],
                     same_player_pts=out["within_player_late_wins_pts_by_type"][k]["b"], same_player_ci=out["within_player_late_wins_pts_by_type"][k]["ci"]))
pd.DataFrame(rows).to_csv("n4_graph_comfort_vs_new_looks_vs_fair.csv", index=False)
json.dump(out, open("n4_pick.json", "w"), indent=1, default=str)
print(pd.DataFrame(rows).to_string()); print(json.dumps(out["within_player_late_lane_by_type"])); print(json.dumps(out["within_player_all_wins_pts_by_type"]))
