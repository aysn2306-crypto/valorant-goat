"""C36 (ay 9 Dec AA6/AA7): lane pressure from Riot V5 timelines (Leaguepedia API), Worlds + MSI main events 2022-26.
Per player per game: plates taken by 14:00, kills/deaths/solo kills before 14:00, kill participation (to 14 and whole game),
CS at 14 and CS a minute after 15, deaths after 15, game length. Participant order 1-5/6-10 = top, jungle, mid, bot, support."""
import json, sys, time, subprocess, urllib.parse, os
G = json.load(open("/mnt/project-files/psych-video/analysis/timelines/game_list.json"))
rows = [r for r in G if r["TimelinePage"].startswith("V5") and any(k in r["OverviewPage"] for k in ("World Championship/Main Event", "Mid-Season Invitational"))]
OUT = "c36_raw.json"; res = json.load(open(OUT)) if os.path.exists(OUT) else {}
def page(title):
    for a in range(4):
        u = "https://lol.fandom.com/api.php?" + urllib.parse.urlencode(dict(action="query", prop="revisions", rvprop="content", rvslots="main", format="json", titles=title))
        r = subprocess.run(["curl", "-s", "-m", "120", u], capture_output=True, text=True).stdout
        try:
            pg = list(json.loads(r)["query"]["pages"].values())[0]; return json.loads(pg["revisions"][0]["slots"]["main"]["*"])
        except Exception: time.sleep(3 * (a + 1))
print("games", len(rows), "have", len(res), flush=True)
for n, r in enumerate(rows):
    gid = r["RiotPlatformGameId"]
    if gid in res: continue
    t = page(r["TimelinePage"])
    if not t: print("FAIL", gid, flush=True); continue
    P = {i: dict(plates14=0, k14=0, d14=0, a14=0, solo14=0, k=0, d=0, a=0, d_after15=0, cs14=None, cs15=None, csend=None) for i in range(1, 11)}
    tk = {100: [0, 0], 200: [0, 0]}  # team kills to 14, whole
    end = 0
    for fr in t["frames"]:
        mi = round(fr["timestamp"] / 60000); end = fr["timestamp"]
        for i, pf in fr["participantFrames"].items():
            cs = pf["minionsKilled"] + pf["jungleMinionsKilled"]; i = int(i)
            if mi == 14: P[i]["cs14"] = cs
            if mi == 15: P[i]["cs15"] = cs
            P[i]["csend"] = cs
        for e in fr.get("events", []):
            ts = e["timestamp"]; early = ts < 14 * 60000
            if e["type"] == "TURRET_PLATE_DESTROYED" and early and 1 <= e.get("killerId", 0) <= 10: P[e["killerId"]]["plates14"] += 1
            if e["type"] == "CHAMPION_KILL":
                kid, vid, ast = e.get("killerId", 0), e.get("victimId", 0), e.get("assistingParticipantIds", [])
                team = 100 if 6 <= vid <= 10 else 200
                tk[team][1] += 1; tk[team][0] += early
                if 1 <= kid <= 10:
                    P[kid]["k"] += 1; P[kid]["k14"] += early
                    if early and not ast: P[kid]["solo14"] += 1
                for a in ast: P[a]["a"] += 1; P[a]["a14"] += early
                if 1 <= vid <= 10:
                    P[vid]["d"] += 1; P[vid]["d14"] += early; P[vid]["d_after15"] += ts >= 15 * 60000
    for i in P:
        team = 100 if i <= 5 else 200
        P[i]["team_k14"], P[i]["team_k"] = tk[team]
    res[gid] = dict(game=r["GameId"], minutes=end / 60000, p=P)
    if n % 20 == 0: json.dump(res, open(OUT, "w")); print(n, flush=True)
    time.sleep(0.3)
json.dump(res, open(OUT, "w")); print("finished", len(res), flush=True)
