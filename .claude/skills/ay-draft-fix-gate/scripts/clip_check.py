"""Gameplay clip check for a draft (league-clip-editing study, 10 Dec 2026).
Usage: python3 clip_check.py <render.mp4> <timeline.json> [--out report.md]
For every segment whose visual is a video it grabs frames every 1 s and reports:
  GAMEPLAY  share of frames that look like League gameplay (green/brown terrain share > 0.18 of a 160x90 frame)
  SOFT      Laplacian sharpness below 0.75x the median of all gameplay segments -> likely a crop-zoom upscale
  SHORT     gameplay segment under 6 s (refs GGN/Myth: median gameplay stretch 14 s)
  REPEAT    two segments showing the same footage (black/fade frames and a shot split across two touching segments are skipped) (mean abs diff < 9 on 160x90 frames; different moments score 25+)
It flags; a person confirms by eye on the frames before calling anything a fail."""
import json, subprocess, sys, numpy as np, cv2
from PIL import Image
mp4, tl = sys.argv[1], sys.argv[2]
out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
T = json.load(open(tl)); fps = 30
def frames(a, d):
    n = max(1, int(d)); ts = [a + 0.3 + i * (d - 0.6) / max(n - 1, 1) for i in range(n)] if d > 0.6 else [a + d / 2]
    res = []
    for t in ts:
        r = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", mp4, "-frames:v", "1",
                            "-vf", "scale=480:270", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        if len(r.stdout) == 480 * 270 * 3: res.append((t, np.frombuffer(r.stdout, np.uint8).reshape(270, 480, 3)))
    return res
def green(im):
    a = np.asarray(Image.fromarray(im).resize((160, 90)).convert("HSV")).astype(float)
    h, s, v = a[..., 0] * 360 / 255, a[..., 1] / 255, a[..., 2] / 255
    return ((h > 45) & (h < 170) & (s > .15) & (v > .15)).mean()
def sharp(im):
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)[20:230, 40:440]; return cv2.Laplacian(g, cv2.CV_64F).var()
rows = []
for s in T["segs"]:
    v = s.get("visual") or {}
    if v.get("type") != "video": continue
    a, d = s["from"] / fps, s["dur"] / fps
    fr = frames(a, d)
    if not fr: continue
    gp = np.mean([green(f) > .18 for _, f in fr])
    sh = np.median([sharp(f) for _, f in fr])
    small = [x for x in (np.asarray(Image.fromarray(f).resize((160, 90))).astype(float) for _, f in fr) if x.mean() > 30]  # skip fades/black
    rows.append(dict(id=s["id"], kind=s["kind"], a=a, d=d, src=str(v.get("src", "")).split("/")[-1], gp=gp, sh=sh, small=small))
gsh = np.median([r["sh"] for r in rows if r["gp"] >= .5] or [1])
lines = [f"# clip_check: {mp4.split('/')[-1]}", "", f"gameplay segments' median sharpness {gsh:.0f}", "",
         "| time | id | kind | dur | gameplay | sharp | flags | source |", "|---|---|---|---|---|---|---|---|"]
for i, r in enumerate(rows):
    fl = []
    if r["gp"] >= .5:
        if r["sh"] < .75 * gsh: fl.append("SOFT")
        if r["d"] < 6 and r["kind"] != "clip": fl.append("SHORT")
    for j, q in enumerate(rows):
        if j == i or not r["small"] or not q["small"]: continue
        if q["src"] == r["src"] and min(abs(q["a"] - (r["a"] + r["d"])), abs(r["a"] - (q["a"] + q["d"]))) < 0.2: continue  # one shot split in two
        m = min(abs(x - y).mean() for x in r["small"] for y in q["small"])
        if m < 9: fl.append(f"REPEAT of {q['id']} @{int(q['a']//60)}:{q['a']%60:04.1f}")
    r["fl"] = fl
    lines.append(f"| {int(r['a']//60)}:{r['a']%60:04.1f} | {r['id']} | {r['kind']} | {r['d']:.1f} | {r['gp']:.0%} | {r['sh']:.0f} | {', '.join(fl)} | {r['src'][:60]} |")
g = [r for r in rows if r["gp"] >= .5]
lines += ["", f"{len(g)} gameplay segments, median {np.median([r['d'] for r in g]) if g else 0:.1f} s (refs GGN/Myth: 14 s stretches)"]
txt = "\n".join(lines); print(txt)
if out: open(out, "w").write(txt + "\n")
