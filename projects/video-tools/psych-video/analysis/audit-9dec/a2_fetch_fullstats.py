"""A2 fetch (audit 9 Dec): Riot's per-minute player stats for the WHOLE game (not just minutes 5/10/14 as c34), for every
V5 Worlds/MSI game 2022-26 in timelines/game_list.json, from Leaguepedia's V5 data timeline pages (same source and API as
timelines/fetch_compact.py). Keeps per minute, per participant: total gold, xp, CS (lane + jungle), damage to champions,
damage taken, level. One small json per game in timelines/fullstats/. Polite: one request at a time."""
import json, sys, time, subprocess, urllib.parse, os
OUT = "/mnt/project-files/psych-video/analysis/timelines/fullstats"
rows = json.load(open("/mnt/project-files/psych-video/analysis/timelines/game_list.json"))
rows = [r for r in rows if r["TimelinePage"].startswith("V5")]
# Worlds 2026 and 2025 first (the script's games), then the rest
rows.sort(key=lambda r: (0 if "2026 Season World" in r["GameId"] else 1 if "2025 Season World" in r["GameId"] else 2, r["GameId"]))
def page(title):
    for a in range(4):
        u = "https://lol.fandom.com/api.php?" + urllib.parse.urlencode(dict(action="query", prop="revisions", rvprop="content", rvslots="main", format="json", titles=title))
        r = subprocess.run(["curl", "-s", "-m", "120", "-A", "psych-audit/1.0 (research)", u], capture_output=True, text=True).stdout
        try:
            pg = list(json.loads(r)["query"]["pages"].values())[0]
            return json.loads(pg["revisions"][0]["slots"]["main"]["*"])
        except Exception: time.sleep(3 * (a + 1))
n = 0
for r in rows:
    f = OUT + "/" + r["RiotPlatformGameId"] + ".json"
    if os.path.exists(f): continue
    t = page(r["TimelinePage"])
    if not t: print("FAIL", r["GameId"], flush=True); continue
    fr_out = []
    for fr in t["frames"]:
        pf = fr["participantFrames"]
        fr_out.append(dict(ts=fr["timestamp"], p={i: [p["totalGold"], p["xp"], p["minionsKilled"] + p["jungleMinionsKilled"],
                                                       p.get("damageStats", {}).get("totalDamageDoneToChampions"), p.get("damageStats", {}).get("totalDamageTaken"), p.get("level")]
                                                   for i, p in pf.items()}))
    json.dump(dict(meta=r, frames=fr_out), open(f, "w")); n += 1
    if n % 50 == 0: print("done", n, flush=True)
    time.sleep(0.2)
print("finished", n, flush=True)
