"""Shared loader for the 9 Dec model audit. Same games, winners and minute features as c21_clutch_plays.py (copied, not
changed), so every number lines up with the script's win-chance model. Needs the models-v2 caches (base.games(),
n0_playergames.load()); rebuild them with python3 -I models-v2/m5_lane.py then models-v2/n0_playergames.py."""
import json, glob, sys, numpy as np, pandas as pd
sys.path.insert(0, "/mnt/project-files/psych-video/analysis/models-v2")
import base
C = "/mnt/project-files/psych-video/analysis/timelines/compact"
ROLE_ORDER = {"Top": 0, "Jungle": 1, "Mid": 2, "Bot": 3, "Support": 4}
FEAT = ["gd", "gd_late", "xpd", "xpd_late", "kd", "td", "inh", "inh_down", "drag", "soul", "elder", "baron", "grubs", "herald", "atak"]

def load_games(folder=C):
    GS = pd.read_pickle(base.CACHE + "/games.pkl").set_index("GameId")
    PG = pd.read_pickle(base.CACHE + "/playergames.pkl")[["GameId", "player", "Team", "Role", "blue", "Champion", "win"]]
    PG = PG[PG.GameId.str.startswith("2021")]
    games = {}
    for f in glob.glob(folder + "/*.json"):
        g = json.load(open(f))
        if not g["frames"]: continue
        end = [e for e in g["events"] if e["type"] == "GAME_END"]
        if end:
            g["winner"] = end[0].get("winningTeam"); g["end_ts"] = end[0]["timestamp"]
        else:
            gm = g["meta"]["GameId"]
            if gm not in GS.index: continue
            r = GS.loc[gm]; g["winner"] = 100 if int(r["y1"]) == 1 else 200
            g["end_ts"] = max(float(r["Gamelength Number"]) * 60000, max(e["timestamp"] for e in g["events"]) + 1000)
            pr = PG[PG.GameId == gm]
            if len(pr) == 10:
                pl = []
                for side, blue in ((100, 1), (200, 0)):
                    t = pr[pr.blue == blue].assign(o=lambda d: d.Role.map(ROLE_ORDER)).sort_values("o")
                    for i, x in enumerate(t.itertuples()):
                        pl.append(dict(pid=(0 if side == 100 else 5) + i + 1, team=side, name=x.Team.replace(" ", "") + " " + x.player,
                                       champ=x.Champion.replace(" ", "").replace("'", ""), win=bool(x.win)))
                g["players"] = pl
        if g["winner"] not in (100, 200): continue
        g["_E"] = sorted(g["events"], key=lambda e: e["timestamp"])
        games[g["meta"]["RiotPlatformGameId"]] = g
    return games

def state(g, ts):
    """blue-minus-red state at time ts (ms), exactly as c21"""
    fr = g["frames"]; i = min(int(ts // 60000), len(fr) - 1); j = min(i + 1, len(fr) - 1)
    w = 0 if j == i else (ts - fr[i]["ts"]) / max(1, fr[j]["ts"] - fr[i]["ts"]); w = min(max(w, 0), 1)
    gold = [(1 - w) * a + w * b for a, b in zip(fr[i]["gold"], fr[j]["gold"])]; xp = [(1 - w) * a + w * b for a, b in zip(fr[i]["xp"], fr[j]["xp"])]
    s = dict(t=ts / 60000, gd=(sum(gold[:5]) - sum(gold[5:])) / 1000, xpd=(sum(xp[:5]) - sum(xp[5:])) / 1000, kd=0, td=0, inh=0, inh_down=0, drag=0,
             soul=0, elder=0, baron=0, grubs=0, herald=0, atak=0)
    for e in g["_E"]:
        if e["timestamp"] > ts: break
        if e["type"] == "CHAMPION_KILL":
            v = e.get("victimId", 0); s["kd"] += 1 if v > 5 else -1 if v >= 1 else 0
        elif e["type"] == "BUILDING_KILL":
            sg = 1 if e.get("teamId") == 200 else -1
            if e.get("buildingType") == "TOWER_BUILDING": s["td"] += sg
            elif e.get("buildingType") == "INHIBITOR_BUILDING":
                s["inh"] += sg
                if ts - e["timestamp"] < 300000: s["inh_down"] += sg
        elif e["type"] == "ELITE_MONSTER_KILL":
            sg = 1 if e.get("killerTeamId") == 100 else -1; mt = e.get("monsterType"); st = e.get("monsterSubType", "")
            if mt == "DRAGON" and st == "ELDER_DRAGON":
                if ts - e["timestamp"] < 150000: s["elder"] += sg
            elif mt == "DRAGON": s["drag"] += sg
            elif mt == "BARON_NASHOR":
                if ts - e["timestamp"] < 180000: s["baron"] += sg
            elif mt == "HORDE": s["grubs"] += sg
            elif mt == "RIFTHERALD": s["herald"] += sg
            elif mt == "ATAKHAN": s["atak"] += sg
        elif e["type"] == "DRAGON_SOUL_GIVEN" and e.get("teamId") in (100, 200):
            s["soul"] += 1 if e.get("teamId") == 100 else -1
    return s

def feats(s):
    s = dict(s); s["gd_late"] = s["gd"] * s["t"] / 30; s["xpd_late"] = s["xpd"] * s["t"] / 30; return [s[k] for k in FEAT]

def frame_table(games):
    rows = []
    for gid, g in games.items():
        for fr in g["frames"][1:]:
            if fr["ts"] >= g["end_ts"]: break
            s = state(g, fr["ts"])
            rows.append([gid, g["meta"]["OverviewPage"], fr["ts"] / 60000] + feats(s) + [int(g["winner"] == 100)])
    return pd.DataFrame(rows, columns=["gid", "event", "t"] + FEAT + ["blue_win"])
