# For each graphic run in a timeline: seconds until the picture (below the title band) reaches 25% of its full state.
import json, sys, os, subprocess, numpy as np
TL, LINKS_ROOT = sys.argv[1], sys.argv[2]  # timeline.json, public dir with _local links
segs = json.load(open(TL)); segs = segs["segs"]
FPS = 30
runs = []
for s in segs:
    v = s.get("visual") or (s.get("shots") or [[{}]])[0]
    if isinstance(v, list): v = v[0]
    if not isinstance(v, dict) or v.get("type") != "graphic" or s.get("kind") != "talk": continue
    a0 = s["from"] / FPS
    if runs and runs[-1]["src"] == v["src"] and abs(runs[-1]["a1"] - a0) < 0.05:
        runs[-1]["a1"] = a0 + s["dur"] / FPS; runs[-1]["ids"].append(s["id"]); continue
    runs.append(dict(src=v["src"], start=v.get("start", 0), a0=a0, a1=a0 + s["dur"] / FPS, ids=[s["id"]]))
def grab(path, t):
    o = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", "scale=240:135,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(o) < 240 * 135: return None
    g = np.frombuffer(o[:240 * 135], np.uint8).reshape(135, 240)[27:]
    bg = int(np.bincount((g // 8).ravel(), minlength=32).argmax()) * 8 + 4
    return np.abs(g.astype(int) - bg) > 24
for r in runs:
    p = os.path.join(LINKS_ROOT, r["src"])
    if not os.path.exists(p): print("MISSING", r["src"]); continue
    dur = min(r["a1"] - r["a0"], 14)
    ts = np.arange(0, dur, 0.25)
    ms = [grab(p, r["start"] + t) for t in ts]
    ok = [(t, m) for t, m in zip(ts, ms) if m is not None]
    if len(ok) < 3: continue
    full_t, full = max(ok, key=lambda x: x[1].sum())
    if full.sum() < 60: continue
    c = [(t, float((m & full).sum()) / full.sum()) for t, m in ok]
    first = next((t for t, x in c if x >= 0.25), None)
    print(f"{int(r['a0']//60)}:{r['a0']%60:04.1f} {','.join(r['ids'])[:30]:30s} first25%={first}  {os.path.basename(r['src'])} start={r['start']:.2f}")
