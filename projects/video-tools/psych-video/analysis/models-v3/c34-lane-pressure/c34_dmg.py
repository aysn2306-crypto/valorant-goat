"""C34 part 3: lane pressure in damage. For each Worlds 2026 game, mids = participants 3 (blue) and 8 (red).
At 14:00: damage each mid did to champions, damage each mid took, gold/xp/cs. Names from the compact files' player rows."""
import json, glob, collections
D = json.load(open("/mnt/project-files/psych-video/analysis/models-v3/c34-lane-pressure/c34_dmg_w26.json"))
C = "/mnt/project-files/psych-video/analysis/timelines/compact"
names = {}
for f in glob.glob(C + "/*.json"):
    g = json.load(open(f))
    gid = g["meta"].get("GameId", "")
    if gid in D and g.get("players"): names[gid] = {p["pid"]: p["name"] for p in g["players"]}
rows = []
for gid, fr in D.items():
    m = fr.get("14") or fr.get(14)
    if not m or gid not in names: continue
    for me, op in (("3", "8"), ("8", "3")):
        rows.append(dict(game=gid, final="_Finals_" in gid, player=names[gid][int(me)], dmg14=m[me]["dmg"], taken14=m[me]["taken"],
                         opp_dmg14=m[op]["dmg"], cs14=m[me]["cs"], cc=m[me]["cc"]))
def avg(rs, k): return sum(r[k] for r in rs) / len(rs)
for who in ("BLG Knight", "GEN Chovy"):
    for lbl, rs in (("final", [r for r in rows if r["player"] == who and r["final"]]), ("other W26", [r for r in rows if r["player"] == who and not r["final"]])):
        print(f"{who:11s} {lbl:9s} n={len(rs):2d} dmg14={avg(rs,'dmg14'):6.0f} taken14={avg(rs,'taken14'):6.0f} opp_mid_dmg14={avg(rs,'opp_dmg14'):6.0f} cs14={avg(rs,'cs14'):5.1f}")
print("all mids W26 n=%d dmg14=%.0f taken14=%.0f" % (len(rows), avg(rows, "dmg14"), avg(rows, "taken14")))
for r in sorted([r for r in rows if r["final"]], key=lambda r: r["game"]): print(r)
# rank: Chovy's damage at 14 in each final game vs all mid-games at Worlds 2026
allv = sorted(r["dmg14"] for r in rows)
for r in rows:
    if r["final"] and r["player"] == "GEN Chovy": print(r["game"][-3:], "Chovy dmg14 percentile", round(100 * sum(v < r["dmg14"] for v in allv) / len(allv)))
