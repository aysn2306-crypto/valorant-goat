import sys; sys.path.insert(0,"/mnt/project-files/psych-video/analysis/models-v2"); import base, pandas as pd
G=base.games()
W=G[G.OverviewPage.str.contains("2026 Season World Championship",na=False)]
print(W.OverviewPage.unique())
cols=["t","OverviewPage","MatchId","Team1","Team2","WinTeam","elo1","elo2","e1","n","need"]
for tm in ["Bilibili Gaming","Gen.G"]:
    w=W[(W.Team1==tm)|(W.Team2==tm)]
    print(tm); print(w[cols].to_string())
