"""Fetch Riot timelines + game summary (Leaguepedia V4/V5 data pages) for big-game knockouts not in compact/:
Worlds 2014-2020 + MSI 2015-2019 (Quarter/Semi/Finals) and First Stand 2025-26 knockouts. Compact copy like fetch_compact.py,
plus players (name, champion id, team), winner and duration from the summary page."""
import json, os, sys, time, subprocess, urllib.parse, re
OUT = "/mnt/project-files/psych-video/analysis/timelines/compact-2014-20"
rows = [r for r in json.load(open(sys.argv[1])) if re.search(r"Quarter|Semi|Final", r["GameId"].rsplit("_", 2)[0].split("_", 1)[-1] if "_" in r["GameId"] else "")]
print(len(rows), "knockout games", flush=True)
def page(title):
    for a in range(5):
        u = "https://lol.fandom.com/api.php?" + urllib.parse.urlencode(dict(action="query", prop="revisions", rvprop="content", rvslots="main", format="json", titles=title))
        r = subprocess.run(["curl", "-s", "-m", "120", "-A", "research-script/1.0", u], capture_output=True, text=True).stdout
        try:
            pg = list(json.loads(r)["query"]["pages"].values())[0]
            return json.loads(pg["revisions"][0]["slots"]["main"]["*"])
        except Exception:
            time.sleep(4 * (a + 1))
    return None
KEEP = {"CHAMPION_KILL", "BUILDING_KILL", "ELITE_MONSTER_KILL", "DRAGON_SOUL_GIVEN", "GAME_END", "CHAMPION_SPECIAL_KILL"}
for r in rows:
    gid = r["RiotPlatformGameId"]; f = f"{OUT}/{gid}.json"
    if os.path.exists(f): continue
    t = page(r["TimelinePage"]); s = page(r["StatsPage"])
    if not t or not s: print("FAIL", gid, r["GameId"], flush=True); continue
    frames = []
    for fr in t["frames"]:
        pf = fr["participantFrames"]
        frames.append({"ts": fr["timestamp"], "gold": [pf[str(i)]["totalGold"] for i in range(1, 11)], "xp": [pf[str(i)]["xp"] for i in range(1, 11)]})
    ev = [e for fr in t["frames"] for e in fr["events"] if e["type"] in KEEP]
    ids = {p["participantId"]: (p.get("player", {}).get("summonerName") or "") for p in s.get("participantIdentities", [])}
    pl = []
    for p in s["participants"]:
        st = p.get("stats", p)
        pl.append({"pid": p["participantId"], "team": p["teamId"], "name": ids.get(p["participantId"]) or p.get("riotIdGameName") or p.get("summonerName"),
                   "champ": p.get("championName") or p.get("championId"), "k": st.get("kills"), "d": st.get("deaths"), "a": st.get("assists"), "win": st.get("win")})
    win = [tm["teamId"] for tm in s["teams"] if tm.get("win") in ("Win", True)]
    json.dump({"meta": r, "frames": frames, "events": ev, "players": pl, "winner": win[0] if win else None, "duration": s.get("gameDuration")}, open(f, "w"))
    time.sleep(0.5)
print("finished", flush=True)
