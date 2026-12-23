#!/usr/bin/env python3
"""Bar check: is a draft at the channel's bar? Works on any video file, no timeline needed.

Measures a render (or a folder of frames) against the numbers of the channel's last published video (the floor,
ay-video-rules checklist step 12) and FAILs the things that made a first draft read as "a slideshow":
  E1 near-empty screens: a frame with almost nothing on it (title alone, blank card) for more than 3 s in a row
  E2 how much of the frame is used: median share of the frame with something on it, vs the floor
  P1 picture share: share of frames filled edge to edge with a picture (footage, photos, a page), vs the floor
  M1 long holds: the longest run with nothing moving (WARN only: a held graph is fine while the voice explains it)
  X1 placeholder text on screen (TODO, TBD, lorem, XX, [DATA) read by OCR
  X2 text size: OCR line height at 1080p (rule: labels 28 px or more). With --timeline and --media-root, words that are
     already in the footage itself (a game's HUD, a jersey) are left out: each line read on a clip is compared with the
     same spot of the source file, and only a match is dropped. Our own words over a clip still count.
  N1 the ending: the last 10 s empty or black
It also writes bar-sheet.jpg: the draft every N seconds on the left, the floor video's frames on the right.

Usage:
  python3 -I bar_check.py draft.mp4 --out /tmp/bar [--floor-frames DIR] [--every 10]
  python3 -I bar_check.py draft.mp4 --out /tmp/bar --timeline out/timeline.json --media-root public
  python3 -I bar_check.py --frames DIR --fps-step 4 --out /tmp/bar      (frames already pulled, one per 4 s)
Exit code 1 on any FAIL. Needs ffmpeg, numpy, Pillow; X1/X2 need rapidocr-onnxruntime (skipped with a WARN without).

Floor numbers (League GOAT final, measured 14 Dec 2026 on 253 frames every 4 s, 960x540): median used share 0.116,
picture share 12%, near-empty 2%, OCR median line height 38 px at 1080p (15% of lines under 28 px).
"""
import argparse, glob, json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw

FLOOR = {"used": 0.116, "picture": 0.12, "empty": 0.02, "text_h": 38}
PLACEHOLDER = re.compile(r"\b(todo|tbd|lorem|placeholder|xx+)\b|\[data", re.I)
# Not "something": it is a real Valorant pro (Paper Rex). Names are checked on vlr.gg / Liquipedia, never guessed.


def pull(video, step, outdir):
    subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps=1/{step},scale=960:-2",
                    os.path.join(outdir, "f%05d.jpg")], check=True)
    return sorted(glob.glob(os.path.join(outdir, "f*.jpg")))


def used_share(path):
    g = np.asarray(Image.open(path).convert("L").resize((240, 135)), dtype=np.float32)
    return float((np.abs(g - np.median(g)) > 25).mean()), g


class Footage:
    """Tells a line of text that is part of the source clip from one we drew over it."""

    def __init__(self, timeline, media_root):
        t = json.load(open(timeline))
        self.fps, self.root = t.get("fps", 30), media_root
        self.segs = [s for s in t["segs"] if (s.get("visual") or {}).get("type") == "video"]
        missing = sorted({s["visual"]["src"] for s in self.segs if not os.path.exists(self.path(s))})
        if missing:
            sys.exit("footage not found under --media-root: " + ", ".join(missing[:5]))

    def path(self, seg):
        return os.path.join(self.root, seg["visual"]["src"])

    def source(self, t, size):
        """grey source frames around second t of the draft, or [] when no clip is on screen"""
        seg = next((s for s in self.segs if s["from"] <= t * self.fps < s["from"] + s["dur"]), None)
        if not seg:
            return []
        at = seg["visual"].get("start", 0) + (t - seg["from"] / self.fps) * seg["visual"].get("rate", 1)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, at - 0.2):.3f}", "-i", self.path(seg), "-t", "0.4", "-an", "-vf",
                              f"fps=15,scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase,crop={size[0]}:{size[1]}",
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
        return list(np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0]))

    @staticmethod
    def same(frame, sources, box, floor=0.8):
        """is what sits in the box the same picture in the source? (correlation, so a colour grade doesn't matter)"""
        xs, ys = [p[0] for p in box], [p[1] for p in box]
        cut = np.s_[max(0, int(min(ys)) - 1):int(max(ys)) + 2, max(0, int(min(xs)) - 1):int(max(xs)) + 2]
        a = frame[cut].astype(np.float32); a -= a.mean()
        for s in sources:
            b = s[cut].astype(np.float32); b -= b.mean()
            if (a * b).sum() > floor * np.sqrt((a * a).sum() * (b * b).sum()):
                return True
        return False


def tc(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?")
    ap.add_argument("--frames", help="folder of frames instead of a video")
    ap.add_argument("--fps-step", type=float, default=1.0, help="seconds between frames (video: pull rate)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--floor-frames", help="folder of the floor video's frames for the side-by-side sheet")
    ap.add_argument("--every", type=int, default=10, help="sheet: one draft frame every N seconds")
    ap.add_argument("--ocr-every", type=int, default=5, help="OCR one frame every N seconds")
    ap.add_argument("--timeline", help="the draft's timeline.json (the one qa_gate.py reads): leaves footage's own words out of X2")
    ap.add_argument("--media-root", help="folder the timeline's clip paths start from")
    a = ap.parse_args()
    if bool(a.timeline) != bool(a.media_root) or (a.timeline and a.frames):
        ap.error("--timeline and --media-root go together, with a video")
    footage = Footage(a.timeline, a.media_root) if a.timeline else None
    os.makedirs(a.out, exist_ok=True)
    tmp = tempfile.mkdtemp()
    step = a.fps_step
    if a.frames:
        fs = sorted(glob.glob(os.path.join(a.frames, "*.jpg")) + glob.glob(os.path.join(a.frames, "*.png")))
    else:
        if not a.video:
            sys.exit("give a video or --frames")
        fs = pull(a.video, step, tmp)
    if not fs:
        sys.exit("no frames")
    rows, fails = [], 0

    def add(level, code, msg):
        nonlocal fails
        fails += level == "FAIL"
        rows.append(f"{level} {code} {msg}")

    used, grays = [], []
    for f in fs:
        u, g = used_share(f)
        used.append(u); grays.append(g)
    used = np.array(used)
    empty = used < 0.015
    # E1 runs of near-empty frames
    run, worst, worst_at, cur_start = 0, 0, 0, 0
    runs = []
    for i, e in enumerate(empty):
        if e:
            if run == 0:
                cur_start = i
            run += 1
        else:
            if run * step > max(3, step):
                runs.append((cur_start * step, run * step))
            run = 0
    if run * step > max(3, step):
        runs.append((cur_start * step, run * step))
    total_empty = empty.sum() * step
    if runs:
        add("FAIL", "E1", f"{len(runs)} near-empty stretches over 3 s ({total_empty:.0f} s near-empty in all): "
            + ", ".join(f"{tc(s)} for {d:.0f} s" for s, d in runs[:12]))
    else:
        add("PASS", "E1", f"no near-empty stretch over 3 s ({total_empty:.0f} s near-empty in all)")
    med = float(np.median(used))
    lvl = "FAIL" if med < FLOOR["used"] * 0.6 else ("WARN" if med < FLOOR["used"] * 0.85 else "PASS")
    add(lvl, "E2", f"median share of the frame in use {med:.3f} (floor {FLOOR['used']:.3f}): "
        + ("most frames are a small block on a big empty ground" if lvl != "PASS" else "fine"))
    pic = float((used > 0.30).mean())
    lvl = "FAIL" if pic < FLOOR["picture"] * 0.4 else ("WARN" if pic < FLOOR["picture"] * 0.75 else "PASS")
    add(lvl, "P1", f"frames filled with a picture (footage, photo, page) {pic:.0%} (floor {FLOOR['picture']:.0%})"
        + ("; story beats have no footage or photos under them" if lvl == "FAIL" else ""))
    # M1 still runs
    if step <= 1:
        d = [float(np.abs(grays[i + 1] - grays[i]).mean()) for i in range(len(grays) - 1)]
        r, best, at = 0, 0, 0
        for i, x in enumerate(d):
            r = r + 1 if x < 0.3 else 0
            if r > best:
                best, at = r, i - r + 1
        still = sum(x < 0.3 for x in d) / max(1, len(d))
        add("WARN" if best * step > 12 else "PASS", "M1",
            f"longest hold with nothing moving {best * step:.0f} s at {tc(at * step)}; {still:.0%} of seconds unchanged "
            "(Jxmy graphs are 64% still: fine while the voice explains, not fine on an empty frame)")
    # N1 ending
    tail = used[-max(1, int(10 / step)):]
    if (tail < 0.015).all():
        add("FAIL", "N1", "the last 10 s are empty or black: end on the outro card the video skill names")
    elif (tail < 0.03).mean() > 0.5:
        add("WARN", "N1", "the last 10 s are mostly an empty card")
    # OCR
    try:
        from rapidocr_onnxruntime import RapidOCR
        eng = RapidOCR()
        hs, hits, in_footage, small = [], [], 0, []
        k = max(1, int(round(a.ocr_every / step)))
        for i in range(0, len(fs), k):
            im = Image.open(fs[i]); sc = 1080 / im.height
            res, _ = eng(fs[i])
            # ffmpeg's fps filter keeps the last frame of each step, so frame i shows second (i + 0.5) * step
            src = footage.source((i + 0.5) * step - 1 / footage.fps, im.size) if footage and res else []
            gray = np.asarray(im.convert("L")) if src else None
            for box, txt, conf in (res or []):
                if float(conf) < 0.6 or len(txt.strip()) < 2:
                    continue
                if src and footage.same(gray, src, box):
                    in_footage += 1
                    continue
                ys = [p[1] for p in box]; hs.append((max(ys) - min(ys)) * sc)
                if hs[-1] < 28:
                    small.append(f"{tc(i * step)} '{txt[:24]}' {hs[-1]:.0f} px")
                if PLACEHOLDER.search(txt):
                    hits.append(f"'{txt}' at {tc(i * step)}")
        if hits:
            add("FAIL", "X1", "placeholder text on screen: " + "; ".join(hits[:10]))
        else:
            add("PASS", "X1", "no placeholder words read on screen")
        if hs:
            h = np.array(hs)
            lvl = "FAIL" if (h < 28).mean() > 0.30 else ("WARN" if (h < 28).mean() > 0.20 else "PASS")
            add(lvl, "X2", f"OCR line height at 1080p: median {np.median(h):.0f} px, {(h < 28).mean():.0%} under 28 px "
                f"(floor {FLOOR['text_h']} px, 15% under 28)"
                + (f"; {in_footage} lines left out because they are in the footage itself, {len(hs)} counted" if footage else "")
                + ("; small: " + ", ".join(small[:12]) if small else ""))
    except ImportError:
        add("WARN", "X1", "OCR not installed (pip install rapidocr-onnxruntime): placeholder and text size not checked")
    # sheet
    every = max(1, int(round(a.every / step)))
    pick = fs[::every]
    W, H = 320, 180
    floor = sorted(glob.glob(os.path.join(a.floor_frames, "*.jpg")))[:: max(1, int(round(a.every / 4)))] if a.floor_frames else []
    cols = 4 + (4 if floor else 0)
    nrow = max(-(-len(pick) // 4), -(-len(floor) // 4) if floor else 0)
    sheet = Image.new("RGB", (W * cols + (20 if floor else 0), H * nrow), "white")
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(pick):
        x, y = (i % 4) * W, (i // 4) * H
        sheet.paste(Image.open(f).convert("RGB").resize((W, H)), (x, y))
        d.rectangle([x, y, x + 46, y + 16], fill="yellow"); d.text((x + 3, y + 2), tc(i * every * step), fill="black")
    for i, f in enumerate(floor):
        x, y = 4 * W + 20 + (i % 4) * W, (i // 4) * H
        sheet.paste(Image.open(f).convert("RGB").resize((W, H)), (x, y))
        d.rectangle([x, y, x + 46, y + 16], fill="cyan"); d.text((x + 3, y + 2), "floor", fill="black")
    sheet.save(os.path.join(a.out, "bar-sheet.jpg"), quality=85)
    rep = "\n".join(rows)
    open(os.path.join(a.out, "BAR-CHECK.md"), "w").write(
        f"# Bar check\n\nInput: {a.video or a.frames} ({len(fs)} frames, one per {step:g} s)\n\n```\n{rep}\n```\n"
        f"\nSheet: bar-sheet.jpg (left: this draft every {a.every} s; right: the floor video). Look at it.\n")
    print(rep)
    print(f"\n{fails} FAIL. Report: {os.path.join(a.out, 'BAR-CHECK.md')}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
