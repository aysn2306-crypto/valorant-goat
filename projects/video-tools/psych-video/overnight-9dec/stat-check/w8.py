import sys; sys.path.insert(0,"/mnt/project-files/psych-video/analysis/audit-9dec"); import a0_load as L
G=L.load_games()
k=[k for k,g in G.items() if g["meta"]["GameId"].endswith("2026 Season World Championship/Main Event_Finals_1_4")][0]
g=G[k]; pl={p["pid"]:p["name"] for p in g["players"]}
print("end_ts",g["end_ts"]/60000, "frames", len(g["frames"]))
for e in g["_E"]:
    if e["timestamp"]>=38*60000 and e["type"] in ("CHAMPION_KILL","BUILDING_KILL","ELITE_MONSTER_KILL"):
        print(round(e["timestamp"]/60000,2), e["type"], pl.get(e.get("killerId"),e.get("killerId")), "->", pl.get(e.get("victimId"),""), e.get("monsterType",""), e.get("monsterSubType",""), e.get("buildingType",""), e.get("towerType",""), e.get("teamId",""))
