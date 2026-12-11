"""C2b (graphics-thread check, 2 Dec 09:50): the games at Worlds 2026 where Chovy was behind his opposite mid at 15.
Per stage: games, Gen.G won, Chovy's gold at 15, the other four's (team minus Chovy), the whole team's, Gen.G's Elo chance.
Also rebuilds c6a_graph_debut_lane.csv with the survivorship-free numbers (every debutant vs every later event)."""
import json, numpy as np, pandas as pd
A = pd.read_csv("c2_chovy_worlds2026_by_game.csv")
A["stage"] = np.where(A.opp_team == "Bilibili Gaming", "final", "before the final")
A["other_four"] = A.team_gd15 - A.golddiffat15
B = A[A.golddiffat15 < 0]
out = {}
for lab, d in (("all games", A), ("games Chovy was behind at 15", B)):
    out[lab] = d.groupby("stage").agg(games=("win", "size"), gen_g_won=("win", "sum"), chovy_gd15=("golddiffat15", "mean"), other_four_gd15=("other_four", "mean"),
                                      team_gd15=("team_gd15", "mean"), gen_g_elo_chance=("exp", "mean")).round(2).reset_index().to_dict("records")
pd.DataFrame([dict(set=k, **r) for k, v in out.items() for r in v]).to_csv("c2b_graph_behind_games_by_stage.csv", index=False)
r = json.load(open("c6b_robust.json"))
pd.DataFrame([dict(event="first Worlds/MSI (every debutant)", lane_gold_vs_own_pre_event_form=r["a_all_debutants_vs_pre_event_form"]["lift"],
                   lo=r["a_all_debutants_vs_pre_event_form"]["ci"][0], hi=r["a_all_debutants_vs_pre_event_form"]["ci"][1], n=r["a_all_debutants_vs_pre_event_form"]["players"], unit="players"),
              dict(event="later Worlds/MSI", lane_gold_vs_own_pre_event_form=r["a_all_later_events_vs_pre_event_form"]["lift"],
                   lo=r["a_all_later_events_vs_pre_event_form"]["ci"][0], hi=r["a_all_later_events_vs_pre_event_form"]["ci"][1], n=r["a_all_later_events_vs_pre_event_form"]["player_events"], unit="player-events")]).to_csv("c6a_graph_debut_lane.csv", index=False)
k = r["k_kpm_within_team_year"]; base_ = k["regular"]
out["kpm_pct"] = dict(regular=base_, playoffs=k["playoffs"], pct=round(100 * k["diff"] / base_, 1), pct_ci=[round(100 * x / base_, 1) for x in k["ci"]])
json.dump(out, open("c2b_behind_games.json", "w"), indent=1); print(json.dumps(out, indent=1)); print(open("c6a_graph_debut_lane.csv").read())
