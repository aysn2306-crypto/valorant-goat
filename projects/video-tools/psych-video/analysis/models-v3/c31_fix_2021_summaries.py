"""2021 Worlds/MSI knockout timelines in compact/ are Riot's V4 format with no GAME_END and no names: fetch the V4 summary
page for each and save winner + players to timelines/compact-2021-summary/<gid>.json."""
import json, glob, os, re, time, subprocess, urllib.parse
C = "/mnt/project-files/psych-video/analysis/timelines/compact"; OUT = "/mnt/project-files/psych-video/analysis/timelines/compact-2021-summary"
os.makedirs(OUT, exist_ok=True)
KO = re.compile(r"Playoff|Knockout|Bracket|Quarter|Semi|Final", re.I)
for f in sorted(glob.glob(C + "/*.json")):
    g = json.load(open(f)); m = g["meta"]
    if not KO.search(m["GameId"]) or any(e["type"] == "GAME_END" for e in g["events"]) and g.get("players"): continue
    o = f"{OUT}/{m['RiotPlatformGameId']}.json"
    if os.path.exists(o): continue
    for a in range(5):
        u = "https://lol.fandom.com/api.php?" + urllib.parse.urlencode(dict(action="query", prop="revisions", rvprop="content", rvslots="main", format="json", titles=m["StatsPage"]))
        try:
            s = json.loads(list(json.loads(subprocess.run(["curl", "-s", "-m", "120", "-A", "research-script/1.0", u], capture_output=True, text=True).stdout)["query"]["pages"].values())[0]["revisions"][0]["slots"]["main"]["*"]); break
        except Exception: s = None; time.sleep(4 * (a + 1))
    if not s: print("FAIL", m["GameId"], flush=True); continue
    ids = {p["participantId"]: (p.get("player", {}).get("summonerName") or "") for p in s.get("participantIdentities", [])}
    pl = [{"pid": p["participantId"], "team": p["teamId"], "name": ids.get(p["participantId"]) or p.get("riotIdGameName") or p.get("summonerName"), "champ": p.get("championName") or p.get("championId")} for p in s["participants"]]
    win = [t["teamId"] for t in s["teams"] if t.get("win") in ("Win", True)]
    json.dump({"players": pl, "winner": win[0] if win else None, "duration": s.get("gameDuration")}, open(o, "w")); print("ok", m["GameId"], flush=True); time.sleep(0.5)
