"""hold_check.py timeline.json public_dir [--out report.md]: ay's 9.8 rule V26: after a graph changes, it sits at least 1 s
before the picture cuts to something else. For each run of graphic segments from the same file (consecutive in the
timeline), find the last frame that changed (> 0.15% of pixels by > 20 grey levels at 192x108) inside the part that is
shown, and report runs where the cut comes less than MIN frames after that change (30 = 1 s until 8 Dec; ay 8 Dec Y14: 0.7 s = 21). Text counters and fades count as
changes, so confirm flags by eye."""
import sys, json, os, subprocess, numpy as np
FPS, W, H = 30, 192, 108
MIN = 21  # ay 8 Dec (Y14): a 0.7 s pause after a graph change (was 30 = 1 s, ay V26)
tl, pub = json.load(open(sys.argv[1])), sys.argv[2]
out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
segs = tl["segs"]
def frames(p, start, n, rate):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{start:.3f}", "-i", p, "-frames:v", str(int(n * rate) + 2), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, H, W).astype(np.int16)
    return a
runs, i = [], 0
while i < len(segs):
    s = segs[i]; v = s.get("visual", {})
    if v.get("type") != "graphic": i += 1; continue
    j = i
    while j + 1 < len(segs) and segs[j + 1].get("visual", {}).get("src") == v["src"]: j += 1
    nxt = segs[j + 1] if j + 1 < len(segs) else None
    holdimg = nxt is not None and nxt.get("visual", {}).get("type") == "image" and str(nxt.get("id", "")).endswith("-hold")
    runs.append((i, j, holdimg)); i = j + 1
rows = []
for i, j, holdimg in runs:
    last = segs[j]; v = last["visual"]; p = os.path.realpath(os.path.join(pub, v["src"])); rate = v.get("rate", 1.0)
    if not os.path.exists(p): continue
    a = frames(p, v.get("start", 0.0), last["dur"] / FPS, rate)
    if len(a) < 3: continue
    ch = [k for k in range(1, len(a)) if (np.abs(a[k] - a[k - 1]) > 20).mean() > 0.0015]
    lastc = ch[-1] if ch else 0
    shown = len(a) - 1
    still_after = (shown - lastc) / rate + ((segs[j + 1]["dur"] if holdimg else 0))
    t_end = (last["from"] + last["dur"] + (segs[j + 1]["dur"] if holdimg else 0)) / FPS
    if still_after < MIN:
        rows.append((t_end, last["id"], os.path.basename(v["src"]), round(still_after / FPS, 2)))
txt = "| cut at | line | graphic | still before cut (s) |\n|---|---|---|---|\n" + "".join(f"| {int(t // 60)}:{t % 60:05.2f} | {a} | {b} | {c} |\n" for t, a, b, c in rows)
print(txt)
if out: open(out, "w").write("# Hold check (ay V26: 1 s after every graph change)\n\n" + txt)
