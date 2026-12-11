"""C31c: for the shortlisted plays, the kill-by-kill story inside the window and a win-chance curve every 5 s (for a graph)."""
import pandas as pd, numpy as np, json, sys
exec(open("/mnt/project-files/psych-video/analysis/models-v3/c31_biggest_swings.py").read().split("OBJ = {")[0])
R = pd.read_csv("c31_swings_final.csv")
SHORT = [int(x) for x in sys.argv[1].split(",")]
curves = []; txt = []
fmt = lambda x: f"{int(x//60000)}:{int(x%60000//1000):02d}"
for i in SHORT:
    r = R.loc[i]; g = games[r.gid]; m = models[g["meta"]["OverviewPage"]]; side = 100 if (r.won_game == (g["winner"] == 100)) else 200
    names = {p["pid"]: f'{p["name"]} ({p["champ"]})' for p in g.get("players", [])}
    a, b = [int(x.split(":")[0]) * 60000 + int(x.split(":")[1]) * 1000 for x in (r.start, r.end)]
    tss = list(range(max(60000, a - 120000), int(min(g["end_ts"] - 1000, b + 120000)), 5000))
    p = m.predict_proba(pd.DataFrame([feats(state(g, t)) for t in tss], columns=FEAT))[:, 1]; p = p if side == 100 else 1 - p
    for t, v in zip(tss, p): curves.append(dict(play=i, game=r.game, team=r.team, clock=fmt(t), win_chance=round(100 * v, 1)))
    txt.append(f"\n## #{i} {r.team} vs {r.opponent}: {r.game}")
    for e in g["_E"]:
        if a - 30000 <= e["timestamp"] <= b + 5000:
            pt = 100 * (lambda q: q if side == 100 else 1 - q)(m.predict_proba(pd.DataFrame([feats(state(g, e["timestamp"] + 1))], columns=FEAT))[0, 1])
            if e["type"] == "CHAMPION_KILL":
                d = f'{names.get(e.get("killerId"), e.get("killerId"))} kills {names.get(e.get("victimId"))}' + (f' (assists: {", ".join(names.get(x, str(x)).split(" (")[0] for x in e.get("assistingParticipantIds", []))})' if e.get("assistingParticipantIds") else "")
            elif e["type"] == "ELITE_MONSTER_KILL": d = f'{"US" if e.get("killerTeamId") == side else "THEM"} take {e.get("monsterSubType") or e["monsterType"]} ({names.get(e.get("killerId"), "")})'
            elif e["type"] == "BUILDING_KILL": d = f'{"US" if e.get("teamId") != side else "THEM"} destroy {e.get("buildingType")} {e.get("laneType","")} {e.get("towerType","")}'
            else: d = e["type"]
            txt.append(f"- {fmt(e['timestamp'])}  {d}  -> {r.team} {pt:.1f}%")
pd.DataFrame(curves).to_csv("c31c_graph_curves.csv", index=False); open("c31c_play_details.md", "w").write("\n".join(txt)); print("\n".join(txt))
