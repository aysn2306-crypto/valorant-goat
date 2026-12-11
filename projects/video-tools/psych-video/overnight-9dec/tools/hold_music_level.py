# For every swell window (a hold with no voice, where the music carries alone), the level of the song itself there
# (0.25 s RMS of the music file at that position). Flags windows where the song is quiet (< -28 dB): a dip there reads as a cut-out.
import json, sys, subprocess, numpy as np, os
T = json.load(open(sys.argv[1])); MUS = sys.argv[2]
cache = {}
def env(src):
    if src not in cache:
        raw = subprocess.run(["ffmpeg","-v","error","-i",os.path.join(MUS, src.split("/")[-1]),"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True).stdout
        x = np.frombuffer(raw, np.float32); w = 2000; n = len(x)//w
        cache[src] = 20*np.log10(np.sqrt((x[:n*w].reshape(n,w)**2).mean(1))+1e-9)
    return cache[src]
for f0, d in T.get("swells", []):
    lv = []
    for m in T["music"]:
        if m["from"] < f0 + d and f0 < m["from"] + m["dur"]:
            a = max(f0, m["from"]); b = min(f0 + d, m["from"] + m["dur"])
            p0 = m.get("start", 0) + (a - m["from"])/30; p1 = m.get("start", 0) + (b - m["from"])/30
            e = env(m["src"]); seg = e[int(p0*4):max(int(p0*4)+1, int(p1*4))]
            lv.append((m["src"].split("/")[-1][:6], round(p0,2), int(seg.min()), int(np.median(seg))))
    t = f0/30
    flag = "QUIET" if lv and max(x[2] for x in lv) < -28 else ("NO MUSIC" if not lv else "")
    print(f"{int(t//60)}:{t%60:05.2f} {d/30:.2f}s", lv, flag)
