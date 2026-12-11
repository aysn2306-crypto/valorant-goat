import sys; sys.path.insert(0,"/mnt/project-files/psych-video/analysis/models-v2"); import base
G=base.games(); f=G[G.MatchId.str.contains("2026 Season World Championship/Main Event_Finals",na=False)]
print(f[["n","Team1","Team2","WinTeam","len","Gamelength"]].to_string() if "Gamelength" in f else f[["n","Team1","Team2","WinTeam","len"]].to_string())
