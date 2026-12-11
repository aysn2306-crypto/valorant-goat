"""Fetch Riot's game timelines (and, for Worlds Main Event games, the game summary) from Leaguepedia's V5 data pages
through the wiki API (lol.fandom.com/api.php, prop=revisions), and keep a COMPACT copy per game:
per-minute total gold and XP for each of the 10 players, positions, and the kill / building / epic-monster / soul / end
events with timestamps. Raw pages are not kept (about 1 MB each). Source list: game_list.json (PostgameJsonMetadata)."""
import json, os, sys, time, subprocess, urllib.parse
OUT = "/mnt/project-files/psych-video/analysis/timelines/compact"
rows = json.load(open(sys.argv[1]))
def page(title):
    for a in range(4):
        u = "https://lol.fandom.com/api.php?" + urllib.parse.urlencode(dict(action="query", prop="revisions", rvprop="content", rvslots="main", format="json", titles=title))
        r = subprocess.run(["curl", "-s", "-m", "120", u], capture_output=True, text=True).stdout
        try:
            pg = list(json.loads(r)["query"]["pages"].values())[0]
            return json.loads(pg["revisions"][0]["slots"]["main"]["*"])
        except Exception:
            time.sleep(3 * (a + 1))
    return None
KEEP = {"CHAMPION_KILL", "BUILDING_KILL", "ELITE_MONSTER_KILL", "DRAGON_SOUL_GIVEN", "GAME_END", "CHAMPION_SPECIAL_KILL"}
done = 0
for r in rows:
    gid = r["RiotPlatformGameId"]; f = f"{OUT}/{gid}.json"
    if os.path.exists(f): continue
    t = page(r["TimelinePage"])
    if not t: print("FAIL", gid, flush=True); continue
    frames = []
    for fr in t["frames"]:
        pf = fr["participantFrames"]
        frames.append({"ts": fr["timestamp"], "gold": [pf[str(i)]["totalGold"] for i in range(1, 11)], "xp": [pf[str(i)]["xp"] for i in range(1, 11)],
                       "pos": [[pf[str(i)].get("position", {}).get("x"), pf[str(i)].get("position", {}).get("y")] for i in range(1, 11)]})
    ev = [e for fr in t["frames"] for e in fr["events"] if e["type"] in KEEP]
    out = {"meta": r, "frames": frames, "events": ev}
    if "World Championship/Main Event" in r["OverviewPage"] or "Mid-Season" in r["OverviewPage"]:
        s = page(r["StatsPage"])
        if s:
            out["players"] = [{"pid": p["participantId"], "team": p["teamId"], "name": p.get("riotIdGameName") or p.get("summonerName") or p.get("riotIdName"), "champ": p.get("championName") or p.get("championId"),
                               "k": p.get("kills"), "d": p.get("deaths"), "a": p.get("assists"), "win": p.get("win"), "pos": p.get("teamPosition")} for p in s.get("participants", [])]
            out["duration"] = s.get("gameDuration")
    json.dump(out, open(f, "w"))
    done += 1
    if done % 50 == 0: print("done", done, flush=True)
    time.sleep(0.3)
print("finished", done, flush=True)
