"""Music map from a draft timeline (overnight 9 Dec). Lists every place the bed stops, restarts a song from a new point, or
jumps between songs, and says what is on screen/voice there, so AA12/AA14-type cut-outs are found before ay hears them.
Usage: python3 music_map.py <timeline.json> [--fps 30]"""
import json, sys
T = json.load(open(sys.argv[1])); fps = 30
segs = T["segs"]; mus = sorted(T["music"], key=lambda m: m["from"])
def at(fr):
    for s in segs:
        if s["from"] <= fr < s["from"] + s["dur"]: return f'{s["kind"]}:{s["id"]}'
    return "-"
def ts(fr): s = fr / fps; return f"{int(s//60)}:{s%60:05.2f}"
rows = []
for a, b in zip(mus, mus[1:]):
    end = a["from"] + a["dur"]; gap = b["from"] - end
    cont = abs(b["start"] - (a["start"] + a["dur"] / fps)) < 0.2 and a["src"] == b["src"]
    kinds = {at(f).split(":")[0] for f in range(end, max(end + 1, b["from"]))}
    if gap > 9:   # more than 0.3 s of no bed
        rows.append((ts(end), ts(b["from"]), f"GAP {gap/fps:.1f}s", "under " + ",".join(sorted({at(f) for f in range(end, b['from'], 15)})),
                     "clip hole (ok if a hype clip)" if kinds <= {"clip"} else "CHECK: bed missing under narration/graph"))
    if not cont:
        what = "song change" if a["src"] != b["src"] else f"jump in song ({a['start'] + a['dur']/fps:.1f}s -> {b['start']:.1f}s)"
        xf = ("fadeOut" in a) and ("fadeIn" in b)
        rows.append((ts(b["from"]), "", what + (" with crossfade" if xf and gap <= 9 else (" after a gap" if gap > 9 else " HARD CUT (no fades)")),
                     at(b["from"]), "" if (xf or gap > 9) else "CHECK: audible restart"))
print("start\tend\tevent\twhere\tverdict")
for r in rows: print("\t".join(r))
