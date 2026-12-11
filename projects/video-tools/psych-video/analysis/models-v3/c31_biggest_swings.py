"""C31 (ay 6 Dec 13:28): the most clutch play ever in a big game = the biggest rise in one team's win chance inside a
1-2 minute window, across every Worlds + MSI + First Stand knockout game with a Riot timeline (Worlds 2014-26, MSI 2015-26
minus 2024, First Stand 2025-26). Same win-chance features as c21/c24, refit on every game we have with a known winner
(2014-26), cross-fitted: each tournament's games are scored by a model that never saw that tournament.
SWING = max over start times t of P(t+d) - P(t), d <= 120 s (also 60 s), on a 5 s grid plus every event, for each team.
Game-ending window excluded (nexus fight): states stop 1 s before the game ends."""
import json, glob, os, re, sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
T = "/mnt/project-files/psych-video/analysis/timelines"
CH = {int(k): v for k, v in json.load(open("/mnt/project-files/psych-video/analysis/models-v3/c31_data/champs.json")).items()}
SB = {r["GameId"]: r for r in json.load(open("/mnt/project-files/psych-video/analysis/models-v3/c31_data/scoreboard.json"))}
KO = re.compile(r"Playoff|Knockout|Bracket|Quarter|Semi|Final", re.I)
games = {}
for f in glob.glob(T + "/compact/*.json") + glob.glob(T + "/compact-2014-20/*.json"):
    g = json.load(open(f)); gid = g["meta"]["RiotPlatformGameId"]
    if not g["frames"]: continue
    end = [e for e in g["events"] if e["type"] == "GAME_END"]
    sf = f"{T}/compact-2021-summary/{gid}.json"
    if os.path.exists(sf):
        s = json.load(open(sf)); g["players"] = g.get("players") or s["players"]; g["winner"] = s["winner"]; g["duration"] = s["duration"]
    if end:
        g["winner"] = end[0].get("winningTeam"); g["end_ts"] = end[0]["timestamp"]
    elif g.get("winner") in (100, 200):
        g["end_ts"] = max((g.get("duration") or 0) * 1000 if (g.get("duration") or 0) < 10000 else g["duration"], max(e["timestamp"] for e in g["events"]) + 1000)
    if g.get("winner") not in (100, 200): continue
    for e in g["events"]:
        if e["type"] == "ELITE_MONSTER_KILL" and "killerTeamId" not in e:
            k = e.get("killerId", 0); e["killerTeamId"] = 100 if 1 <= k <= 5 else 200 if 6 <= k <= 10 else 0
    g["_E"] = sorted(g["events"], key=lambda e: e["timestamp"])
    for p in g.get("players", []):
        if isinstance(p["champ"], int): p["champ"] = CH.get(p["champ"], str(p["champ"]))
    games[gid] = g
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
rows = []
for gid, g in games.items():
    for fr in g["frames"][1:]:
        if fr["ts"] >= g["end_ts"]: break
        rows.append([gid, g["meta"]["OverviewPage"]] + feats(state(g, fr["ts"])) + [int(g["winner"] == 100)])
D = pd.DataFrame(rows, columns=["gid", "event"] + FEAT + ["blue_win"])
models = {ev: LogisticRegression(C=1.0, max_iter=5000).fit(D[D.event != ev][FEAT], D[D.event != ev].blue_win) for ev in D.event.unique()}
D["p"] = np.nan
for ev, m in models.items():
    k = D.event == ev; D.loc[k, "p"] = m.predict_proba(D.loc[k, FEAT])[:, 1]
D["era"] = D.event.str[:4].astype(int).map(lambda y: "2014-16" if y <= 2016 else "2017-20" if y <= 2020 else "2021-26")
acc = {e: round(100 * float(((d.p > .5) == d.blue_win).mean()), 1) for e, d in D.groupby("era")}
cal = D.assign(b=(D.p * 10).astype(int).clip(0, 9)).groupby("b").agg(said=("p", "mean"), won=("blue_win", "mean"), n=("p", "size")).round(3)
print("games", len(games), "frames", len(D), "held-out accuracy by era", acc); print(cal)
OBJ = {"BARON_NASHOR": "Baron", "DRAGON": "dragon", "RIFTHERALD": "herald", "HORDE": "grubs", "ATAKHAN": "Atakhan"}
out = []
for gid, g in games.items():
    gm = g["meta"]["GameId"]
    if not KO.search(gm): continue
    m = models[g["meta"]["OverviewPage"]]
    tss = sorted(set(list(range(60000, int(g["end_ts"]) - 1000, 5000)) + [e["timestamp"] + 1 for e in g["_E"] if 60000 < e["timestamp"] < g["end_ts"] - 1000]))
    pb = m.predict_proba(pd.DataFrame([feats(state(g, t)) for t in tss], columns=FEAT))[:, 1]
    names = {p["pid"]: f'{p["name"]} ({p["champ"]})' for p in g.get("players", [])}
    sb = SB.get(gm, {})
    for side in (100, 200):
        p = pb if side == 100 else 1 - pb; t = np.array(tss)
        for win_s in (120, 60):
            best = (-1, 0, 0)
            for i in range(len(t)):
                j = np.searchsorted(t, t[i] + win_s * 1000, side="right")
                k = i + int(np.argmax(p[i:j])); d = p[k] - p[i]
                if d > best[0]: best = (d, i, k)
            d, i, k = best
            if win_s == 120: b120 = (d, i, k)
            else: d60 = d
        d, i, k = b120; t0, t1 = t[i], t[k]
        ev = [e for e in g["_E"] if t0 - 1 <= e["timestamp"] <= t1]
        kills = [e for e in ev if e["type"] == "CHAMPION_KILL"]
        mine = lambda pid: (1 <= pid <= 5) == (side == 100)
        part = {}
        for e in kills:
            if mine(e.get("killerId", 0)):
                for pid in [e.get("killerId")] + e.get("assistingParticipantIds", []):
                    part.setdefault(pid, [0, 0]); part[pid][0 if pid == e.get("killerId") else 1] += 1
        objs = [f'{OBJ.get(e["monsterType"], e["monsterType"]) if e.get("monsterSubType") != "ELDER_DRAGON" else "Elder"} {int(e["timestamp"]//60000)}:{int(e["timestamp"]%60000//1000):02d}' for e in ev if e["type"] == "ELITE_MONSTER_KILL" and e.get("killerTeamId") == side]
        objs += [f'{e.get("buildingType","").replace("_BUILDING","").lower()} {int(e["timestamp"]//60000)}:{int(e["timestamp"]%60000//1000):02d}' for e in ev if e["type"] == "BUILDING_KILL" and e.get("teamId") != side]
        lost = [f'{OBJ.get(e["monsterType"], e["monsterType"])}' for e in ev if e["type"] == "ELITE_MONSTER_KILL" and e.get("killerTeamId") not in (side, 0)]
        s0, s1 = state(g, t0), state(g, t1); sg = 1 if side == 100 else -1
        winname = sb.get("WinTeam", ""); t1n, t2n = sb.get("Team1", ""), sb.get("Team2", "")
        team = winname if side == g["winner"] else (t2n if winname == t1n else t1n)
        opp = t2n if team == t1n else t1n
        fmt = lambda x: f"{int(x//60000)}:{int(x%60000//1000):02d}"
        out.append(dict(game=gm, team=team, opponent=opp, won_game=side == g["winner"], start=fmt(t0), end=fmt(t1), p_before=round(100 * p[i], 1), p_after=round(100 * p[k], 1),
                        swing120=round(100 * d, 1), swing60=round(100 * d60, 1), lowest_in_game=round(100 * p.min(), 1),
                        gold_before=round(sg * 1000 * s0["gd"]), gold_after=round(sg * 1000 * s1["gd"]),
                        kills_for=sum(1 for e in kills if mine(e.get("killerId", 0))), kills_against=sum(1 for e in kills if not mine(e.get("killerId", 0))),
                        objectives=", ".join(objs), objectives_lost=", ".join(lost),
                        credit="; ".join(f'{names.get(pid, pid)} {v[0]}k {v[1]}a' for pid, v in sorted(part.items(), key=lambda kv: -sum(kv[1]))),
                        first_kill=(names.get(kills[0].get("killerId"), "?") + " kills " + names.get(kills[0].get("victimId"), "?")) if kills else "",
                        game_length=fmt(g["end_ts"]), gid=gid))
R = pd.DataFrame(out).sort_values("swing120", ascending=False)
R.to_csv(sys.argv[1], index=False)
json.dump(dict(games_scored=len(games), ko_games=len(R) // 2, accuracy_by_era=acc, calibration=cal.reset_index().to_dict("records")), open(sys.argv[2], "w"), indent=1)
print(R.head(40).to_string())
