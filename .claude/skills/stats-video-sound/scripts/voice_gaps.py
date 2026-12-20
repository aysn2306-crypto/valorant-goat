#!/usr/bin/env python3
"""Voice gaps: stretches where ay's voice should be playing but the render has only music (or nothing).

    python3 voice_gaps.py <render.mp4> <timeline.json> [--drop 6] [--min 1.5]

Why (ay 11 Dec on psych 12.5, T538): "why did you cut off at 15:10? ... I'm not hearing anything ... audio only came back at
15:34". silencedetect missed it because the music bed kept playing. This reads the render's short-term loudness (EBU R128,
0.1 s steps), takes the median over every spoken window as the voice level, and flags any run of --min seconds or more
inside a spoken window that sits --drop dB or more under it.
Spoken window = a `talk` (or edit-engine `graphic`) segment with a `vo` file, from its start for `voDur` frames (timeline format of the psych
planner: segs[{from, dur, kind, id, vo, voDur}], 30 fps). Planned pauses under 2 s are ignored by --min.
Exit 1 when anything is flagged. Look at the flagged spans before acting (a planned silence inside a line is fine).
"""
import json, re, subprocess, sys, statistics, argparse

ap = argparse.ArgumentParser()
ap.add_argument("render"); ap.add_argument("timeline")
ap.add_argument("--drop", type=float, default=6.0); ap.add_argument("--min", type=float, default=1.5)
ap.add_argument("--fps", type=float, default=30.0)
a = ap.parse_args()

T = json.load(open(a.timeline))
wins = []
for s in T["segs"]:
    if s.get("kind") in ("talk", "graphic") and s.get("vo") and s.get("voDur"):  # graphic: edit-engine segments drawn under the voice
        wins.append((s["from"] / a.fps, (s["from"] + s["voDur"]) / a.fps, s.get("id")))

out = subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-i", a.render, "-vn", "-af", "ebur128=peak=none", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
pts = [(float(m.group(1)), float(m.group(2))) for m in re.finditer(r"t:\s*([0-9.]+)\s.*?S:\s*(-?[0-9.]+)", out)]
pts = [p for p in pts if p[0] >= 3.0]  # short-term loudness needs 3 s of audio
if not pts:
    sys.exit("no loudness read from the render")

def inwin(t):
    for w in wins:
        if w[0] + 0.5 <= t <= w[1] - 0.3: return w
    return None

spoken = [(t, s) for t, s in pts if inwin(t)]
med = statistics.median(s for _, s in spoken)
thr = med - a.drop
print(f"voice windows: {len(wins)}, median short-term loudness while talking {med:.1f} LUFS, flag under {thr:.1f} for {a.min}s+")
flags, run = [], None
for t, s in pts:
    w = inwin(t)
    low = w is not None and s < thr
    if low:
        run = run or [t, t, w[2], s]; run[1] = t; run[3] = min(run[3], s)
    elif run:
        if run[1] - run[0] >= a.min: flags.append(run)
        run = None
if run and run[1] - run[0] >= a.min: flags.append(run)
def mmss(x): return f"{int(x//60)}:{x%60:04.1f}"
for f0, f1, i, lo in flags:
    print(f"VOICE GAP {mmss(f0)}-{mmss(f1)} ({f1-f0:.1f} s) in line {i}: loudness down to {lo:.1f} LUFS (voice median {med:.1f})")
print(f"{len(flags)} flag(s)")
sys.exit(1 if flags else 0)
