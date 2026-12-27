"""grade.py: from Blender's linear EXR to a finished picture: glow, soft roll-off, lens, contrast, corners, grain.
python3 grade.py DIR SHEET.jpg [columns] [seconds,seconds]   = a sheet of the rendered frames, each with its second on it

Why the glow is here and not in Blender: it can be changed without rendering again, and it stays WIDE and WEAK in four sizes.
One strong blur is what makes a render look like a game menu."""
import glob
import re
import sys

import cv2
import numpy as np
import OpenEXR

FPS = 30
# one place for the look of the whole film. Change numbers here, keep one version per film
LOOK = dict(glow=1.0, start=0.75, white=(0.90, 0.97, 1.0), contrast=0.10, corners=0.24, grain=1.8, tint=(1.0, 1.0, 1.0), exposure=1.0)


def read(file):
    c = OpenEXR.File(file).channels()
    k = [q for q in c if q.startswith("RGB")]
    return (c[k[0]].pixels[..., 2::-1] if k else np.stack([c[q].pixels for q in "BGR"], -1)).astype(np.float32)


def look(x, frame=0, split=0, **change):
    """x: linear BGR. split: colour fringe in pixels, for a hit only"""
    p = {**LOOK, **change}
    h, w = x.shape[:2]
    k = h / 800.0
    x = np.clip(np.nan_to_num(x[..., :3]), 0, 60) * p["exposure"]
    # glow: only what is bright, capped, in four sizes
    b = np.minimum(x * np.clip((x.max(2, keepdims=True) - p["start"]) / 0.6, 0, 1), 14.0)
    s = cv2.resize(b, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    q = cv2.resize(s, (w // 8, h // 8), interpolation=cv2.INTER_AREA)
    wide = sum(cv2.GaussianBlur(q, (0, 0), max(low, size * k)) * power for size, power, low in ((2.6, 0.055, 0.5), (9, 0.036, 0.6), (26, 0.024, 0.8)))
    x = x + p["glow"] * (cv2.resize(cv2.GaussianBlur(s, (0, 0), 2.2 * k) * 0.08, (w, h)) + cv2.resize(wide, (w, h), interpolation=cv2.INTER_CUBIC))
    if split >= 1:
        x[..., 2], x[..., 0] = np.roll(x[..., 2], int(split), 1), np.roll(x[..., 0], -int(split), 1)
    # very bright colours go toward white; straight up to .62, then it rolls off instead of clipping
    m = x.max(2, keepdims=True)
    d = np.clip((m - 2.2) / 14, 0, 1) * 0.6
    x = (x * (1 - d) + m * d * np.array(p["white"], np.float32)) * np.array(p["tint"][::-1], np.float32)
    a = 0.62
    x = np.where(x < a, x, a + (1 - a) * (1 - np.exp(-(x - a) / (1 - a) * 0.62)))
    y = np.clip(np.where(x < 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - 0.055), 0, 1)
    y = y + p["contrast"] * (y * y * (3 - 2 * y) - y)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    y = y * (1 - p["corners"] * np.clip(np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2) * 0.8) - 0.6, 0, 1)[..., None] ** 1.3) * 255
    g = np.random.default_rng(frame).normal(0, p["grain"], (h // 2, w // 2)).astype(np.float32)
    return np.clip(y + cv2.resize(g, (w, h))[..., None], 0, 255).astype(np.uint8)


def number(file):
    return int(re.search(r"(\d+)\.\w+$", file)[1])


if __name__ == "__main__":
    files = sorted(glob.glob(sys.argv[1] + "/f*.exr"))
    cols = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    if len(sys.argv) > 4:
        want = {round(float(t) * FPS) for t in sys.argv[4].split(",")}
        files = [f for f in files if number(f) in want]
    if not files:
        sys.exit("no frames there")
    pics = []
    for f in files:
        y = look(read(f), number(f))
        cv2.putText(y, "%.2f" % (number(f) / FPS), (8, 22), 0, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        pics.append(y)
    pics += [np.zeros_like(pics[0])] * (-len(pics) % cols)
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(pics[i : i + cols]) for i in range(0, len(pics), cols)]), [1, 90])
