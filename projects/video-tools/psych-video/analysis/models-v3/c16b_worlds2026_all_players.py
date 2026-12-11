"""C16b (ay 3 Dec 05:25): rank EVERY player at Worlds 2026 (Play-In + Main Event, 96 players), on Worlds 2026 games only.
Rating = the GOAT model's Skill rating per game (c7: 13 stats, All-Pro-fitted weights, z-scored against the same role
at the same event, opponent-adjusted), averaged over the player's Worlds 2026 games. Because some players had 2-5 games
and others 22, the fair rank shrinks each average toward the event average by how few games it rests on (empirical
Bayes: k = game-to-game variance / player-to-player variance). Lane model (c10) average shown beside it."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
P = pd.read_pickle(base.CACHE + "/c7_rated.pkl"); L = pd.read_pickle(base.CACHE + "/c10_lane_wpa.pkl")[["GameId", "player", "wpa3"]]
W = P[(P.year == 2026) & P.OverviewPage.str.contains("World Championship", na=False)].merge(L, on=["GameId", "player"], how="left")
r = W.groupby("player").agg(team=("Team", lambda s: s.value_counts().index[0]), role=("Role", lambda s: s.value_counts().index[0]), games=("skill", "size"),
                            wins=("win", "sum"), skill_avg=("skill", "mean"), lane_wpa_avg=("wpa3", "mean")).reset_index()
within = W.groupby("player").skill.var().mean()
between = max(r.skill_avg.var() - within * (1 / r.games).mean(), 1e-6)
k = within / between; mu = W.skill.mean()
r["worlds_2026_rating"] = mu + (r.skill_avg - mu) * r.games / (r.games + k)
r["rank"] = r.worlds_2026_rating.rank(ascending=False, method="min").astype(int)
r["rank_raw_avg"] = r.skill_avg.rank(ascending=False, method="min").astype(int)
r["role_rank"] = r.groupby("role").worlds_2026_rating.rank(ascending=False, method="min").astype(int)
r["role_players"] = r.groupby("role").player.transform("size")
r = r.sort_values("rank")[["rank", "player", "team", "role", "role_rank", "role_players", "games", "wins", "worlds_2026_rating", "skill_avg", "rank_raw_avg", "lane_wpa_avg"]].round(2)
r.to_csv("c16b_graph_worlds2026_all_players_ranked.csv", index=False)
print("players", len(r), "shrink k (games)", round(k, 1))
print(r.head(15).to_string()); print(r[r.player.isin(["Faker", "369"])].to_string())
