"""N6 helper tables for the edit (2 Dec): (a) comeback rate for the key mids at two thresholds (behind by any amount at
15, and behind by 1,000+), with the model's expectation; (b) CANDIDATE examples for ay's note 33 (first-time late picks
in important games that won, and comfort late picks into a worse matchup that won), famous players, 2022-2026.
Candidates only: every one must be checked on the VOD before the script states anything about it (ay 2 Dec 02:21)."""
import sys, numpy as np, pandas as pd, statsmodels.formula.api as smf
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import n0_playergames as n0
P = n0.load()
T = P[P.team_gd15.notna()].copy(); T["gd"] = T.team_gd15 / 1000
T["era"] = pd.cut(T.year, [2013, 2017, 2021, 2026], labels=["a", "b", "c"]).astype(str)
fit = T.drop_duplicates("GameId"); m = smf.logit("win ~ gd:C(era) + C(era) + elo_logit", data=fit).fit(disp=0); T["p15"] = m.predict(T)
key = pd.read_csv("n1_comebacks_mids.csv", index_col=0).index
rows = []
for p in key:
    d = T[(T.player == p) & (T.Role == "Mid")]
    for lab, dd in (("behind_any", d[d.team_gd15 < 0]), ("behind_1000", d[d.team_gd15 <= -1000])):
        rows.append(dict(player=p, threshold=lab, games=len(dd), won=int(dd.win.sum()), win_rate=round(dd.win.mean(), 3), model_expected=round(dd.p15.mean(), 3),
                         above_per10=round(10 * (dd.win - dd.p15).mean(), 2)))
R = pd.DataFrame(rows); R.to_csv("n6_graph_comeback_rate_key_mids.csv", index=False)
print(R[R.threshold == "behind_any"].sort_values("win_rate").to_string())
FAMOUS = ["Chovy", "Faker", "knight (Zhuo Ding)", "ShowMaker", "Caps", "Ruler", "Bin (Chen Ze-Bin)", "Zeus", "Keria", "Canyon", "Peyz", "Viper (Park Do-hyeon)", "Gumayusi", "Kiin",
          "Oner", "Doran (Choi Hyeon-jun)", "Xun", "ON", "Elk", "Tian", "369", "Kanavi", "Zeka (Kim Geon-woo)", "BrokenBlade", "Hans Sama", "Upset", "Jojopyun", "Humanoid", "Baus"]
L = P[(P.year >= 2022) & (P.slot >= 7) & (P.important == 1) & P.player.isin(FAMOUS)]
c1 = L[(L.prior_champ == 0) & (L.win == 1)][["t", "OverviewPage", "GameId", "player", "Team", "opp_team", "Champion", "opp_champ", "slot", "spread", "matchup_edge", "golddiffat15", "exp"]]
c2 = L[(L.prior_champ >= 20) & (L.matchup_edge <= -0.04) & (L.win == 1)][["t", "OverviewPage", "GameId", "player", "Team", "opp_team", "Champion", "opp_champ", "prior_champ", "slot", "matchup_edge", "golddiffat15", "exp"]]
c1.round(3).sort_values("t").to_csv("n6_candidates_first_time_late_pick_won.csv", index=False)
c2.round(3).sort_values("t").to_csv("n6_candidates_comfort_into_worse_matchup_won.csv", index=False)
print(len(c1), len(c2)); print(c1.tail(15).to_string()); print(c2.tail(10).to_string())
