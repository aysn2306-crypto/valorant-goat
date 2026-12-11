"""C25 (5 Dec): what each team had on the board before and after the two flip-panel fights (C2o Galio, C3n Bin), for the
broadcast-style before/after panel (ay's T1-vs-BLG panel idea, refs video-research/win-chance-panel-refs/).
Counts from Riot timelines (Leaguepedia V5 data): kills, towers destroyed, dragons, barons, team gold. Win chances are
c21b's (c21b_play_details.json), not refitted here."""
import json
TL = "../timelines/"
G = {x["GameId"]: x["RiotPlatformGameId"] for x in json.load(open(TL + "game_list.json"))}
def load(gm): return json.load(open(TL + "compact/" + G[gm] + ".json"))
# Side: participants 1-5 are blue (100), 6-10 red (200). The team of interest is found from the fight itself (checked
# against PLAN9-DATA 16: T1 won the 28:51 fight 5-for-2; BLG won the 27:43 fight 3-0 and took Baron at 28:17).
def board(g, ms):
    out = {100: dict(kills=0, towers=0, dragons=0, barons=0, gold=0), 200: dict(kills=0, towers=0, dragons=0, barons=0, gold=0)}
    pt = {i + 1: (100 if i < 5 else 200) for i in range(10)}
    for e in g["events"]:
        if e["timestamp"] > ms: break
        t = e["type"]
        if t == "CHAMPION_KILL" and e.get("killerId") in pt: out[pt[e["killerId"]]]["kills"] += 1
        elif t == "BUILDING_KILL" and e.get("buildingType") == "TOWER_BUILDING": out[300 - e["teamId"]]["towers"] += 1
        elif t == "ELITE_MONSTER_KILL" and e.get("monsterType") == "DRAGON": out[e["killerTeamId"]]["dragons"] += 1
        elif t == "ELITE_MONSTER_KILL" and e.get("monsterType") == "BARON_NASHOR": out[e["killerTeamId"]]["barons"] += 1
    a = [x for x in g["frames"] if x["ts"] <= ms][-1]; b = ([x for x in g["frames"] if x["ts"] > ms] or [a])[0]
    w = 0 if b is a else (ms - a["ts"]) / (b["ts"] - a["ts"])  # frames are a minute apart: interpolate to the moment
    for side, sl in ((100, slice(0, 5)), (200, slice(5, 10))):
        out[side]["gold"] = round(sum(a["gold"][sl]) * (1 - w) + sum(b["gold"][sl]) * w)
    return out
res = {}
for key, gm, tag, t0, t1 in [("C2o", "2024 Season World Championship/Main Event_Finals_1_5", "T1", 28.84, 30.1),
                              ("C3n", "2026 Season World Championship/Main Event_Semifinals_2_3", "BLG", 26.79, 28.35)]:
    g = load(gm)
    bar = [e for e in g["events"] if e["type"] == "ELITE_MONSTER_KILL" and e.get("monsterType") == "BARON_NASHOR" and t0 * 60000 < e["timestamp"] <= t1 * 60000]
    s = bar[0]["killerTeamId"]; o = 300 - s  # the team of interest took the Baron after its fight in both cases
    b0, b1 = board(g, t0 * 60000), board(g, t1 * 60000)
    res[key] = dict(game=gm, team=tag, team_side=s, before_min=t0, after_min=t1,
                    team_before=b0[s], opp_before=b0[o], team_after=b1[s], opp_after=b1[o])
json.dump(res, open("c25_flip_panel_states.json", "w"), indent=1); print(json.dumps(res, indent=1))
