"""C34 (ay 8 Dec 07:47, Y11): knight says Chovy gave him "no pressure". Measure lane pressure in the Worlds 2026 final
from Riot's timelines (compact copies, per-minute positions + every kill with its position), minutes 0-14:
- roam share: minutes 3-14 where the mid laner stood more than 2,500 units from the mid lane (the base-to-base diagonal)
  and outside his own base (= he was free to leave his lane)
- map kills: kills + assists before 14:00 more than 2,500 units from the mid lane (= impact on the rest of the map)
- lane deaths: deaths before 14:00 (pressure put on him)
Compared with each player's other Worlds 2026 games and with every mid at Worlds 2026.
Measured: positions once a minute and kill events. Not measured: damage traded in lane (not in the compact files)."""
import json, glob, math, collections, csv, sys
C = "/mnt/project-files/psych-video/analysis/timelines/compact"
def dmid(p): return abs(p["x"] - p["y"]) / math.sqrt(2) if isinstance(p, dict) else abs(p[0] - p[1]) / math.sqrt(2)
def inbase(p, team):
    x, y = (p["x"], p["y"]) if isinstance(p, dict) else p
    return (x + y < 5200) if team == 100 else (x + y > 24500)
rows = []
for f in glob.glob(C + "/*.json"):
    g = json.load(open(f)); m = g["meta"]
    if "2026 Season World Championship" not in m.get("OverviewPage", ""): continue
    if not g.get("frames") or not g.get("players"): continue
    P = {p["pid"]: p for p in g["players"]}
    for pid in (3, 8):
        team = P[pid]["team"]
        away = tot = 0
        for fr in g["frames"]:
            mi = fr["ts"] / 60000
            if 3 <= mi <= 14 and len(fr["pos"]) == 10:
                pos = fr["pos"][pid - 1]; tot += 1
                if dmid(pos) > 2500 and not inbase(pos, team): away += 1
        mk = lane_d = ka = 0
        for e in g["events"]:
            if e["type"] != "CHAMPION_KILL" or e["timestamp"] > 14 * 60000: continue
            inv = e.get("killerId") == pid or pid in (e.get("assistingParticipantIds") or [])
            if inv:
                ka += 1
                if dmid(e["position"]) > 2500: mk += 1
            if e.get("victimId") == pid: lane_d += 1
        rows.append(dict(game=m["GameId"], final="_Finals_" in m["GameId"], player=P[pid]["name"], champ=P[pid]["champ"],
                         roam_share=away / max(tot, 1), map_ka14=mk, ka14=ka, deaths14=lane_d))
out = "/mnt/project-files/psych-video/analysis/models-v3/c34-lane-pressure/c34_mid_rows.csv"
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def avg(rs, k): return sum(r[k] for r in rs) / len(rs) if rs else float("nan")
def show(lbl, rs): print(f"{lbl:40s} n={len(rs):3d} roam={avg(rs,'roam_share'):.2f} map_ka14={avg(rs,'map_ka14'):.2f} ka14={avg(rs,'ka14'):.2f} deaths14={avg(rs,'deaths14'):.2f}")
fin = [r for r in rows if r["final"]]
for r in sorted(fin, key=lambda r: (r["game"], r["player"])): print(r)
for who in ("BLG Knight", "GEN Chovy"):
    show(who + " final", [r for r in fin if r["player"] == who])
    show(who + " other Worlds 2026", [r for r in rows if r["player"] == who and not r["final"]])
show("all mids Worlds 2026", rows)
