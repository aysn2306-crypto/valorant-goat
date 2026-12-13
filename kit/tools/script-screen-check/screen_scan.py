"""Read the screen of a render: frames at a fixed rate, OCR text (RapidOCR, no tesseract needed) and an 'ink' measure
(how much of the frame is drawn: edges + non-background pixels) for each frame. Used by ssc.py.
Usage: python screen_scan.py RENDER.mp4 OUT_DIR [--fps 2] [--workers 4]
Writes OUT_DIR/frames/f_00001.jpg ... and OUT_DIR/screen.json = [{t, text:[...], boxes:[[x0,y0,x1,y1,text,conf]], ink, edge}]"""
import sys, os, json, glob, argparse, subprocess
os.environ.setdefault("OMP_NUM_THREADS", "1")  # one thread per worker; otherwise onnxruntime oversubscribes the CPUs
from multiprocessing import Pool
import numpy as np

def _init():
    global ENG
    from rapidocr_onnxruntime import RapidOCR
    ENG = RapidOCR()

def ink(gray):
    import cv2
    e = cv2.Canny(gray, 60, 160)
    edge = float((e > 0).mean())
    # background = the most common grey level (graphics sit on a flat ground)
    hist = np.bincount((gray // 8).ravel(), minlength=32)
    bg = int(hist.argmax()) * 8 + 4
    drawn = float((np.abs(gray.astype(int) - bg) > 24).mean())
    return edge, drawn

def one(args):
    path, t = args
    import cv2
    img = cv2.imread(path); gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edge, drawn = ink(gray)
    res, _ = ENG(path)
    boxes = []
    for b, txt, c in (res or []):
        if float(c) < 0.5 or not txt.strip(): continue
        xs = [p[0] for p in b]; ys = [p[1] for p in b]
        boxes.append([int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)), txt.strip(), round(float(c), 2)])
    return dict(t=round(t, 3), text=[b[4] for b in boxes], boxes=boxes, edge=round(edge, 4), ink=round(drawn, 4))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("render"); ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=2.0); ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    fd = os.path.join(a.out, "frames"); os.makedirs(fd, exist_ok=True)
    if not glob.glob(fd + "/f_*.jpg"):
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", a.render, "-vf", f"fps={a.fps}", "-q:v", "3",
                        fd + "/f_%05d.jpg"], check=True)
    files = sorted(glob.glob(fd + "/f_*.jpg"))
    # ffmpeg fps filter: output frame n (1-based) is the input frame nearest time (n-1)/fps
    jobs = [(f, (int(os.path.basename(f)[2:7]) - 1) / a.fps) for f in files]
    with Pool(a.workers, initializer=_init) as p:
        rows = []
        for i, r in enumerate(p.imap(one, jobs, chunksize=4)):
            rows.append(r)
            if i % 200 == 0: print(f"{i}/{len(jobs)}", flush=True)
    json.dump(dict(fps=a.fps, frames=rows), open(os.path.join(a.out, "screen.json"), "w"))
    print("screen.json:", len(rows), "frames")

if __name__ == "__main__":
    main()
