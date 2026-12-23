#!/usr/bin/env python3
"""Cheap-look check: what bar_check.py can't see. Works on any finished render, no timeline needed.

bar_check.py asks if the frame is full. A draft can pass it and still look cheap: a copy of the last video, graphs cut before they
finish, clips cut in the middle of a word. This looks for those (Valorant draft 2 passed bar_check with 0 FAIL, 23 Dec 2026):
  C1 a graphic is still moving when the cut comes (needs a hold of about 0.7 s after it finishes)
  C2 a graphic title that an earlier video already used (--past)
  C3 the same graphic title in two places more than 15 s apart
  C4 three or more "+25%" style figures on one frame: show the players on a graph with the average line instead
  LISTEN lines are places to play, not faults (a finished video has them too: about one a minute in a clip-heavy one):
  A1 dead silence at a picture cut, then full volume: the music is cut off and a clip bursts in
  A2 sound that stops dead at a picture cut: usually a clip cut in the middle of a word or a shout
A FAIL blocks the draft. A WARN is a time to look at: fix it, or write the reason beside it.
Things only an eye can judge are printed at the end as a list to tick.

Usage:
  python3 -I cheap_look.py draft.mp4 --out qa/cheap --past league-titles.json psych-titles.json
  python3 -I cheap_look.py last-video.mp4 --out qa/x --save-titles league-titles.json      (make the list for a published video)
Needs ffmpeg, numpy, scipy; titles also need rapidocr-onnxruntime (C2 to C4 become a WARN without it).
"""
import argparse, difflib, json, os, re, subprocess, sys
from multiprocessing import Pool
import numpy as np

W, H, FPS, SR = 192, 108, 10, 48000
BANDS = [(200, 600), (600, 1500), (1500, 3500), (3500, 7000), (7000, 11000)]
BY_EYE = """By eye, on the frames, before ay sees it:
[ ] Next to the last two videos: no shared scene, layout, look or script line (C2 only reads titles)
[ ] No panel or box that slides in to repeat what the voice says
[ ] Bars start at zero, or the axis break is drawn. A small gap isn't made to look big
[ ] A climb or a zoom to a player only when that player is far ahead
[ ] Team names come with their logo. A category has its own icon, not a random player's face
[ ] Two things side by side are being compared by the line
[ ] The answer isn't shown before the reveal, on any graph
[ ] Nobody the fans love gets a number that looks like an insult (0.5 of a trophy)"""


def tc(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def run(*cmd):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", *cmd], capture_output=True)


def picture(video):
    """Small grey frames and the cut times, from one decode."""
    graph = (f"[0:v]split[p][q];[p]fps={FPS},scale={W}:{H},format=gray[o];"
             "[q]scale=320:-1,select='gt(scene,0.25)',showinfo,nullsink")
    r = run("-i", video, "-filter_complex", graph, "-map", "[o]", "-an", "-f", "rawvideo", "-")
    a = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W)
    return a, [float(x) for x in re.findall(r"pts_time:\s*([0-9.]+)", r.stderr.decode())]


def graphics(a, cuts):
    """Scenes that are drawn, not filmed: a flat ground and long still stretches."""
    ch = (np.abs(a[1:].astype(np.int16) - a[:-1]) > 12).mean((1, 2))
    edge = [0.0] + cuts + [len(a) / FPS]
    for x, y in zip(edge, edge[1:]):
        i, j = int(x * FPS) + 2, int(y * FPS) - 2
        if y - x < 1.2 or j - i < 4:
            continue
        mid = np.median(a[i:j], axis=0)
        flat = (np.abs(mid - np.median(mid)) < 20).mean()
        if flat > .6 and np.median(ch[i:j]) < .004:
            yield x, y, i, ch[i:j]


def check_motion(a, cuts, add):
    """C1: the graphic starts a move, then the picture cuts to something else before the move is done."""
    n = 0
    for x, y, i, ch in graphics(a, cuts):
        n += 1
        moving = ch > .0015
        if len(ch) < 10 or not moving[-2:].any() or ch[-5:].max() > .4 or moving[-3 * FPS:].mean() > .45:
            continue                 # still at the end, a cut the detector missed, or a loop or footage that never stops
        k = int(y * FPS)
        new = (np.abs(a[min(k + 4, len(a) - 1)].astype(np.int16) - a[k - 2]) > 12).mean()
        if new > .45:                # under that it is the same graphic going on
            add("FAIL", "C1", f"{tc(y)} cuts away while the graphic is still moving")
    return n


def check_sound(video, cuts, add):
    def at_cut(t):
        return any(-.3 < c - t < 1.5 for c in cuts)

    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    from scipy.signal import stft
    raw = run("-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-").stdout
    x = np.frombuffer(raw, np.float32)
    if not len(x):
        return add("WARN", "A1", "no sound in this file")
    end = len(x) / SR
    h = SR // 100
    lv = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-6)
    holes, i = [], 0
    while i < len(lv):
        j = i
        while j < len(lv) and lv[j] < -65:
            j += 1
        if j - i >= 8 and i > 100 and j + 20 < len(lv) and lv[j:j + 20].mean() > -25 and at_cut(j / 100):
            holes.append(i / 100)
            add("LISTEN", "A1", f"{tc(i / 100)} {(j - i) * 10} ms of dead silence, then full volume")
        i = max(j, i + 1)
    f, _, Z = stft(x, SR, nperseg=1024, noverlap=544, boundary=None)
    P, dt = np.abs(Z) ** 2, 480 / SR
    B = np.stack([10 * np.log10(uniform_filter1d(P[(f >= lo) & (f < hi)].mean(0), 3) + 1e-12) for lo, hi in BANDS])
    w, last = int(1.2 / dt), -9.0
    past = minimum_filter1d(B, w, axis=1, origin=w // 2 - 1)
    for i in range(w, B.shape[1] - 12):
        fall = past[:, i - 1] - B[:, i + 2:i + 6].max(1)
        t = i * dt
        if (fall > 5).sum() >= 4 and B[:, i - 12:i].mean() > -75 and t - last > .6 and t < end - 1.5 and at_cut(t):
            last = t
            if not any(abs(t - q) < .3 for q in holes):
                add("LISTEN", "A2", f"{tc(t)} the sound stops dead: is a clip cut in the middle of a word?")


def norm(t):
    return re.sub(r"[^A-Z0-9 ]", "", t.upper()).strip()


def ocr_start():
    global OCR
    from rapidocr_onnxruntime import RapidOCR
    OCR = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1)


def ocr_frame(job):
    video, t = job
    raw = run("-v", "error", "-threads", "1", "-ss", str(t), "-i", video, "-frames:v", "1", "-vf", "scale=640:360,format=bgr24", "-f", "rawvideo", "-").stdout
    if len(raw) != 640 * 360 * 3:
        return t, []
    r, _ = OCR(np.frombuffer(raw, np.uint8).reshape(360, 640, 3), use_cls=False)
    return t, [(s, min(p[1] for p in b), max(p[1] for p in b) - min(p[1] for p in b)) for b, s, c in r or [] if float(c) > .7]


def read_text(video, a, cuts):
    """Text on drawn frames: one before each cut and one every 8 s. [(second, [(text, top, height)])] at 640x360."""
    import rapidocr_onnxruntime  # noqa: F401  (missing: the caller warns)
    times = sorted({round(float(t), 1) for x, y, *_ in graphics(a, cuts) for t in [*np.arange(x + 4, y - 3, 8), max(x + .6, y - .5)]})
    with Pool(max(1, os.cpu_count() or 1), ocr_start) as pool:
        return pool.map(ocr_frame, [(video, t) for t in times], chunksize=2)


def titles(text):
    return [[t, norm(s)] for t, rows in text for s, top, h in rows if top < 90 and h >= 13 and len(re.sub("[^A-Z]", "", norm(s))) >= 10]


def check_text(text, past, add):
    tt, seen = titles(text), {}
    for t, s in tt:
        seen.setdefault(next((k for k in seen if difflib.SequenceMatcher(None, k.replace(' ', ''), s.replace(' ', '')).ratio() > .88), s), []).append(t)
    for s, ts in seen.items():
        for name, old in past.items():
            m = max(old, key=lambda o: difflib.SequenceMatcher(None, o[1].replace(' ', ''), s.replace(' ', '')).ratio(), default=None)
            if m and difflib.SequenceMatcher(None, m[1].replace(' ', ''), s.replace(' ', '')).ratio() > .8:
                add("FAIL", "C2", f"{tc(ts[0])} \"{s}\" was in {name} at {tc(m[0])} (\"{m[1]}\")")
        if any(b - q > 15 for q, b in zip(ts, ts[1:])):
            add("WARN", "C3", f"\"{s}\" comes back: {', '.join(tc(t) for t in ts)}")
    pct = [t for t, rows in text if sum(len(re.findall(r"[+\-]\s?\d+(?:\.\d+)?%", s)) for s, *_ in rows) >= 3]
    if pct:
        add("WARN", "C4", f"cards of +% figures at {', '.join(tc(t) for t in pct)}: a graph with the average line shows it better")
    return tt


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--past", nargs="*", default=[], help="title lists of published videos, made with --save-titles")
    ap.add_argument("--save-titles", help="write this video's titles here")
    ap.add_argument("--no-ocr", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = []

    def add(level, code, msg):
        rows.append((level, code, msg))

    pic, cuts = picture(a.video)
    if not len(pic):
        sys.exit("no frames")
    n = check_motion(pic, cuts, add)
    check_sound(a.video, cuts, add)
    if a.no_ocr:
        add("WARN", "C2", "titles not read (--no-ocr)")
    else:
        try:
            past = {os.path.splitext(os.path.basename(p))[0]: json.load(open(p)) for p in a.past}
            tt = check_text(read_text(a.video, pic, cuts), past, add)
            if a.save_titles:
                json.dump(tt, open(a.save_titles, "w"), indent=0)
            elif not past:
                add("WARN", "C2", "no --past title lists given, so sameness with earlier videos was not checked")
        except ImportError:
            add("WARN", "C2", "rapidocr-onnxruntime is missing: titles not read")
    count = {k: sum(r[0] == k for r in rows) for k in ("FAIL", "WARN", "LISTEN")}
    body = "\n".join(" ".join(r) for r in sorted(rows, key=lambda r: (list(count).index(r[0]), r[1])))
    head = f"{os.path.basename(a.video)}: {len(cuts)} cuts, {n} drawn scenes. {count['FAIL']} FAIL, {count['WARN']} WARN, {count['LISTEN']} to listen to."
    with open(os.path.join(a.out, "CHEAP-LOOK.md"), "w") as fh:
        fh.write(f"# Cheap-look check\n\n{head}\n\n```\n{body}\n```\n\n{BY_EYE}\n")
    print(head, body, BY_EYE, sep="\n")
    sys.exit(1 if count["FAIL"] else 0)


if __name__ == "__main__":
    main()
