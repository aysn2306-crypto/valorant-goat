#!/usr/bin/env python3
"""Frames for the moments where the picture carries the knowledge (spec tables, tier lists, build screens, graphs,
mouse on a scale, the minimap during a rotation). Time label on every tile, so every claim can cite its second.

  python frames.py sheet <video> --every 3 [--cols 6 --rows 6] [--dedupe]   whole video skim, contact sheets
  python frames.py at    <video> 1:23 4:56 10:02                          full-size stills at those seconds
  python frames.py spans <video> "3:10-3:40" "7:40-8:00" [--step 0.5]     dense frames + strip sheets per span

Out: <video folder>/frames/{sheets,at,spans}/... Open the sheets with Read (at most ~5 per message), then pull
full-size stills only for the seconds that matter ("just screenshot the important parts").
--dedupe drops tiles that look the same as the last kept one (dHash): it shrinks talking heads, slides and held
build screens, but gameplay changes every frame, so on gameplay it keeps nearly everything (xPetu test: 318 of 318).
"""
import argparse, glob, os, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ffmpeg, run, label, sec, font, low_priority
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["sheet", "at", "spans"]); ap.add_argument("video"); ap.add_argument("items", nargs="*")
ap.add_argument("--every", type=float, default=3.0); ap.add_argument("--step", type=float, default=0.5)
ap.add_argument("--cols", type=int, default=6); ap.add_argument("--rows", type=int, default=6)
ap.add_argument("--tile", type=int, default=320); ap.add_argument("--dedupe", action="store_true")
ap.add_argument("--out")
a = ap.parse_args()
low_priority()
FF = ffmpeg()
base = a.out or os.path.join(os.path.dirname(os.path.abspath(a.video)), "frames")


def dhash(im, n=8):
    g = im.convert("L").resize((n + 1, n))
    px = list(g.tobytes())
    return sum(1 << i for i in range(n * n) if px[(i // n) * (n + 1) + i % n] > px[(i // n) * (n + 1) + i % n + 1])


def sheets(files, times, outdir, prefix, title):
    os.makedirs(outdir, exist_ok=True)
    if not files: return []
    if a.dedupe:
        keep, last = [], None
        for f, t in zip(files, times):
            h = dhash(Image.open(f))
            if last is None or bin(h ^ last).count("1") > 6: keep.append((f, t)); last = h
        files, times = [k[0] for k in keep], [k[1] for k in keep]
    w = a.tile; im0 = Image.open(files[0]); h = int(im0.height * w / im0.width)
    per = a.cols * a.rows; F = font(max(14, w // 14)); HF = font(20); outs = []
    for si in range(0, len(files), per):
        chunk = list(zip(files, times))[si:si + per]
        rows = (len(chunk) + a.cols - 1) // a.cols
        sh = Image.new("RGB", (a.cols * w, rows * (h + 24) + 30), (18, 18, 18)); dr = ImageDraw.Draw(sh)
        dr.text((6, 5), f"{title}  |  {label(chunk[0][1])}-{label(chunk[-1][1])}", fill=(200, 200, 200), font=HF)
        for k, (f, t) in enumerate(chunk):
            x, y = (k % a.cols) * w, 30 + (k // a.cols) * (h + 24)
            sh.paste(Image.open(f).resize((w, h)), (x, y + 24))
            dr.text((x + 4, y + 2), label(t) if a.mode == "sheet" else f"{t:.2f}s", fill=(255, 225, 0), font=F)
        o = os.path.join(outdir, f"{prefix}_{label(chunk[0][1]).replace(':', 'm')}s.jpg"); sh.save(o, quality=85); outs.append(o)
    return outs


title = os.path.basename(os.path.dirname(os.path.abspath(a.video))) + "/" + os.path.basename(a.video)
if a.mode == "sheet":
    tmp = tempfile.mkdtemp()
    run([FF, "-nostdin", "-v", "error", "-i", a.video, "-vf", f"fps=1/{a.every},scale={a.tile}:-2", "-q:v", "4",
         os.path.join(tmp, "s_%06d.jpg")], check=True)
    files = sorted(glob.glob(os.path.join(tmp, "*.jpg")))
    outs = sheets(files, [i * a.every for i in range(len(files))], os.path.join(base, "sheets"), "sheet", title)
    shutil.rmtree(tmp); print(len(files), "frames ->", len(outs), "sheets in", os.path.join(base, "sheets"))
elif a.mode == "at":
    od = os.path.join(base, "at"); os.makedirs(od, exist_ok=True)
    for it in a.items:
        t = sec(it); o = os.path.join(od, f"at_{label(t).replace(':', 'm')}s.jpg")
        run([FF, "-nostdin", "-v", "error", "-y", "-ss", str(t), "-i", a.video, "-frames:v", "1", "-q:v", "2", o], check=True)
        print(o)
else:
    for it in a.items:
        s0, s1 = [sec(x) for x in it.split("-")]
        od = os.path.join(base, "spans", f"{label(s0).replace(':', 'm')}s-{label(s1).replace(':', 'm')}s")
        fd = os.path.join(od, "frames"); os.makedirs(fd, exist_ok=True)
        run([FF, "-nostdin", "-v", "error", "-y", "-ss", str(s0), "-t", str(s1 - s0), "-i", a.video,
             "-vf", f"fps=1/{a.step},scale=960:-2", "-q:v", "3", os.path.join(fd, "f_%05d.jpg")], check=True)
        files = sorted(glob.glob(os.path.join(fd, "*.jpg"))); times = [s0 + i * a.step for i in range(len(files))]
        for f, t in zip(files, times):
            os.replace(f, os.path.join(fd, f"f_{label(t).replace(':', 'm')}_{t:08.2f}.jpg"))
        files = sorted(glob.glob(os.path.join(fd, "*.jpg")))
        print(it, len(files), "frames;", sheets(files, times, od, "strip", title + " " + it))
