"""Pull every game 4 and game 5 of a best-of-five at Worlds, MSI and the major league playoffs (2014-2026) with
picks in order, roles, players and result. Writes data/draft/late_games.csv."""
import csv, sys
sys.path.insert(0, "/mnt/project-files/psych-video/tools")
from lp_cargo import qall
W = ("PB.N_GameInMatch >= 4 AND (PB.OverviewPage LIKE '%World Championship%' OR PB.OverviewPage LIKE '%Mid-Season Invitational%'"
     " OR PB.OverviewPage LIKE 'LCK/%Playoffs%' OR PB.OverviewPage LIKE 'LPL/%Playoffs%' OR PB.OverviewPage LIKE 'LEC/%Playoffs%'"
     " OR PB.OverviewPage LIKE 'LCS/%Playoffs%' OR PB.OverviewPage LIKE 'Champions/%Playoffs%' OR PB.OverviewPage LIKE 'EU LCS/%Playoffs%' OR PB.OverviewPage LIKE 'NA LCS/%Playoffs%')")
F = ",".join(["PB.OverviewPage=Page", "PB.N_GameInMatch=GameN", "PB.Team1=T1", "PB.Team2=T2", "PB.Winner=Win", "SG.DateTime_UTC=Date",
              "SG.Team1Players=T1Players", "SG.Team2Players=T2Players", "SG.Team1Picks=T1PicksRole", "SG.Team2Picks=T2PicksRole", "PB.GameId=GameId"]
             + [f"PB.Team{t}Pick{i}=T{t}P{i}" for t in (1, 2) for i in range(1, 6)] + [f"PB.Team{t}Role{i}=T{t}R{i}" for t in (1, 2) for i in range(1, 6)])
rows = qall("PicksAndBansS7=PB,ScoreboardGames=SG", F, W, "PB.GameId=SG.GameId", "SG.DateTime_UTC")
keys = list(rows[0].keys()) if rows else []
with open("/mnt/project-files/psych-video/data/draft/late_games.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
print(len(rows))
