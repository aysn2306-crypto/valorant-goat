"""study_refs.py: reads the films a person gave as references, before anything is built.
python3 study_refs.py OUT_DIR film1.mp4 film2.mp4 ... [step=0.5]

For each film: <name>_sheet.jpg, a still every `step` seconds with its second on it (open it and LOOK), and in STUDY-NUMBERS.md
its shots (length, how dark, how much colour, movement), the two main colours with their share, holds and flashes. The numbers are for
comparing your own film with theirs later: run the same script on your rough film and put the tables side by side.
A close look at one moment: python3 study_refs.py OUT_DIR film.mp4 step=0.04 from=12.2 to=13.4
The sheets are other people's work: private folder, never in a repo or on a public page."""
import os
import subprocess
import sys

import cv2
import numpy as np

W, H = 160, 90
NAMES = ("red", "orange", "yellow", "green", "teal", "blue", "violet", "pink")


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate,width,height", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout.strip().split(",")
    a, b = r[2].split("/")
    return int(r[0]), int(r[1]), float(a) / float(b)


def frames(f, w, h, fps=None, start=None, stop=None):
    a = ["ffmpeg", "-v", "error"] + (["-ss", str(start)] if start is not None else []) + (["-to", str(stop)] if stop is not None else []) + ["-i", f]
    a += ["-vf", (f"fps={fps}," if fps else "") + f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.uint8).reshape(-1, h, w, 3)


def sheet(f, out, step, start, stop):
    w, h, _ = probe(f)
    tw = 480 if w >= h else 270
    v = frames(f, tw, round(tw * h / w / 2) * 2, 1 / step, start, stop)
    pics = []
    for i, x in enumerate(v):
        x = x.copy()
        s = "%.2f" % ((start or 0) + i * step)
        cv2.putText(x, s, (6, 20), 0, 0.6, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(x, s, (6, 20), 0, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        pics.append(x)
    cols, per = (4, 24) if w >= h else (7, 21)  # a sheet that is too big gets shrunk when it is looked at
    made = []
    for k in range(0, len(pics), per):
        p = pics[k : k + per]
        p += [np.zeros_like(p[0])] * (-len(p) % cols)
        made.append(f"{out}_sheet{k // per + 1:02d}.jpg")
        cv2.imwrite(made[-1], np.vstack([np.hstack(p[i : i + cols]) for i in range(0, len(p), cols)]), [1, 88])
    return made


def shots(v):
    y = (v.astype(np.int16) @ np.array([18, 183, 54])) // 256
    diff = np.r_[0, np.abs(np.diff(y, axis=0)).mean((1, 2))]
    hist = np.stack([np.concatenate([np.histogram(x[..., c], 16, (0, 256))[0] for c in range(3)]) for x in v]) / (W * H * 3)
    jump = np.r_[0, np.abs(np.diff(hist, axis=0)).sum(1) / 2]
    cuts = []
    for i in range(2, len(v)):
        usual = np.median(diff[max(0, i - 6) : i + 7])
        big = diff[i] > max(6, min(14, 0.35 * y[i - 1 : i + 1].mean())) and diff[i] > 2.6 * usual
        new = jump[i] > 0.22 or (jump[i] > 0.1 and diff[i] > 8 * usual)  # other colours, or in a dark film: other places
        if big and new and (not cuts or i - cuts[-1] > 3):
            cuts.append(i)
    return cuts, diff, y


def colours(v):
    x = cv2.cvtColor(v[:: max(1, len(v) // 60)].reshape(-1, W, 3), cv2.COLOR_BGR2HSV).reshape(-1, 3)
    k = (x[:, 1] > 70) & (x[:, 2] > 40)
    if k.mean() < 0.01:
        return "nearly none"
    edges = np.array([8, 20, 34, 80, 100, 130, 155, 172])  # hue 0..180
    n = np.bincount(np.searchsorted(edges, x[k, 0], side="left") % 8, minlength=8) / k.sum()
    top = np.argsort(-n)[:2]
    return ", ".join(f"{NAMES[i]} {n[i]:.0%}" for i in top if n[i] > 0.04) + f" of the coloured part ({k.mean():.0%} of the picture)"


def flashes(y, fps):
    """big light changes there and back in any second (a tenth of full light on a quarter of the picture)"""
    lum = (y / 255.0) ** 2.2
    move = np.diff(lum, axis=0)
    big = [np.sign(m[np.abs(m) > 0.1].sum()) if (np.abs(m) > 0.1).mean() > 0.25 else 0 for m in move]
    turns, last = [], 0
    for i, b in enumerate(big):
        if b and b != last:
            turns.append(i / fps)
            last = b
    return max([sum(a <= q < a + 1 for q in turns) / 2 for a in turns] or [0])


def table(f):
    fps = probe(f)[2]
    v = frames(f, W, H)
    cuts, diff, y = shots(v)
    b = [0, *cuts, len(v)]
    L = [(e - s) / fps for s, e in zip(b, b[1:])]
    o = [f"## {os.path.basename(f)}", f"{len(v) / fps:.1f} s, {len(L)} shots, middle length {np.median(L):.1f} s, longest {max(L):.1f} s. Dark (under 40 of 255): {np.mean(y < 40):.0%} of the picture. Colour: {colours(v)}. Most flashes in a second: {flashes(y, fps):.1f}.", "", "| from | length | light | dark | movement | colour |", "|---|---|---|---|---|---|"]
    for s, e in zip(b, b[1:]):
        o.append(f"| {s / fps:.2f} | {(e - s) / fps:.2f} | {y[s:e].mean():.0f} | {np.mean(y[s:e] < 40):.0%} | {diff[s + 1 : e].mean() if e - s > 1 else 0:.1f} | {colours(v[s:e])} |")
    still, run = [], 0
    for i, d in enumerate([*diff[1:], 99]):
        if d < 0.6:
            run += 1
        else:
            if run >= 0.1 * fps:
                still.append(f"{(i - run) / fps:.2f} for {run / fps:.2f} s")
            run = 0
    return "\n".join(o + ["", "Nothing moves at: " + (", ".join(still) or "never"), ""])


if __name__ == "__main__":
    o = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a and not os.path.exists(a))
    names = [a for a in sys.argv[1:] if os.path.exists(a) or "=" not in a]
    folder, films = names[0], names[1:]
    os.makedirs(folder, exist_ok=True)
    start, stop = [float(o[k]) if k in o else None for k in ("from", "to")]
    for film in films:
        name = os.path.splitext(os.path.basename(film))[0].replace(" ", "_") + (f"_{start:g}s" if start is not None else "")
        print("\n".join(sheet(film, os.path.join(folder, name), float(o.get("step", 0.5)), start, stop)))
        if start is None:
            text = table(film)
            print(text)
            with open(os.path.join(folder, "STUDY-NUMBERS.md"), "a") as h:
                h.write(text + "\n")
