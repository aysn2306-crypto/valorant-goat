"""finish.py: rendered frames + sound -> the film.
python3 finish.py EXR_DIR OUT.mp4 [sound.wav] [step=1] [hits=3.1:.8,6.0:1] [impact=93-94:ink,95-96:paper] [look.glow=1.2 ...]

step=6    only every 6th frame was rendered (a rough film)
hits      second:strength, a short colour fringe on the lens
impact    frames drawn in black and white from the plate `plate####.exr` (scene.py solo=plate): ink = white on black, paper = black on white.
          Two pictures of each is enough. All lines point away from the brightest part of the plate."""
import glob
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import cv2
import numpy as np
from grade import FPS, look, number, read


def options(args):
    o = dict(a.split("=", 1) for a in args if "=" in a)
    hits = [tuple(float(x) for x in h.split(":")) for h in o.get("hits", "").split(",") if h]
    drawn = {}
    for part in filter(None, o.get("impact", "").split(",")):
        span, kind = part.split(":")
        a, _, b = span.partition("-")
        drawn.update({n: kind for n in range(int(a), int(b or a) + 1)})
    return int(o.get("step", 1)), hits, drawn, {k[5:]: float(v) for k, v in o.items() if k.startswith("look.")}


def impact(folder, kind, shape):
    """the plate as ink, with wedges that rush away from its middle"""
    h, w = shape
    x = cv2.resize(read(sorted(glob.glob(folder + "/plate*.exr"))[0]), (1920, round(1920 * h / w)), interpolation=cv2.INTER_CUBIC)
    ink = np.uint8(np.clip(x.max(2), 0, 1) * 255)
    ph, pw = ink.shape
    ys, xs = np.nonzero(ink > 127)
    c = np.array([xs.mean(), ys.mean()]) if len(xs) else np.array([pw / 2, ph / 2])
    r, lines = np.random.default_rng(7 + (kind == "paper")), np.zeros((ph, pw), np.uint8)
    size = 0.16 * pw
    for a in r.uniform(0, 2 * np.pi, 170):
        b = r.uniform(0.0014, 0.008) * (2.6 if r.random() < 0.16 else 1)
        p = [c + size * r.uniform(1.3, 2.6) * np.array([np.cos(a), np.sin(a)])] + [c + pw * 1.1 * np.array([np.cos(a + q), np.sin(a + q)]) for q in (-b, b)]
        cv2.fillPoly(lines, [np.int32(np.array(p) * 8)], 255, cv2.LINE_AA, 3)
    edge = cv2.dilate(ink, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    z = np.maximum(ink, np.where(edge > 127, 0, lines))
    z = np.uint8(238 - z * (238 / 255)) if kind == "paper" else z
    return cv2.merge([cv2.resize(z, (w, h), interpolation=cv2.INTER_AREA)] * 3)


def one(file, folder, step, hits, drawn, change, first=0):
    n = number(file)
    o = "%s/%05d.jpg" % (folder + "/jpg", (n - first) // step)
    x, t = read(file), n / FPS
    if n in drawn:
        return cv2.imwrite(o, impact(folder, drawn[n], x.shape[:2]), [1, 96])
    split = max([s * x.shape[1] / 330 * (1 - (t - a) / 0.4) ** 1.5 for a, s in hits if 0 <= t - a < 0.4] or [0])
    return cv2.imwrite(o, look(x, n, split=split, **change), [1, 96])


if __name__ == "__main__":
    plain = [a for a in sys.argv[1:] if "=" not in a]
    folder, film, sound = plain[0], plain[1], (plain[2] if len(plain) > 2 else None)
    step, hits, drawn, change = options(sys.argv[1:])
    files = [f for f in sorted(glob.glob(folder + "/f*.exr")) if number(f) % step == 0]
    if not files:
        sys.exit("no frames in " + folder)
    first = number(files[0])  # a film may start later than frame 0
    want = range(first, number(files[-1]) + 1, step)
    gone = sorted(set(want) - {number(f) for f in files})
    if gone:
        sys.exit("frames missing: %s" % gone[:30])
    os.makedirs(folder + "/jpg", exist_ok=True)
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(min(8, os.cpu_count() or 2)) as ex:
        list(ex.map(partial(one, folder=folder, step=step, hits=hits, drawn=drawn, change=change, first=first), files, chunksize=8))
    w = cv2.imread(folder + "/jpg/00000.jpg").shape[1]
    h = round(w * 9 / 16 / 2) * 2
    a = ["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS / step), "-i", folder + "/jpg/%05d.jpg"]
    a += ["-i", sound] if sound else []
    a += ["-frames:v", str(len(files)), "-vf", f"pad={w}:{h}:0:(oh-ih)/2:black,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "16"]
    a += ["-c:a", "aac", "-b:a", "256k", "-shortest"] if sound else []
    subprocess.run(a + ["-movflags", "+faststart", film], check=True)
    print(film, len(files), "frames")
