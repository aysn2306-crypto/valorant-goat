# For each graphic run in a timeline: on the RENDER, seconds the picture is still before it cuts away (incl. hold cards).
import json, sys, subprocess, numpy as np
TL, R = sys.argv[1], sys.argv[2]
segs = json.load(open(TL))["segs"]; F = 30
runs = []
for k, s in enumerate(segs):
    v = s.get("visual") or {}
    if v.get("type") != "graphic": continue
    a0 = s["from"]; a1 = s["from"] + s["dur"]
    if runs and runs[-1]["src"] == v["src"] and runs[-1]["a1"] == a0:
        runs[-1]["a1"] = a1; runs[-1]["k"] = k; continue
    runs.append(dict(src=v["src"], a0=a0, a1=a1, id=s["id"], k=k))
for r in runs:
    end = r["a1"]; k = r["k"]
    # extend over following hold cards / near-frozen shots of the same picture
    while k + 1 < len(segs) and (segs[k+1]["kind"] == "card" or (segs[k+1].get("visual") or {}).get("type") == "image"):
        k += 1; end = segs[k]["from"] + segs[k]["dur"]
    st = max(r["a0"], end - 75)
    o = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{st/F:.3f}", "-i", R, "-frames:v", str(end - st), "-vf", "scale=192:108", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    a = np.frombuffer(o, np.uint8).reshape(-1, 108, 192).astype(int)
    last = 0
    for i in range(1, len(a)):
        if (np.abs(a[i] - a[i-1]) > 20).mean() > 0.0015: last = i
    still = (len(a) - 1 - last) / F
    t = end / F
    print(f"{int(t//60)}:{t%60:05.2f}  {r['id']:6} still {still:4.2f}s {'SHORT' if still < 0.7 else ''}  {r['src'].split('/')[-1]}")
