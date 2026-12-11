def state(g, ts):
    fr = g["frames"]; i = min(int(ts // 60000), len(fr) - 1); j = min(i + 1, len(fr) - 1)
    w = 0 if j == i else (ts - fr[i]["ts"]) / max(1, fr[j]["ts"] - fr[i]["ts"]); w = min(max(w, 0), 1)
    gold = [(1 - w) * a + w * b for a, b in zip(fr[i]["gold"], fr[j]["gold"])]; xp = [(1 - w) * a + w * b for a, b in zip(fr[i]["xp"], fr[j]["xp"])]
    s = dict(t=ts / 60000, gd=(sum(gold[:5]) - sum(gold[5:])) / 1000, xpd=(sum(xp[:5]) - sum(xp[5:])) / 1000, kd=0, td=0, inh=0, inh_down=0, drag=0, soul=0, elder=0, baron=0, grubs=0, herald=0, atak=0)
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
        elif e["type"] == "ELITE_MONSTER_KILL" and e.get("killerTeamId") in (100, 200):
            sg = 1 if e["killerTeamId"] == 100 else -1; mt = e.get("monsterType"); st = e.get("monsterSubType", "")
            if mt == "DRAGON" and st == "ELDER_DRAGON":
                if ts - e["timestamp"] < 150000: s["elder"] += sg
            elif mt == "DRAGON": s["drag"] += sg
            elif mt == "BARON_NASHOR":
                if ts - e["timestamp"] < 180000: s["baron"] += sg
            elif mt == "HORDE": s["grubs"] += sg
            elif mt == "RIFTHERALD": s["herald"] += sg
            elif mt == "ATAKHAN": s["atak"] += sg
        elif e["type"] == "DRAGON_SOUL_GIVEN" and e.get("teamId") in (100, 200): s["soul"] += 1 if e["teamId"] == 100 else -1
    return s
FEAT = ["gd", "gd_late", "xpd", "xpd_late", "kd", "td", "inh", "inh_down", "drag", "soul", "elder", "baron", "grubs", "herald", "atak"]
def feats(s):
    s = dict(s); s["gd_late"] = s["gd"] * s["t"] / 30; s["xpd_late"] = s["xpd"] * s["t"] / 30; return [s[k] for k in FEAT]
