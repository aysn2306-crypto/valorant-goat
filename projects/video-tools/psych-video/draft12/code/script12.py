"""script12.py timeline.json lines.json out.md "title" NEW_IDS(comma) -> script copy in timeline order with chapters + what's on screen"""
import json, sys, os, re
tl, lj, out, title, new = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], set(sys.argv[5].split(","))
back = set(sys.argv[6].split(",")) if len(sys.argv) > 6 else set()
T = json.load(open(tl)); L = {x["id"]: x["text"] for x in json.load(open(lj))}
CH = {"O1": "Intro", "1": "1. Was knight right about Chovy?", "R1": "2. Regions", "25": "3. Nothing to lose (DRX and Los Ratones)",
      "C1r": "4. What makes players clutch", "C1n": "4. What makes players clutch", "68": "Ending"}
def ts(fr): s = fr / 30; return f"{int(s // 60)}:{s % 60:04.1f}"
def what(v):
    if not v: return "?"
    if v.get("type") == "outro": return "end card"
    src = v.get("src", ""); b = os.path.basename(src)
    b = re.sub(r"(-clean)?\.(mp4|png|jpg)$", "", b)
    st = v.get("start")
    held = v.get("rate") is not None and v.get("rate") < 0.1
    if src.startswith("_local/freeze/") or held: return f"{b} (held still)"
    if v.get("type") == "graphic": return f"graph {b}"
    return f"{b}" + (f" from {st:.1f} s" if isinstance(st, (int, float)) else "")
o = [f"# {title}", "", "Scratch voice where ay hasn't recorded yet; times are this build. **NEW** = re-voiced in draft 12 (scratch voice). **BACK** = cut in draft 11, back in draft 12 on your call. Each line lists what's on screen under it (file names). Clips in italics.", ""]
done = set(); i = 0; segs = T["segs"]
while i < len(segs):
    s = segs[i]; sid = s.get("id"); j = i
    while j + 1 < len(segs) and segs[j + 1].get("id") == sid and segs[j + 1]["kind"] == s["kind"]: j += 1
    grp = segs[i:j + 1]
    if sid in CH and CH[sid] not in done: o += [f"## {CH[sid]}", ""]; done.add(CH[sid])
    shots = "; ".join(f"{ts(g['from'])} {what(g.get('visual'))}" for g in grp)
    if s["kind"] == "talk" and sid in L:
        tag = " (NEW)" if sid in new else (" (BACK)" if sid in back else "")
        o += [f"**{sid}.** `{ts(s['from'])}`{tag} {L[sid]}", "", f"> on screen: {shots}", ""]
    elif s["kind"] == "clip":
        d = sum(g["dur"] for g in grp) / 30
        o += [f"*`{ts(s['from'])}` clip {sid} ({d:.1f} s): {shots}*", ""]
    else:
        o += [f"*`{ts(s['from'])}` {s['kind']}: {shots}*", ""]
    i = j + 1
open(out, "w").write("\n".join(o) + "\n"); print("wrote", out, len(o), "lines")
