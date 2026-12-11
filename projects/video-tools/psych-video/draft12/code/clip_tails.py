# Talking-clip tails: seconds from the last loud audio (within 12 dB of the clip's loud level) to our cut.
import json, sys, subprocess, numpy as np
TL, PUB = sys.argv[1], sys.argv[2]
segs = json.load(open(TL))["segs"]; F = 30; SR = 16000
seen = {}
for s in segs:
    ca = s.get("clipAudio")
    if not ca: continue
    key = (ca["src"], s["id"])
    st = ca["start"]; d = s["dur"] / F
    o = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{st:.3f}", "-t", f"{d:.3f}", "-i", PUB + "/" + ca["src"], "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(o, np.int16).astype(float)
    if len(a) < SR // 2: continue
    w = SR // 20
    e = np.array([np.sqrt((a[i:i+w]**2).mean() + 1e-9) for i in range(0, len(a) - w, w)])
    db = 20 * np.log10(e + 1e-9)
    loud = np.percentile(db, 90)
    idx = np.where(db > loud - 12)[0]
    last = (idx[-1] + 1) * 0.05 if len(idx) else 0
    t = s["from"] / F
    print(f"{int(t//60)}:{t%60:05.2f} {s['kind']:6} {s['id']:6} dur {d:5.2f} last loud {last:5.2f} tail {d-last:4.2f} {'SHORT' if d-last < 0.45 else ''} {ca['src'].split('/')[-1][:60]}")
