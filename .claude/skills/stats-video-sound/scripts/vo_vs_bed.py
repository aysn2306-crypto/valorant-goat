# Voice over music per line: rebuild the bed (music entries with PsychDraft's volume rule: vol x fades x duck x swell) and the
# voice (vo files at their seg) from the timeline, then K-weighted loudness of each over the line's spoken part.
import json, sys, subprocess, numpy as np, os
TL, MUS, VO = sys.argv[1], sys.argv[2], sys.argv[3]
T = json.load(open(TL)); SR = 12000; FPS = 30; N = int(T["total"] / FPS * SR) + SR
def dec(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
cache = {}
D = T.get("ducks", []); S = T.get("swells", [])
def duck(F):
    g = np.ones_like(F)
    for a, d in D:
        r = 15; x = np.where((F < a - r) | (F > a + d + r), 1, np.where(F < a, 1 - 0.65 * (F - (a - r)) / r, np.where(F > a + d, 0.35 + 0.65 * (F - (a + d)) / r, 0.35)))
        g = np.minimum(g, x)
    return g
def swell(F):
    g = np.ones_like(F)
    for a, d in S:
        r = 8; x = np.where((F < a) | (F > a + d), 1, np.where(F < a + r, 1 + 0.8 * (F - a) / r, np.where(F > a + d - r, 1 + 0.8 * (a + d - F) / r, 1.8)))
        g = np.maximum(g, x)
    return g
bed = np.zeros(N, np.float32); voice = np.zeros(N, np.float32)
for m in T["music"]:
    k = m["src"].split("/")[-1]
    if k not in cache: cache[k] = dec(os.path.join(MUS, k))
    x = cache[k]; s0 = int(round(m.get("start", 0) * FPS)) / FPS
    n = int(m["dur"] / FPS * SR); seg = x[int(s0 * SR): int(s0 * SR) + n]
    fr = np.arange(len(seg)) / SR * FPS
    v = m["vol"] * np.minimum.reduce([np.ones_like(fr), fr / m.get("fadeIn", 15), (m["dur"] - fr) / m.get("fadeOut", 15)])
    F = m["from"] + fr; v = v * duck(F) * swell(F)
    i0 = int(m["from"] / FPS * SR); bed[i0:i0 + len(seg)] += (seg * v).astype(np.float32)
for s in T["segs"]:
    if s.get("vo"):
        x = dec(os.path.join(VO, s["vo"].split("/")[-1])); n = int(s.get("voDur", s["dur"]) / FPS * SR); x = x[:n]
        i0 = int(s["from"] / FPS * SR); voice[i0:i0 + len(x)] += x
# K-weighting approximation: high-shelf +4 dB above ~1.5 kHz and high-pass ~60 Hz via FFT on 0.4 s blocks
def kw_ms(x):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = (1 + (10 ** (4 / 20) - 1) / (1 + (1500 / np.maximum(f, 1)) ** 2)) * (f / np.sqrt(f ** 2 + 60 ** 2))
    return np.mean(np.fft.irfft(X * g, len(x)) ** 2)
def L(x): return -0.691 + 10 * np.log10(kw_ms(x) + 1e-12)
rows = []
for s in T["segs"]:
    if s["kind"] != "talk" or not s.get("vo"): continue
    a = int(s["from"] / FPS * SR); b = a + int(min(s["dur"], s.get("voDur", s["dur"])) / FPS * SR)
    v = voice[a:b]; m = bed[a:b]
    # only 0.4 s blocks where the voice is talking (block rms within 15 dB of the line's loudest)
    W = int(0.4 * SR); blocks = [(v[i:i + W], m[i:i + W]) for i in range(0, len(v) - W, W)]
    if not blocks: continue
    lv = np.array([L(bv) for bv, _ in blocks]); keep = lv > lv.max() - 15
    vl = 10 * np.log10(np.mean([10 ** (x / 10) for x in lv[keep]]))
    ml = 10 * np.log10(np.mean([10 ** (L(bm) / 10) for (bv, bm), k in zip(blocks, keep) if k]) + 1e-12)
    rows.append((s["from"] / FPS, s["id"], vl, ml, vl - ml))
for t, i, vl, ml, d in rows:
    flag = "" if ml < -60 else ("LOW GAP" if d < 13 else ("BED QUIET" if d > 21 else ""))
    print(f"{int(t//60)}:{t%60:05.2f}\t{i}\tvoice {vl:6.1f}\tbed {ml:6.1f}\tgap {d:5.1f}\t{flag}")
