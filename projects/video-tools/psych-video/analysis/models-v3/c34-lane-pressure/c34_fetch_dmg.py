"""C34 part 2: Riot's per-minute damage stats (damageStats, championStats) for every Worlds 2026 Main Event game, from
Leaguepedia's V5 timeline pages (same source as analysis/timelines/fetch_compact.py). Keeps, for minutes 5/10/14 and each
of the 10 players: totalDamageDoneToChampions, totalDamageTaken, timeEnemySpentControlled, gold, xp, minions."""
import json, sys, time, subprocess, urllib.parse, os
rows = json.load(open(sys.argv[1])); OUT = sys.argv[2]; res = {}
if os.path.exists(OUT): res = json.load(open(OUT))
def page(title):
    for a in range(4):
        u = "https://lol.fandom.com/api.php?" + urllib.parse.urlencode(dict(action="query", prop="revisions", rvprop="content", rvslots="main", format="json", titles=title))
        r = subprocess.run(["curl", "-s", "-m", "120", u], capture_output=True, text=True).stdout
        try:
            pg = list(json.loads(r)["query"]["pages"].values())[0]
            return json.loads(pg["revisions"][0]["slots"]["main"]["*"])
        except Exception: time.sleep(3 * (a + 1))
for r in rows:
    gid = r["GameId"]
    if gid in res: continue
    t = page(r["TimelinePage"])
    if not t: print("FAIL", gid, flush=True); continue
    keep = {}
    for fr in t["frames"]:
        mi = round(fr["timestamp"] / 60000)
        if mi in (5, 10, 14):
            keep[mi] = {i: dict(dmg=pf["damageStats"]["totalDamageDoneToChampions"], taken=pf["damageStats"]["totalDamageTaken"],
                                cc=pf.get("timeEnemySpentControlled"), gold=pf["totalGold"], xp=pf["xp"], cs=pf["minionsKilled"] + pf["jungleMinionsKilled"])
                        for i, pf in fr["participantFrames"].items()}
    res[gid] = keep; json.dump(res, open(OUT, "w")); time.sleep(0.3)
print("finished", len(res), flush=True)
