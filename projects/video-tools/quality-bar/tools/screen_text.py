"""Screen-text checks on video frames (quality-bar QA gate).
OCR every sampled frame (RapidOCR, no tesseract needed) and report, per frame:
  boxes  = text blocks on screen (clutter)        small = blocks under 28 px tall at 1080p (phone rule, toolkit qc.py)
  edge   = text touching the frame edge (cut off) overlap = text blocks colliding with each other
  crossed= a long straight line (bar edge, axis, box border) running through the middle of a text block
  banned = words ay banned on screen (source/method footers, internal codes, "AI", ...)
Usage: python3 screen_text.py VIDEO --every 10 [--start S --end S] [--json out.json]
       python3 screen_text.py --frames a.png b.png ...
pip install rapidocr-onnxruntime opencv-python-headless  (once per container)"""
import sys, os, re, json, subprocess, tempfile, argparse
import numpy as np

BANNED = [r"\bDATA\s*:", r"\bSOURCES?\b", r"ORACLE'?S\s*ELIXIR", r"LEAGUEPEDIA", r"\(C\d+[a-z]?\)", r"\bC\d{2}[a-z]?\b",
          r"\bAI\b", r"\bTODO\b", r"\bPLACEHOLDER\b", r"\bSTAND-?IN\b", r"\bAY RECORDS\b", r"FOOTAGE TO CUT", r"\bTBD\b", r"\bXX\b"]

def ocr_engine():
    from rapidocr_onnxruntime import RapidOCR
    return RapidOCR()

def long_lines(gray):
    import cv2
    e = cv2.Canny(gray, 60, 160)
    h, w = gray.shape
    L = cv2.HoughLinesP(e, 1, np.pi / 180, threshold=80, minLineLength=int(w * 0.08), maxLineGap=4)
    return [] if L is None else [tuple(int(v) for v in r) for r in np.asarray(L).reshape(-1, 4)]

def analyse(img_path, eng, scale_to=1080):
    import cv2
    img = cv2.imread(img_path); H, W = img.shape[:2]; k = scale_to / H
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    res, _ = eng(img_path)
    boxes = []
    for b, t, c in (res or []):
        if float(c) < 0.6 or not t.strip():
            continue
        x0, y0 = min(p[0] for p in b), min(p[1] for p in b); x1, y1 = max(p[0] for p in b), max(p[1] for p in b)
        boxes.append((x0, y0, x1, y1, t))
    f = {"boxes": len(boxes), "small": [], "edge": [], "overlap": [], "crossed": [], "banned": [], "text": [b[4] for b in boxes]}
    m = 0.008
    for (x0, y0, x1, y1, t) in boxes:
        if (y1 - y0) * k < 26 and len(t) > 2: f["small"].append(t)
        if x0 < W * m or y0 < H * m or x1 > W * (1 - m) or y1 > H * (1 - m): f["edge"].append(t)
        for p in BANNED:
            if re.search(p, t, re.I): f["banned"].append(t); break
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
            inter = ix * iy; sm = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])) or 1
            hmin = min(a[3] - a[1], b[3] - b[1]) or 1
            # OCR boxes are padded, so tightly stacked labels touch; only a real overlap counts
            if inter / sm > 0.4 and iy / hmin > 0.45: f["overlap"].append(f"{a[4]} | {b[4]}")
    lines = long_lines(gray)
    for (x0, y0, x1, y1, t) in boxes:
        hgt = y1 - y0; padx = (x1 - x0) * 0.15; pady = hgt * 0.3
        for (a, b, c, d) in lines:
            if abs(b - d) <= 2 and y0 + pady < b < y1 - pady and min(a, c) < x0 + padx and max(a, c) > x1 - padx:
                f["crossed"].append(t); break
            if abs(a - c) <= 2 and x0 + padx < a < x1 - padx and min(b, d) < y0 + pady and max(b, d) > y1 - pady:
                f["crossed"].append(t); break
    return f

def grab(video, t, out):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", out], check=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("video", nargs="?"); ap.add_argument("--every", type=float, default=10)
    ap.add_argument("--start", type=float, default=0); ap.add_argument("--end", type=float); ap.add_argument("--frames", nargs="*")
    ap.add_argument("--times", nargs="*", type=float); ap.add_argument("--json")
    a = ap.parse_args(); eng = ocr_engine(); out = []
    if a.frames:
        for p in a.frames: out.append({"frame": p, **analyse(p, eng)})
    else:
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video], capture_output=True, text=True).stdout)
        ts = a.times or list(np.arange(a.start, a.end or dur, a.every))
        td = tempfile.mkdtemp()
        for t in ts:
            p = os.path.join(td, f"{t:08.2f}.png"); grab(a.video, t, p)
            out.append({"t": round(float(t), 2), **analyse(p, eng)})
    if a.json: json.dump(out, open(a.json, "w"), indent=1, ensure_ascii=False)
    for r in out:
        flags = {k: r[k] for k in ("small", "edge", "overlap", "crossed", "banned") if r[k]}
        print(r.get("t", r.get("frame")), "boxes", r["boxes"], json.dumps(flags, ensure_ascii=False)[:300] if flags else "")
