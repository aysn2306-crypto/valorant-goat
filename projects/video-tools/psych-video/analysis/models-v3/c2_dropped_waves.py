"""C2 (ay note 6): was Chovy actually punished for dropping waves? Script lines [8] and [41c] say Gen.G were stomping
Worlds 2026 so nobody punished his lost farm, and BLG finally did.
Data: Oracle's Elixir (CS, gold, XP vs the opposite mid at 10 and 15 min), Leaguepedia (whole-game CS, game length),
the shared Elo (K 28). No per-minute data in the cloud (the LoL Esports live feed is blocked), so 'dropped waves' is
measured as CS behind the opposite mid, at 15 and over the whole game.
A. Chovy at Worlds 2026, every game: CS/gold/XP vs the opposite mid, whole-game CS per minute for both, result.
B. Chovy 2024-2026: games he was behind in lane at 15 (CS 7+ down, one wave, or gold 300+ down). Gen.G's wins vs Elo,
   split by opponent strength (Gen.G's pre-game chance 70%+ = weak opponent, under 70% = strong).
C. Every mid laner 2014-2026: what being a wave (7 CS) down at 15 costs in win chance, with team strength held fixed,
   against weaker, even and stronger opponents (logistic regression with an interaction). If strong teams punish lost
   farm more, the cost is bigger against them."""
import sys, glob, json, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base, n0_playergames as n0
out = {}
P = n0.load(); G = base.games()
# whole-game CS per minute from Leaguepedia for every mid, with the opposite mid's
L = pd.concat([pd.read_csv(f, dtype=str, usecols=["GameId", "Link", "Role", "Team", "CS"]) for f in glob.glob(base.R + "/players_*.csv")]).drop_duplicates(["GameId", "Link"])
L["CS"] = pd.to_numeric(L.CS, errors="coerce"); L = L[L.Role == "Mid"].merge(G[["GameId", "len"]], on="GameId")
L["cspm"] = L.CS / L.len
opp = L[["GameId", "Team", "cspm"]].rename(columns={"Team": "oteam", "cspm": "opp_cspm"})
L = L.merge(opp, on="GameId"); L = L[L.Team != L.oteam][["GameId", "Team", "cspm", "opp_cspm"]]
M = P[P.Role == "Mid"].merge(L, on=["GameId", "Team"], how="left")
M["csgap_pm"] = M.cspm - M.opp_cspm
O = base.oe(); O["key"] = O.playername.str.lower()
for c in ("csdiffat10", "xpdiffat15", "golddiffat10"): O[c] = pd.to_numeric(O[c], errors="coerce")
# A. Chovy at Worlds 2026
A = M[(M.player == "Chovy") & (M.year == 2026) & M.intl & M.OverviewPage.str.contains("World")].sort_values("t")
ox = O[(O.key == "chovy") & (O.year == 2026) & (O.league == "WLDs")][["gameid", "csdiffat10", "xpdiffat15"]]
A = A.merge(ox, on="gameid", how="left")
A["stage"] = np.where(A.final, "final", "before the final")
colsA = ["t", "OverviewPage", "opp_team", "n", "Champion", "opp_player", "exp", "csdiffat10", "csdiffat15", "golddiffat15", "xpdiffat15", "team_gd15", "cspm", "opp_cspm", "csgap_pm", "win"]
A[colsA].assign(t=A.t.astype(str)).round(2).to_csv("c2_chovy_worlds2026_by_game.csv", index=False)
out["A_worlds_2026"] = A.groupby("stage").agg(games=("win", "size"), won=("win", "sum"), gold15=("golddiffat15", "mean"), cs15=("csdiffat15", "mean"),
                                               behind_gold15=("golddiffat15", lambda x: int((x < 0).sum())), cspm=("cspm", "mean"), opp_cspm=("opp_cspm", "mean"),
                                               team_gd15=("team_gd15", "mean"), gen_g_chance=("exp", "mean")).round(2).to_dict("index")
# behind at 15 before the final: how often Gen.G still won
bf = A[(A.stage == "before the final") & (A.golddiffat15 < 0)]
out["A_behind_before_final"] = dict(games=len(bf), gen_g_won=int(bf.win.sum()))
# B. Chovy 2024-2026, behind in lane at 15, by opponent strength
CH = M[(M.player == "Chovy") & (M.year >= 2024) & M.golddiffat15.notna()].copy()
CH["behind"] = (CH.csdiffat15 <= -7) | (CH.golddiffat15 <= -300)
CH["opp"] = np.where(CH.exp >= 0.7, "weak opponent", "strong opponent")
CH["wae"] = CH.win - CH.exp
B = CH.groupby(["opp", "behind"]).agg(games=("win", "size"), won=("win", "mean"), expected=("exp", "mean"), wins_above_elo=("wae", "mean"), cs15=("csdiffat15", "mean"), gold15=("golddiffat15", "mean")).round(3)
B["ci"] = CH.groupby(["opp", "behind"]).wae.agg(lambda x: round(1.96 * x.std() / np.sqrt(len(x)), 3))
B.reset_index().to_csv("c2_chovy_behind_by_opponent.csv", index=False)
out["B_chovy_2024_2026"] = B.reset_index().to_dict("records")
# C. all mids: cost of a wave down at 15 by opponent strength
D = M[M.csdiffat15.notna() & M.exp.notna() & (M.year >= 2015)].drop_duplicates(["GameId", "Team"]).copy()
D["waves"] = D.csdiffat15 / 7
D["opp"] = pd.cut(D.exp, [0, 0.4, 0.6, 1], labels=["stronger", "even", "weaker"]).astype(str)
D["lexp"] = np.log(D.exp / (1 - D.exp))
m = smf.logit("win ~ lexp + C(opp) + waves:C(opp)", data=D).fit(disp=0)
res = {}
for b in ("weaker", "even", "stronger"):
    k = f"waves:C(opp)[{b}]"; bb = m.params[k]; se = m.bse[k]
    base_p = D[D.opp == b].win.mean()
    lo = 1 / (1 + np.exp(-(np.log(base_p / (1 - base_p)) - bb)))
    res[b] = dict(games=int((D.opp == b).sum()), logit_per_wave=round(bb, 3), ci=[round(bb - 1.96 * se, 3), round(bb + 1.96 * se, 3)],
                  win_rate=round(100 * base_p, 1), win_rate_one_wave_down=round(100 * lo, 1), points_lost_per_wave=round(100 * (base_p - lo), 1))
# test: is the slope different between weaker and stronger opponents?
w = m.params["waves:C(opp)[weaker]"] - m.params["waves:C(opp)[stronger]"]
cov = m.cov_params(); sw = np.sqrt(cov.loc["waves:C(opp)[weaker]", "waves:C(opp)[weaker]"] + cov.loc["waves:C(opp)[stronger]", "waves:C(opp)[stronger]"] - 2 * cov.loc["waves:C(opp)[weaker]", "waves:C(opp)[stronger]"])
res["slope_weaker_minus_stronger"] = [round(w, 3), round(1.96 * sw, 3)]
out["C_all_mids_cost_of_a_wave"] = res
# same with gold at 15 instead of CS (per 500 gold)
D["g500"] = D.golddiffat15 / 500
m2 = smf.logit("win ~ lexp + C(opp) + g500:C(opp)", data=D).fit(disp=0)
out["C_all_mids_logit_per_500_gold"] = {b: [round(m2.params[f"g500:C(opp)[{b}]"], 3), round(1.96 * m2.bse[f"g500:C(opp)[{b}]"], 3)] for b in ("weaker", "even", "stronger")}
pd.DataFrame([dict(opponent=k, **{kk: vv for kk, vv in v.items() if kk != "ci"}, lo=v["ci"][0], hi=v["ci"][1]) for k, v in res.items() if k in ("weaker", "even", "stronger")]).to_csv("c2_graph_cost_of_a_wave_by_opponent.csv", index=False)
# Chovy whole-game farm vs the opposite mid by year
Y = M[M.player == "Chovy"].groupby("year").agg(games=("win", "size"), cspm=("cspm", "mean"), opp_cspm=("opp_cspm", "mean"), csgap_pm=("csgap_pm", "mean"), cs15=("csdiffat15", "mean"), gold15=("golddiffat15", "mean")).round(2)
Y.to_csv("c2_chovy_farm_by_year.csv"); out["chovy_by_year"] = Y.reset_index().to_dict("records")
json.dump(out, open("c2_dropped_waves.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items()}, indent=1, default=str))
print(A[colsA].round(2).to_string())
