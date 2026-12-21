"""Conform stabilized replay to live event time, then repeat with a four-frame hold."""

import subprocess
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from marks import events, replay

source, out = map(Path, sys.argv[1:3])
cv.setNumThreads(1)
names = ["CATCH", "DIP", "SET", "LIFT", "RELEASE", "LAND", "HANDS DOWN"]
gold = "#ffc35c"
navy = "#091329"
fonts = [ImageFont.truetype("DejaVuSans-Bold.ttf", s) for s in [13, 15, 16]]


def pair(n, f):
    cut = cuts[n]
    i = cut["map"][f]
    real = cut["original"][i]
    anim = cv.imread(str(out / "frames" / n / f"{f:04d}.png"))
    return np.hstack([real, anim])


def prepare(n, rows):
    cap = cv.VideoCapture(str(next(source.glob(n + "*.mp4"))))
    cx, cy = (734, 632) if n == "A1" else (1504, 601)

    def clock(f):
        if n == "A1":
            return f
        if f < 267:
            return f - 129
        if f > 332:
            return f - 133
        return int(round(np.interp(f, list(events.values()), replay)))

    frames = {f: clock(f) for f in rows}
    hom = np.load(out / "calibration" / (n + ".npz"))
    translate = np.array([[1, 0, 232 - cx], [0, 1, 261 - cy], [0, 0, 1]])
    imgs = {}
    first = min(frames.values())
    cap.set(1, first)
    for i in range(first, max(frames.values()) + 1):
        ok, img = cap.read()
        if not ok:
            raise RuntimeError(f"Missing {n} frame {i}")
        imgs[i] = cv.warpPerspective(
            img, translate @ np.linalg.inv(hom[str(i)]), (464, 522), flags=cv.INTER_CUBIC
        )
    cap.release()
    return dict(map=frames, original=imgs)


def frame(n, f, slow):
    left = "A1    LIVE TV" if n == "A1" else "A4    REPLAY  /  RETIMED"
    b = pair(n, f)
    page = Image.new("RGB", (960, 540), navy)
    for j, x in enumerate([10, 486]):
        pic = Image.fromarray(b[:, 464 * j : 464 * (j + 1), ::-1])
        page.paste(pic.resize((440, 495), Image.Resampling.LANCZOS), (x + 12, 39))
    d = ImageDraw.Draw(page)
    d.rectangle((0, 0, 960, 38), fill=navy)
    d.rectangle((10, 12, 13, 26), fill=gold)

    def label(x, y, s, sz=1, color="#f1f6ff", anchor="lm"):
        d.text((x, y), s, font=fonts[sz], fill=color, anchor=anchor)

    label(23, 19, left)
    label(321, 19, "F  %04d" % cuts[n]["map"][f], 1, gold, "rm")
    label(568, 19, "BLENDER    /    F  %04d" % f)
    label(943, 19, "0.25×" if slow else "1.00×", 2, gold, "rm")
    key = max([i for i, u in enumerate(events.values()) if f >= u], default=-1)
    badge = names[key] if key >= 0 else "APPROACH"
    if 303 <= f < 326:
        badge = "FOLLOW"
    d.rounded_rectangle((360, 6, 530, 32), 4, fill=gold)
    label(445, 19, badge, 0, navy, "mm")
    d.rectangle((10, 535, 10 + int(939 * (f - 255) / 84), 538), fill=gold)
    for u in events.values():
        x = 10 + int(939 * (u - 255) / 84)
        d.line((x, 534, x, 539), fill="white", width=2)
    return page


def encode(n):
    fname = "curry_three_sbs" + ("_A4" if n == "A4" else "") + ".mp4"
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "960x540",
        "-r",
        "60",
        "-i",
        "-",
        "-vf",
        "scale=1920:1080:flags=lanczos",
        "-c:v",
        "libx264",
        "-crf",
        "15",
        "-preset",
        "veryfast",
        "-threads",
        "2",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out / fname),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as writer:
        for count in [1, 4]:
            for f in range(255, 340):
                data = frame(n, f, count == 4).tobytes()
                for j in range(count):
                    writer.stdin.write(data)
        writer.stdin.close()
        if writer.wait():
            raise RuntimeError(fname)
    print(fname, "425 frames")


cuts = {}
for n in ["A1", "A4"]:
    cuts[n] = prepare(n, range(255, 340))
    if len(sys.argv) > 3:
        tiles = [frame(n, f, False).resize((480, 270)) for f in sorted([*events.values(), 309])]
        page = Image.new("RGB", (960, 1080), navy)
        for j, v in enumerate(tiles):
            page.paste(v, (480 * (j % 2), 270 * (j // 2)))
        page.save(out / (n + "-review.jpg"), quality=94)
    else:
        encode(n)
