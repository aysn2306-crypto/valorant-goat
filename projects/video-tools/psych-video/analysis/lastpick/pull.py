"""Bulk pull from Leaguepedia cargo for the last-pick study: games, picks and player rows,
major leagues (LCK, LPL, LEC/EU LCS, LCS/NA LCS) + Worlds + MSI, 2014-2026. Writes raw/*.csv."""
import csv, sys, os
sys.path.insert(0, "/mnt/project-files/psych-video/tools")
from lp_cargo import qall
OUT = "/mnt/project-files/psych-video/analysis/lastpick/raw"
LIKE = ["LCK/%", "LPL/%", "LEC/%", "EU LCS/%", "LCS/%", "NA LCS/%", "%Season World Championship%", "%Mid-Season Invitational%", "Champions/%", "OGN%"]
def where(alias, y):
    pages = " OR ".join(f'{alias}.OverviewPage LIKE "{p}"' for p in LIKE)
    return f'{alias}.DateTime_UTC >= "{y}-01-01" AND {alias}.DateTime_UTC < "{y+1}-01-01" AND ({pages})'
def dump(name, rows):
    if not rows: return
    keys = sorted({k for r in rows for k in r})
    with open(f"{OUT}/{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
for y in range(2014, 2027):
    if os.path.exists(f"{OUT}/players_{y}.csv"): continue
    g = qall("ScoreboardGames=SG", "SG.GameId,SG.MatchId,SG.DateTime_UTC,SG.Team1,SG.Team2,SG.WinTeam,SG.OverviewPage,SG.N_GameInMatch,SG.Gamelength_Number", where("SG", y))
    dump(f"games_{y}", g)
    pb_where = where("SG", y).replace("SG.", "SG.")
    pb = qall("PicksAndBansS7=PB,ScoreboardGames=SG", "PB.GameId,PB.Team1,PB.Team2,PB.Team1PicksByRoleOrder,PB.Team2PicksByRoleOrder,PB.Team1Pick1,PB.Team1Pick2,PB.Team1Pick3,PB.Team1Pick4,PB.Team1Pick5,PB.Team2Pick1,PB.Team2Pick2,PB.Team2Pick3,PB.Team2Pick4,PB.Team2Pick5,PB.Team1Role5,PB.Team2Role5",
              where("SG", y), join_on="PB.GameId=SG.GameId")
    dump(f"picks_{y}", pb)
    p = qall("ScoreboardPlayers=SP", "SP.GameId,SP.Link,SP.Team,SP.Champion,SP.Role,SP.PlayerWin,SP.DateTime_UTC,SP.CS,SP.Gold,SP.Kills,SP.Deaths,SP.Assists,SP.OverviewPage", where("SP", y))
    dump(f"players_{y}", p)
    print(y, len(g), len(pb), len(p), flush=True)
