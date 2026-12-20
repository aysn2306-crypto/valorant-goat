"""hold_check.py timeline.json [public_dir] [--render draft.mp4] [--out report.md]

ay's rule: after a graph changes, it sits still about 0.7 s (MIN = 21 frames; ay 8 Dec Y14, see QUESTIONS.md Q1)
before the picture cuts to something else. For each run of graphic segments, find the last frame that changed
(> 0.15% of pixels by > 20 grey levels at 192x108) inside the part that is shown, and report runs where the cut comes
less than MIN frames after that change. Text counters and fades count as changes, so confirm flags by eye.

Which segments are graphics:
  - psych timelines: visual.type "graphic" with a src file (read from public_dir), as before
  - edit-engine timelines (kit edit-engine/plan.py): kind "graphic" or "card", and any visual drawn in Remotion
    (any visual type other than video, image or a graphic file: bars, number, chapter, words, outro, or a type a new
    video adds, such as scatter). These have no file, so they are measured on the render: pass --render.
A segment's own fadeOut frames are left out of the measurement (the fade is the cut, not a change in the graph).

Exit codes: 0 = every graphic run was measured (flags, if any, are listed for a check by eye);
1 = the timeline has graphics and some or all of them could not be measured (no --render for drawn graphics, a file
missing, a render too short). An empty table never means "all fine" unless the timeline has no graphics.
"""
import argparse, json, os, subprocess, sys
import numpy as np

FPS, W, H = 30, 192, 108
MIN = 21  # ay 8 Dec (Y14): a 0.7 s pause after a graph change (was 30 = 1 s, ay V26); open question Q1
FILE_TYPES = {"video", "image", "graphic"}  # anything else is drawn in Remotion

ap = argparse.ArgumentParser(description="graph hold check (about 0.7 s still before every cut)")
ap.add_argument("timeline")
ap.add_argument("public_dir", nargs="?", default=None, help="folder the timeline's src paths are relative to (psych graphics as files)")
ap.add_argument("--render", help="the draft render: needed for graphics drawn in Remotion (edit-engine)")
ap.add_argument("--out", help="also write the report here (markdown)")
A = ap.parse_args()
tl = json.load(open(A.timeline))
segs = tl["segs"]
fps = tl.get("fps", FPS)


def frames(p, start, count):
    """count frames from second `start` of file p, grey, 192x108 (the file is read at its own frame rate)"""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{start:.3f}", "-i", p, "-frames:v", str(max(int(count), 1)),
                        "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W).astype(np.int16)


def kind_of(s):
    v = s.get("visual", {}) or {}
    if v.get("type") == "graphic" and v.get("src"): return "file"
    if s.get("kind") in ("graphic", "card") or (v.get("type") and v.get("type") not in FILE_TYPES): return "drawn"
    return None


def same_run(a, b):
    va, vb = a.get("visual", {}) or {}, b.get("visual", {}) or {}
    if kind_of(a) == "file": return kind_of(b) == "file" and vb.get("src") == va.get("src")
    return kind_of(b) == "drawn" and json.dumps(va, sort_keys=True) == json.dumps(vb, sort_keys=True)


runs, i = [], 0
while i < len(segs):
    s = segs[i]
    if not kind_of(s): i += 1; continue
    j = i
    while j + 1 < len(segs) and same_run(s, segs[j + 1]): j += 1
    nxt = segs[j + 1] if j + 1 < len(segs) else None
    holdimg = nxt is not None and (nxt.get("visual", {}) or {}).get("type") == "image" and str(nxt.get("id", "")).endswith("-hold")
    runs.append((i, j, holdimg)); i = j + 1

render_frames = None
if A.render:
    if not os.path.exists(A.render): sys.exit(f"hold_check: render not found: {A.render}")

rows, unmeasured, measured = [], [], 0
for i, j, holdimg in runs:
    first, last = segs[i], segs[j]
    extra = segs[j + 1]["dur"] if holdimg else 0
    fade = int(last.get("fadeOut") or 0)
    if kind_of(last) == "file":
        v = last["visual"]
        if not A.public_dir: unmeasured.append((last["id"], "graphic file, but no public_dir given")); continue
        p = os.path.realpath(os.path.join(A.public_dir, v["src"])); rate = v.get("rate", 1.0)
        if not os.path.exists(p): unmeasured.append((last["id"], f"file missing: {v['src']}")); continue
        a = frames(p, v.get("start", 0.0), max(0, last["dur"] - fade) * rate + 1)
        label = os.path.basename(v["src"])
    else:
        rate = 1.0
        if not A.render: unmeasured.append((last["id"], f"drawn in Remotion ({(last.get('visual') or {}).get('type') or last.get('kind')}): pass --render")); continue
        n = last["from"] + last["dur"] - first["from"] - fade
        a = frames(A.render, first["from"] / fps, n)
        label = f"{(last.get('visual') or {}).get('type', last.get('kind'))} (render)"
    if len(a) < 3: unmeasured.append((last["id"], f"only {len(a)} frames read")); continue
    measured += 1
    ch = [k for k in range(1, len(a)) if (np.abs(a[k] - a[k - 1]) > 20).mean() > 0.0015]
    lastc = ch[-1] if ch else 0
    shown = len(a) - 1
    still_after = (shown - lastc) / rate + extra
    t_end = (last["from"] + last["dur"] + extra) / fps
    if still_after < MIN:
        rows.append((t_end, last["id"], label, round(still_after / fps, 2)))

txt = (f"Graphic runs: {len(runs)}, measured: {measured}, not measured: {len(unmeasured)}. Flags (still under {MIN / fps:.1f} s before the cut): {len(rows)}\n\n"
       "| cut at | line | graphic | still before cut (s) |\n|---|---|---|---|\n"
       + "".join(f"| {int(t // 60)}:{t % 60:05.2f} | {a} | {b} | {c} |\n" for t, a, b, c in rows))
if unmeasured:
    txt += "\nNOT MEASURED (the check is incomplete until these are measured):\n" + "".join(f"- {sid}: {why}\n" for sid, why in unmeasured)
if not runs:
    txt += "\nNo graphic segments in this timeline.\n"
print(txt)
if A.out: open(A.out, "w").write(f"# Hold check (about {MIN / fps:.1f} s still after every graph change; QUESTIONS.md Q1)\n\n" + txt)
if unmeasured:
    print(f"hold_check: FAIL: {len(unmeasured)} of {len(runs)} graphic runs not measured", file=sys.stderr)
    sys.exit(1)
