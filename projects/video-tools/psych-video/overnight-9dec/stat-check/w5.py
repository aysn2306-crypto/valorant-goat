import sys,json; sys.path.insert(0,"/mnt/project-files/psych-video/analysis/models-v2"); import base, pandas as pd
G=base.games()
off=json.load(open("/mnt/project-files/psych-video/analysis/audit-9dec/a4_regions_oos.json"))["offsets_elo_points_learned_before_each_event"]
print({k:v for k,v in off.items() if k>="2022"})
# region of team: league of most domestic games
dom=G[~G.intl]
lg=dom.OverviewPage.str.extract(r"^(LCK|LPL|LEC|LCS|EU LCS|NA LCS|LoL EMEA)")[0]
d=pd.concat([pd.DataFrame({"tm":dom.Team1,"lg":lg}),pd.DataFrame({"tm":dom.Team2,"lg":lg})]).dropna()
d.lg=d.lg.replace({"EU LCS":"LEC","NA LCS":"LCS","LoL EMEA":"LEC"})
reg=d.groupby("tm").lg.agg(lambda x:x.value_counts().index[0]).to_dict()
for y in range(2022,2027):
    W=G[G.OverviewPage.str.startswith(f"{y} Season World Championship")]
    first={}
    for r in W.sort_values("t").itertuples():
        for tm,e in ((r.Team1,r.elo1),(r.Team2,r.elo2)):
            first.setdefault(tm,e)
    o=off.get(f"{y} Worlds",{})
    rows=[(tm,e,e+o.get(reg.get(tm,"Other"),o.get("Other",0)),reg.get(tm,"Other")) for tm,e in first.items()]
    D=pd.DataFrame(rows,columns=["tm","elo","adj","reg"])
    D["r_plain"]=D.elo.rank(ascending=False).astype(int); D["r_adj"]=D.adj.rank(ascending=False).astype(int)
    print(y, D[D.tm.isin(["T1","Gen.G"])][["tm","r_plain","r_adj"]].values.tolist(), "of",len(D))
