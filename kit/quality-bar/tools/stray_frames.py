#!/usr/bin/env python3
"""Stray frames at a cut: two hard cuts 1 to 7 frames apart, so a shot shows for a split second (an old graph between a clip
and the next scene). flash_scan.py misses these: it only finds a picture that comes back to the one before it.

    python3 stray_frames.py <render.mp4> [--max 7] [--thr 9] [--own 3] [--all] [--timeline timeline.json] [--sheet out.jpg]

Look at every FAIL on the --sheet: an old picture is a bug, and so is an empty first frame (draw the scene's picture from frame 0).
A wipe or dissolve can also show up here. Exit 1 if any are found. With --timeline, a hit well inside one gameplay clip is a WARN (the broadcast's own cut) and not a FAIL."""
import json, subprocess, sys
import numpy as np

def opt(n, d=None): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d

def frames(mp4, w=64, h=36):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", mp4, "-an", "-vf", f"fps=30,scale={w}:{h}:flags=area,format=rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    raw = p.stdout.read()
    if p.wait(): sys.exit("ffmpeg could not read the render")
    return np.frombuffer(raw, np.uint8).reshape(-1, h * w * 3).astype(np.int16)

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    mp4, MAX, THR = sys.argv[1], int(opt("--max", 7)), float(opt("--thr", 9)); OWN = float(opt("--own", 3))
    F = frames(mp4); n = len(F)
    d = np.zeros(n + 1); d[1:n] = [np.abs(F[i] - F[i - 1]).mean() for i in range(1, n)]
    def cut(i):  # a jump far bigger than the movement on either side of it
        near = [d[j] for j in range(max(1, i - 6), min(n, i + 7)) if j != i]
        return d[i] > THR and d[i] > 4 * np.median(near)
    cuts = [i for i in range(1, n) if cut(i)]
    clips = [(s["from"], s["from"] + s["dur"]) for s in json.load(open(opt("--timeline")))["segs"] if s.get("kind") == "clip"] if opt("--timeline") else []
    def own(a, b):  # how much of the short shot is in neither neighbour: near 0 for a fade or for parts popping in one after the other
        lo, hi = np.minimum(F[a - 1], F[b]), np.maximum(F[a - 1], F[b]); m = F[a:b].astype(float)
        return float((np.maximum(lo - m, 0) + np.maximum(m - hi, 0)).mean(axis=1).min())
    near = [(a, b, own(a, b)) for a in cuts for b in cuts if 0 < b - a <= MAX]
    if "--all" in sys.argv: print("\n".join(f"  {a/30:.2f} +{b-a}  own {o:.1f}" for a, b, o in near))
    hits, end = [], 0
    for a, b, o in near:  # overlapping hits are one
        if o > OWN and a >= end: hits.append((a, b)); end = b
    bad = 0
    for a, b in hits:
        inside = any(s <= a and b <= e - 2 for s, e in clips); bad += not inside
        print(f"{'WARN' if inside else 'FAIL'} {int(a/30//60)}:{a/30%60:05.2f}  a picture shows for {b-a} frame{'s' * (b-a > 1)} (frames {a} to {b-1}){', inside a clip' if inside else ''}")
    print(f"{bad} FAIL, {len(hits)-bad} WARN, {len(cuts)} hard cuts, {n} frames")
    if hits and opt("--sheet"):
        from PIL import Image
        W = Image.new("RGB", (7 * 320, 184 * len(hits)))
        for r, (a, b) in enumerate(hits):
            for k in range(7):
                f = a - 2 + k
                x = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, f + .2) / 30:.4f}", "-i", mp4, "-frames:v", "1", "-s", "320x180", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                if x: W.paste(Image.frombytes("RGB", (320, 180), x), (k * 320, r * 184))
        W.save(opt("--sheet"))
    sys.exit(1 if bad else 0)

if __name__ == "__main__": main()
