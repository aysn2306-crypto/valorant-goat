"""C16 (psych draft thread, plan 9 line C6): every player at Worlds 2026 with 8+ games, GOAT Skill rating at Worlds vs
his normal (his 2026 games outside Worlds). Same numbers as PLAN9-DATA.md section 11 (c7 Skill ratings).
rank = by Worlds 2026 Skill (this is the '6th of 60' for Faker); rank_vs_normal = by Worlds minus normal."""
import sys, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2"); import base
P = pd.read_pickle(base.CACHE + "/c7_rated.pkl"); P = P[P.year == 2026]
isw = P.OverviewPage.str.contains("World Championship", na=False)
W, O = P[isw], P[~isw]
r = W.groupby(["player", "Role"]).agg(team=("Team", lambda s: s.value_counts().index[0]), games=("skill", "size"), worlds_2026_skill=("skill", "mean")).reset_index()
r = r[r.games >= 8]
r["normal_skill"] = r.player.map(O.groupby("player").skill.mean())
r["normal_games"] = r.player.map(O.groupby("player").size())
r["vs_normal"] = r.worlds_2026_skill - r.normal_skill
r["rank"] = r.worlds_2026_skill.rank(ascending=False, method="min").astype(int)
r["rank_vs_normal"] = r.vs_normal.rank(ascending=False, method="min").astype("Int64")
r["role_rank"] = r.groupby("Role").worlds_2026_skill.rank(ascending=False, method="min").astype(int)
r = r.rename(columns={"Role": "role"})[["player", "team", "role", "worlds_2026_skill", "normal_skill", "vs_normal", "rank", "rank_vs_normal", "role_rank", "games", "normal_games"]]
r.sort_values("rank").round(2).to_csv("c16_graph_worlds2026_skill_vs_normal.csv", index=False)
print(len(r)); print(r.sort_values("rank").round(2).head(12).to_string()); print(r[r.player.isin(["Faker", "369"])].round(2).to_string())
print("missing normal:", r.normal_skill.isna().sum())
