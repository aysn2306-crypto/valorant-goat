"""C8 (ay 2 Dec 21:30): "Was knight right?" Each of knight's own lines about Chovy, tested with data.
Quotes come from two Totss uploads of knight's streams (burned-in English subs, read frame by frame; Chinese line
under each): refs/knight-teach-chovy/subs-en-zh.txt (KTC, "Knight Goes Live to Teach Chovy...", 18 Nov 2026) and
refs/knight-solo-stream/subs-en-zh.txt (KSS, "Knight First SOLO Stream...", 18 Nov 2026). [n] = seconds.
Ratings: c7_skill_wpa.py (GOAT Skill rating per game; lane win probability added). Table cached by c7."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
P = pd.read_pickle(base.CACHE + "/c7_rated.pkl")
P["cs_share"] = P.CS / P.groupby(["GameId", "Team"]).CS.transform("sum")
P["cspm"] = P.CS / (P.gamelength / 60)
P["grp"] = P.league.fillna("other")
for m in ("cs_share", "kp", "csd15", "gold_share", "dshare", "cspm"):
    g = P.groupby(["Role", "year", "grp"])[m]; P["z_" + m] = (P[m] - g.transform("mean")) / g.transform("std")
CH, KN = "Chovy", "knight (Zhuo Ding)"
FIN = "2026 Season World Championship/Main Event_Finals_1"
out = {}

# K1 KTC [302-305] "His laning is the best in the LCK. The most consistent." LCK mids, 2022-2026 and 2026 alone
def lane_table(sub, min_g):
    t = sub.groupby("player").agg(games=("wpa", "size"), lane_wpa=("wpa", "mean"), xgold=("lane_res", "mean"), xgold_sd=("lane_res", "std"),
                                  lost_lane_1000=("gd15", lambda x: (x <= -1000).mean() * 100), gd15=("gd15", "mean"))
    t = t[t.games >= min_g].sort_values("lane_wpa", ascending=False)
    return t
L = P[(P.Role == "Mid") & (P.league == "LCK") & P.gd15.notna()]
for lab, sub, mg in (("lck_2022_2026", L[L.year >= 2022], 150), ("lck_2026", L[L.year == 2026], 30)):
    t = lane_table(sub, mg); t.round(2).to_csv(f"c8_graph_k1_lck_mid_laning_{lab}.csv")
    out[f"K1_{lab}"] = {"mids": int(len(t)), "chovy_rank_lane_wpa": int(list(t.index).index(CH) + 1) if CH in t.index else None,
                        "chovy_rank_xgold": int(t.xgold.rank(ascending=False)[CH]) if CH in t.index else None,
                        "chovy_rank_least_lanes_lost_1000": int(t.lost_lane_1000.rank()[CH]) if CH in t.index else None,
                        "chovy_rank_lowest_xgold_sd": int(t.xgold_sd.rank()[CH]) if CH in t.index else None,
                        "top5": t.head(5).round(2).reset_index().to_dict("records"),
                        "chovy": t.loc[CH].round(2).to_dict() if CH in t.index else None}

# K2 KTC [4, 72, 275] "He changed way too much" / "his playstyle changed so much": farm share and fight share
st = P[(P.Role == "Mid")].groupby(["player", "year"]).agg(n=("GameId", "size"), cs_share=("z_cs_share", "mean"), kp=("z_kp", "mean"),
                                                        csd15=("z_csd15", "mean"), dshare=("z_dshare", "mean"), raw_cs_share=("cs_share", "mean"),
                                                        raw_kp=("kp", "mean"), raw_cspm=("cspm", "mean")).reset_index()
st = st[st.n >= 30]
prev = st.assign(year=st.year + 1)
ch2 = st.merge(prev, on=["player", "year"], suffixes=("", "_p"))
dims = ["cs_share", "kp", "csd15", "dshare"]
ch2["style_change"] = np.sqrt(sum((ch2[c] - ch2[c + "_p"]) ** 2 for c in dims))
ch2["farm_minus_fight_change"] = (ch2.cs_share - ch2.cs_share_p) - (ch2.kp - ch2.kp_p)
cy = st[st.player == CH].round(3); cy.to_csv("c8_graph_k2_chovy_style_by_year.csv", index=False)
c26 = ch2[(ch2.player == CH) & (ch2.year == 2026)]
out["K2_style_change"] = {"mid_season_pairs": int(len(ch2)),
                          "chovy_2025_to_2026_style_change": round(float(c26.style_change.iloc[0]), 2) if len(c26) else None,
                          "percentile_of_all_mid_changes": round(float((ch2.style_change < c26.style_change.iloc[0]).mean() * 100), 1) if len(c26) else None,
                          "chovy_farm_minus_fight_change": round(float(c26.farm_minus_fight_change.iloc[0]), 2) if len(c26) else None,
                          "percentile_farm_minus_fight": round(float((ch2.farm_minus_fight_change < c26.farm_minus_fight_change.iloc[0]).mean() * 100), 1) if len(c26) else None,
                          "chovy_by_year_z": cy[["year", "n", "cs_share", "kp", "csd15", "dshare", "raw_cs_share", "raw_kp", "raw_cspm"]].to_dict("records"),
                          "chovy_all_changes": ch2[ch2.player == CH][["year", "style_change", "farm_minus_fight_change"]].round(2).to_dict("records")}
# within 2026: regular season vs playoffs/international vs the final
c = P[(P.player == CH) & (P.year == 2026)].copy()
c["stage"] = np.where(c.MatchId == FIN, "final", np.where(c.intl, "worlds_msi_other", np.where(c.playoff, "lck_playoffs", "lck_regular")))
out["K2_chovy_2026_by_stage"] = c.groupby("stage").agg(games=("GameId", "size"), cs_share=("cs_share", "mean"), kp=("kp", "mean"), cspm=("cspm", "mean"),
                                                      csd15=("csd15", "mean"), gd15=("gd15", "mean"), lane_wpa=("wpa", "mean"), skill=("skill", "mean")).round(3).reset_index().to_dict("records")

# K2b "changed" where it counts? Lane vs the lane model (xGold, opponent strength removed) at international events vs
#     at home, 2022-2026, every mid with 15+ international games; Chovy by year; bootstrap over games
rngb = np.random.default_rng(22)
M = P[(P.Role == "Mid") & P.lane_res.notna() & (P.year >= 2022)].copy()
home = M[~M.intl].groupby(["player", "year"]).league.agg(lambda x: x.value_counts().index[0]).rename("home")
M = M.join(home, on=["player", "year"])
gap = M.groupby(["player", "home"]).apply(lambda d: pd.Series({"dom_games": int((~d.intl).sum()), "intl_games": int(d.intl.sum()),
                                                                "xgold_home": d.lane_res[~d.intl].mean(), "xgold_intl": d.lane_res[d.intl].mean()}), include_groups=False)
gap = gap[(gap.intl_games >= 15) & (gap.dom_games >= 50)].copy()
gap["intl_minus_home"] = gap.xgold_intl - gap.xgold_home
gap = gap.sort_values("intl_minus_home"); gap.round(0).to_csv("c8_graph_k2b_mids_lane_abroad_vs_home.csv")
cm = M[M.player == CH]
def boot_gap(d, B=2000):
    a = d.lane_res[d.intl].values; h = d.lane_res[~d.intl].values
    return np.array([rngb.choice(a, len(a)).mean() - rngb.choice(h, len(h)).mean() for _ in range(B)])
bc = boot_gap(cm)
others = gap[(gap.index.get_level_values("home") == "LCK") & (gap.index.get_level_values("player") != CH)]
oth_rows = M[M.player.isin(others.index.get_level_values("player"))]
bo = np.array([np.mean([rngb.choice(g.lane_res[g.intl].values, int(g.intl.sum())).mean() - rngb.choice(g.lane_res[~g.intl].values, int((~g.intl).sum())).mean()
                        for _, g in oth_rows.groupby("player")]) for _ in range(500)])
cy = cm.groupby(["year", "intl"]).agg(games=("lane_res", "size"), xgold=("lane_res", "mean"), lane_wpa=("wpa", "mean")).round(1).reset_index()
cy.to_csv("c8_graph_k2b_chovy_lane_abroad_vs_home_by_year.csv", index=False)
out["K2b_lane_abroad"] = {"mids_15plus_intl_games": int(len(gap)),
                          "chovy_rank_worst_first": int(list(gap.index.get_level_values("player")).index(CH) + 1),
                          "chovy_intl_minus_home": round(float(bc.mean()), 0), "chovy_ci": [round(float(np.percentile(bc, 2.5)), 0), round(float(np.percentile(bc, 97.5)), 0)],
                          "other_lck_mids": list(others.index.get_level_values("player")), "other_lck_mids_avg": round(float(bo.mean()), 0),
                          "chovy_minus_other_lck": round(float(bc.mean() - bo.mean()), 0),
                          "chovy_minus_other_lck_ci": [round(float(np.percentile(bc[:500] - bo, 2.5)), 0), round(float(np.percentile(bc[:500] - bo, 97.5)), 0)],
                          "chovy_by_year": cy.to_dict("records"),
                          "chovy_lck_playoffs_2022_2026_xgold": round(float(cm[(~cm.intl) & cm.playoff].lane_res.mean()), 0),
                          "chovy_lck_regular_2022_2026_xgold": round(float(cm[(~cm.intl) & ~cm.playoff].lane_res.mean()), 0)}

# K3 KTC [11, 76-91] "He doesn't eat waves... Annie no mana at bot... his muscle memory forced him to roam and help"
F = P[P.MatchId == FIN].copy()
fm = F[F.Role == "Mid"].pivot_table(index="n", columns="player", values=["Champion", "CS", "csd15", "gd15", "xpd15", "golddiffat10", "kp", "cs_share", "kills", "deaths", "assists", "win"], aggfunc="first")
rows = []
for n in sorted(F.n.unique()):
    a = F[(F.n == n) & (F.player == CH)].iloc[0]; k = F[(F.n == n) & (F.player == KN)].iloc[0]
    rows.append(dict(game=int(n), chovy_champ=a.Champion, knight_champ=k.Champion, genG_won=int(a.win), cs_diff_at_15=a.csd15,
                     cs_diff_full_game=int(a.CS - k.CS), cs_lost_after_15=int(a.CS - k.CS - a.csd15), gold_diff_at_15=a.gd15, xp_diff_at_15=a.xpd15,
                     chovy_kp=round(a.kp * 100, 1), knight_kp=round(k.kp * 100, 1), chovy_cs_share=round(a.cs_share * 100, 1), knight_cs_share=round(k.cs_share * 100, 1),
                     chovy_kda=f"{int(a.kills)}/{int(a.deaths)}/{int(a.assists)}", knight_kda=f"{int(k.kills)}/{int(k.deaths)}/{int(k.assists)}",
                     minutes=round(a.gamelength / 60, 1)))
K3 = pd.DataFrame(rows); K3.to_csv("c8_graph_k3_final_waves_by_game.csv", index=False)
reg = P[(P.player == CH) & (P.year == 2026) & (P.MatchId != FIN)]
out["K3_final_by_game"] = K3.to_dict("records")
out["K3_chovy_2026_normal"] = {"cs_share": round(float(reg.cs_share.mean() * 100), 1), "kp": round(float(reg.kp.mean() * 100), 1),
                               "cspm": round(float(reg.cspm.mean()), 2), "csd15": round(float(reg.csd15.mean()), 1)}
out["K3_chovy_final"] = {"cs_share": round(float(F[F.player == CH].cs_share.mean() * 100), 1), "kp": round(float(F[F.player == CH].kp.mean() * 100), 1),
                         "cspm": round(float(F[F.player == CH].cspm.mean()), 2), "csd15": round(float(F[F.player == CH].csd15.mean()), 1)}
# how unusual is his final CS share drop among his own 2026 best-of-fives / series
ss = P[(P.player == CH) & (P.year == 2026)].groupby("MatchId").agg(g=("GameId", "size"), cs_share=("cs_share", "mean"), kp=("kp", "mean"))
ss = ss[ss.g >= 2]
out["K3_final_cs_share_rank_lowest_of_2026_series"] = f"{int(ss.cs_share.rank()[FIN])} of {len(ss)}"
out["K3_final_kp_rank_highest_of_2026_series"] = f"{int(ss.kp.rank(ascending=False)[FIN])} of {len(ss)}"

# K4 KTC [104-114] "I feel no pressure at all... I thought Chovy would give me pressure, but he didn't give any"
kn = P[(P.player == KN) & (P.year == 2026)]
h2h = P[(P.player == KN) & (P.opp_player == CH)].copy()
h2h["meeting"] = h2h.OverviewPage
out["K4_knight"] = {"final_lane_wpa_per_game": round(float(kn[kn.MatchId == FIN].wpa.mean()), 2), "knight_2026_normal_lane_wpa": round(float(kn[kn.MatchId != FIN].wpa.mean()), 2),
                    "final_skill": round(float(kn[kn.MatchId == FIN].skill.mean()), 2), "knight_2026_normal_skill": round(float(kn[kn.MatchId != FIN].skill.mean()), 2),
                    "head_to_head_games_with_gold15": int(h2h.gd15.notna().sum())}
hh = h2h.groupby(["year", "meeting"]).agg(games=("GameId", "size"), knight_wins=("win", "sum"), knight_gd15=("gd15", "mean"), knight_lane_wpa=("wpa", "mean")).round(1).reset_index()
hh.to_csv("c8_graph_k4_knight_vs_chovy_head_to_head.csv", index=False)
out["K4_head_to_head"] = hh.to_dict("records")

# K5 KTC [335-363] Cass vs Ori: "the lead isn't that big... Ori only gets pressured a little, not that much like Chovy...
#    it's been a long time since he played Ori"
og = F[(F.player == CH) & (F.Champion == "Orianna")]
if len(og):
    n = int(og.n.iloc[0]); kg = F[(F.n == n) & (F.player == KN)].iloc[0]
    mu = P[(P.Role == "Mid") & (P.Champion == "Cassiopeia") & (P.opp_champ == "Orianna") & (P.year >= 2025) & (P.MatchId != FIN)]
    prior = P[(P.player == CH) & (P.Champion == "Orianna") & (P.t < og.t.iloc[0])].sort_values("t")
    out["K5_ori_game"] = {"game": n, "knight_champ": kg.Champion, "knight_gd15": kg.gd15, "knight_csd15": kg.csd15, "knight_xpd15": kg.xpd15,
                          "cass_vs_ori_2025_26_other_games": int(len(mu)), "their_avg_gd15": round(float(mu.gd15.mean()), 0) if len(mu) else None,
                          "chovy_ori_games_before": int(len(prior)), "chovy_last_ori_before": str(prior.t.iloc[-1].date()) if len(prior) else None,
                          "chovy_ori_games_2026_before": int((prior.year == 2026).sum()), "chovy_ori_games_2025": int((prior.year == 2025).sum()),
                          "chovy_last_ori_event": prior.OverviewPage.iloc[-1] if len(prior) else None,
                          "knight_ori_games_before_2026_final_since_2025": int(len(P[(P.player == KN) & (P.Champion == "Orianna") & (P.year >= 2025) & (P.t < og.t.iloc[0])])),
                          "knight_ori_record_all": P[(P.player == KN) & (P.Champion == "Orianna")].win.agg(["sum", "size"]).astype(int).tolist()}
else:
    out["K5_ori_game"] = "Chovy did not play Orianna in the final (check the champion list)"

# K6 KTC [325-330] "I never lost when I face Chovy at Worlds. I beat him twice a few years back."
S = base.series()
W = h2h[h2h.OverviewPage.str.contains("World Championship", na=False)]
ws = W.groupby(["MatchId", "OverviewPage", "Team", "opp_team"]).agg(t=("t", "min"), games=("GameId", "size"), knight_game_wins=("win", "sum")).reset_index().sort_values("t")
ws["knight_won_series"] = (ws.knight_game_wins > ws.games / 2).astype(int)
ws.drop(columns="t").to_csv("c8_k6_knight_vs_chovy_at_worlds.csv", index=False)
out["K6_worlds_meetings"] = ws.drop(columns="t").to_dict("records")

# K7 KTC [198-216] "During 2024 I picked Vex into Chovy's Corki... I got gapped so hard"
v = P[(P.player == KN) & (P.Champion == "Vex") & (P.opp_champ == "Corki") & (P.opp_player == CH)]
out["K7_vex_into_corki"] = v[["OverviewPage", "n", "win", "gd15", "csd15", "xpd15", "wpa", "kills", "deaths", "assists"]].to_dict("records")

# K8 KSS [278-292] knight on himself: "Viktor, I died 2 times because I played very cringe. TF game I messed up my
#    Zhonya's. Other than that I played normal. Cass game, not much mistake."
ks = P[(P.player == KN) & (P.year == 2026) & P.OverviewPage.str.contains("World Championship", na=False) & P.Champion.isin(["Viktor", "Twisted Fate", "Cassiopeia"])]
out["K8_knight_self"] = ks[["OverviewPage", "opp_team", "n", "Champion", "win", "kills", "deaths", "assists", "skill", "wpa"]].round(2).to_dict("records")

# K9 KSS [451-472] Bin vs Zeus, Mundo vs Aatrox: "Bin had prio that game, just not much prio... just messed up in teamfights"
b = P[(P.player.str.startswith("Bin")) & (P.opp_player == "Zeus") & (P.year == 2026) & P.Champion.isin(["Dr. Mundo", "Aatrox"]) & P.opp_champ.isin(["Dr. Mundo", "Aatrox"])]
out["K9_bin_vs_zeus"] = b[["OverviewPage", "n", "Champion", "opp_champ", "win", "golddiffat10", "gd15", "csd15", "xpd15", "kills", "deaths", "assists", "dshare"]].round(3).to_dict("records")

json.dump(out, open("c8_was_knight_right.json", "w"), indent=1, default=str)
print(json.dumps(out["K2b_lane_abroad"], indent=1, default=str))
