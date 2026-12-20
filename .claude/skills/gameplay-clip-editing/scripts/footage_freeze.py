#!/usr/bin/env python3
"""Footage that turns into a still: frozen picture inside a segment that should be moving footage.

    python3 footage_freeze.py <render.mp4> <timeline.json> [--min 1.0]

Why (ay 11 Dec on psych 12.5, T518): "before we had the 369 gameplay itself, but now it's just a still frame". A clip's
source ran out (or a freeze PNG went stale) and the render held its last frame. Graph holds and cards are meant to be
still, so only segments whose visual is a video (and `clip` segments) are checked.
Runs ffmpeg freezedetect on the render (about 1-3 min for an 18 min half-size draft), maps each freeze to the timeline
(segs[{from, dur, kind, id, visual{type, src}}], 30 fps) and prints the ones that overlap footage by --min s or more.
Exit 1 when anything is flagged. Open a frame strip of each flag before acting (a paused broadcast can be real).
"""
import json, re, subprocess, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument("render"); ap.add_argument("timeline")
ap.add_argument("--min", type=float, default=1.0); ap.add_argument("--fps", type=float, default=30.0)
ap.add_argument("--noise", default="-55dB")
a = ap.parse_args()
T = json.load(open(a.timeline))
foot = []
for s in T["segs"]:
    v = s.get("visual") or {}
    if s.get("kind") == "clip" or v.get("type") == "video":
        src = v.get("src") or s.get("src") or ""
        foot.append((s["from"] / a.fps, (s["from"] + s["dur"]) / a.fps, s.get("id") or s.get("kind"), src.split("/")[-1]))
out = subprocess.run(["ffmpeg", "-nostdin", "-i", a.render, "-an", "-vf", f"freezedetect=n={a.noise}:d={a.min}", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"freeze_start: ([0-9.]+)", out)]
en = [float(x) for x in re.findall(r"freeze_end: ([0-9.]+)", out)]
if len(en) < len(st): en.append(T["total"] / a.fps)
def mmss(x): return f"{int(x//60)}:{x%60:04.1f}"
n = 0
for f0, f1 in zip(st, en):
    for s0, s1, i, src in foot:
        o0, o1 = max(f0, s0), min(f1, s1)
        if o1 - o0 >= a.min:
            n += 1
            print(f"STILL IN FOOTAGE {mmss(o0)}-{mmss(o1)} ({o1-o0:.1f} s) line {i}, source {src}")
print(f"{len(st)} freezes in the render, {n} inside footage")
sys.exit(1 if n else 0)
