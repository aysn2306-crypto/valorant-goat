#!/usr/bin/env python3
"""Turn a hard cut into a real page turn: the old picture curls over like paper and shows the new one. Needs numpy, opencv, ffmpeg.

  page_turn.py in.mp4 out.mp4 --cuts 2.9,3.8,6.1

Sound is copied unchanged. The page sweeps across the middle on the frame after the cut: put the paper sound's loudest instant there
(printed as "sound at"). One turn is 14 frames at 30 fps and starts 5 frames before the cut. For a change of place or time, not for every cut."""
import argparse, collections, json, subprocess
import cv2
import numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("inp")
ap.add_argument("out")
ap.add_argument("--cuts", required=True, help="seconds of the hard cuts, comma separated")
ap.add_argument("--blur", type=int, default=12, help="pictures mixed per frame for motion blur; 3 for a quick look")
ap.add_argument("--crf", default="14")
a = ap.parse_args()
st = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                                "-of", "json", a.inp], capture_output=True, check=True, text=True).stdout)["streams"][0]
W, H = st["width"], st["height"]
num, den = map(int, st["r_frame_rate"].split("/"))
FPS = num / den
K = H / 540
TURN, LEAD = round(14 * FPS / 30), round(5 * FPS / 30)
CUTS = [round(float(c) * FPS) for c in a.cuts.split(",")]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
paper = np.random.default_rng(3).normal(0, 1, (270, round(270 * W / H))).astype(np.float32)
paper = cv2.resize(cv2.GaussianBlur(paper, (0, 0), 1.2), (W, H))[..., None] * 6
SHEET = np.array([226, 231, 232], np.float32)


def turn(old, new, soft, p):
    e = p * p * (3 - 2 * p)
    an = np.radians(-38 * (1 - e) ** 1.3)                      # lifts from the bottom left, straightens as it goes
    dx, dy = np.cos(an), np.sin(an)
    R = (35 + 75 * np.sin(np.pi * min(p * 1.1, 1))) * K        # how round the curl is
    x = xx * dx + (yy - H) * dy                                # distance along the turn
    s = -20 * K + e * (W * dx + H * abs(dy) + R * 1.2 + 30 * K)
    under = np.clip(1 - np.clip(s - x, 0, None) / (R * 1.6), 0, 1) ** 2 * .55
    out = new.astype(np.float32) * (1 - under * (x < s))[..., None]
    front, curl = x >= s, (x >= s) & (x < s + R)
    cast = np.exp(-np.clip(x - (s + R), 0, None) / (R * .5)) * .5
    out = np.where((x >= s + R)[..., None], old.astype(np.float32) * (1 - cast)[..., None], out)
    q = np.clip((x - s) / R, 0, 1)
    th = np.arcsin(q)

    def look(u):                                               # the page's own point u along the turn
        mx, my = (xx - (x - u) * dx).astype(np.float32), (yy - (x - u) * dy).astype(np.float32)
        return mx, my, (mx >= 0) & (mx < W) & (my >= 0) & (my < H)
    mx, my, ok = look(s - R * th)
    out = np.where((curl & ok)[..., None], cv2.remap(old, mx, my, cv2.INTER_LINEAR) * (1 - .55 * q ** 2)[..., None], out)
    for where, u, light in ((curl, s - R * (np.pi - th), .52 + .48 * np.sqrt(np.clip(1 - q ** 2, 0, 1))),
                            (front, s - R * np.pi - (x - s), np.clip(.93 + .07 * np.cos((x - s) / R), 0, 1))):
        mx, my, ok = look(u)
        back = ((SHEET + paper) * .88 + cv2.remap(soft, mx, my, cv2.INTER_LINEAR) * .12) * light[..., None]
        out = np.where((where & ok)[..., None], back, out)
    return np.clip(out, 0, 255)


src = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-map", "0:v:0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
dst = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", st["r_frame_rate"], "-i", "-",
                        "-i", a.inp, "-map", "0:v", "-map", "1:a?", "-c:a", "copy", "-c:v", "libx264", "-crf", a.crf, "-preset", "fast",
                        "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)


def read():
    b = src.stdout.read(W * H * 3)
    return np.frombuffer(b, np.uint8).reshape(H, W, 3) if len(b) == W * H * 3 else None


ahead, f, last = collections.deque(), 0, {}
while True:
    while len(ahead) <= LEAD:
        x = read()
        if x is None:
            break
        ahead.append(x)
    if not ahead:
        break
    im = ahead[0]
    for c in CUTS:
        if f == c - 1:
            last[c] = im                                       # the old picture stays on the page after the cut
        i = f - (c - LEAD)
        if 0 <= i < TURN and (f >= c or len(ahead) > c - f) and (f < c or c in last):
            old, new = (im, ahead[c - f]) if f < c else (last[c], im)
            soft = cv2.GaussianBlur(old, (0, 0), 4 * K)
            im = np.mean([turn(old, new, soft, min((i + k) / TURN, 1)) for k in np.linspace(0, .55, a.blur)], 0).astype(np.uint8)
    dst.stdin.write(im.tobytes())
    ahead.popleft()
    f += 1
dst.stdin.close()
if dst.wait() or src.wait():
    raise SystemExit("ffmpeg failed")
late = [c for c in CUTS if c >= f or c < 1]
print(f"{f} frames;", ", ".join(f"cut {c / FPS:.2f} s, sound at {(c + 1.5 * FPS / 30) / FPS:.2f} s" for c in CUTS if c not in late))
if late:
    raise SystemExit(f"cuts outside the video: {[round(c / FPS, 2) for c in late]}")
