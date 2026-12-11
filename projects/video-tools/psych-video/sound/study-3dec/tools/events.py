"""Sound study 3 Dec: find every effect hit, music drop and silence in one reference.
Input: Demucs htdemucs stems (vocals/drums/bass/other) + captions (.vtt) + scene-times-sec.txt.
Output: JSON with events, each with time, type, measured shape, the words around it, and whether it lands on a cut.
Run: python -I events.py <stem_dir> <slug> <ref_dir> <out.json>
Method (Claude can't listen, so everything is measured):
- effects = bursts in the non-voice mix (drums+bass+other) 8 dB+ over the 4 s median AND 3 dB+ over the loudest
  point of the 1.5 s before (so repeating beat hits don't count), 0.04-4 s long. A burst whose level stays up for
  3 s after is a music entry, not an effect.
- shape: hit (fast attack, short), impact/boom (fast attack, low end heavy), whoosh (noisy, peak in the middle),
  riser (builds to a peak at the end), reverse/swell, tonal sting (pitched, ringing), other.
- music drop = non-voice level falls 12 dB+ under its previous 4 s median for 0.5 s+.
- silence = whole mix under -50 dBFS for 0.3 s+; music-only breath = voice quiet 1.5 s+ with music still on.
"""
import sys, json, re, glob, numpy as np, soundfile as sf, librosa
from scipy.ndimage import median_filter, maximum_filter1d
SR = 22050; HOP = 220  # ~10 ms
def db(x): return 20*np.log10(np.maximum(x, 1e-6))
def load(p):
    y, sr = sf.read(p, always_2d=True); y = y.mean(1)
    return librosa.resample(y, orig_sr=sr, target_sr=SR) if sr != SR else y
stem_dir, slug, ref_dir, out = sys.argv[1:5]
g = lambda k: load(glob.glob(f"{stem_dir}/*({k})*.wav")[0])
voc, dr, ba, ot = g("Vocals"), g("Drums"), g("Bass"), g("Other")
n = min(map(len, (voc, dr, ba, ot))); voc, dr, ba, ot = voc[:n], dr[:n], ba[:n], ot[:n]
nv = dr + ba + ot; mix = nv + voc
rms = lambda y: db(librosa.feature.rms(y=y, frame_length=1024, hop_length=HOP)[0])
V, N, D, B, O, M = rms(voc), rms(nv), rms(dr), rms(ba), rms(ot), rms(mix)
fps = SR/HOP; T = len(N)
# words with times from youtube vtt (word-level <00:00:01.234><c> word</c> if present)
words = []
vtts = sorted(glob.glob(f"{ref_dir}/*.en-orig.vtt")) or sorted(glob.glob(f"{ref_dir}/*.en.vtt"))
if vtts:
    txt = open(vtts[0], encoding="utf8").read()
    ts = lambda s: sum(float(a)*b for a, b in zip(s.split(":"), (3600, 60, 1)))
    for blk in txt.split("\n\n"):
        m = re.search(r"(\d+:\d+:\d+\.\d+) --> (\d+:\d+:\d+\.\d+)", blk)
        if not m: continue
        body = blk[m.end():].strip()
        if "<c>" in body or re.search(r"<\d+:\d+", body):
            line = [l for l in body.split("\n") if "<" in l]
            if not line: continue
            parts = re.split(r"(<\d+:\d+:\d+\.\d+>)", line[0]); t = ts(m.group(1))
            for p in parts:
                if p.startswith("<") and re.match(r"<\d", p): t = ts(p[1:-1]); continue
                for w in re.sub(r"<[^>]+>", "", p).split(): words.append((t, w))
    if not words:  # cue-level only
        for blk in txt.split("\n\n"):
            m = re.search(r"(\d+:\d+:\d+\.\d+) --> (\d+:\d+:\d+\.\d+)", blk)
            if m:
                b = re.sub(r"<[^>]+>", "", blk[m.end():]).split(); t0, t1 = ts(m.group(1)), ts(m.group(2))
                for i, w in enumerate(b): words.append((t0 + (t1-t0)*i/max(1, len(b)), w))
    words.sort(); dd = []; 
    for w in words:
        if not dd or not (abs(dd[-1][0]-w[0]) < .01 and dd[-1][1] == w[1]): dd.append(w)
    words = dd
def around(t, before=2.5, after=2.0):
    a = " ".join(w for tt, w in words if t-before <= tt < t); b = " ".join(w for tt, w in words if t <= tt < t+after)
    return (a + " | " + b).strip()
cuts = []
try: cuts = [float(x) for x in open(f"{ref_dir}/scene-times-sec.txt").read().split()]
except Exception: pass
def cut_near(t, w=0.25):
    c = [x for x in cuts if abs(x-t) <= w]; return round(min(c, key=lambda x: abs(x-t))-t, 2) if c else None
fmt = lambda s: f"{int(s//60)}:{s%60:05.2f}"
base = median_filter(N, size=int(4*fps)+1)
vref = float(np.median(V[V > np.percentile(V, 60) - 6]))  # typical narration level
# pm[i] = max of N over [i-1.5 s, i)
pm = np.full(T, -120.0); w = int(1.5*fps)
from collections import deque
dq = deque()
for i in range(T):
    pm[i] = N[dq[0]] if dq else -120
    while dq and N[dq[-1]] <= N[i]: dq.pop()
    dq.append(i)
    if dq[0] <= i - w: dq.popleft()
hot = (N > base + 8) & (N > -42)
events = []; i = 0
while i < T:
    if not hot[i]: i += 1; continue
    j = i
    while j < T and (hot[j] or hot[j:j+5].any()): j += 1
    dur = (j-i)/fps; pk = i + int(np.argmax(N[i:j]))
    if 0.04 <= dur <= 4 and N[pk] > pm[i] + 3:
        after = N[min(T-1, j):min(T, j+int(3*fps))]
        sustained = len(after) > 0 and np.median(after) > N[pk] - 6
        seg = nv[i*HOP:j*HOP]
        cen = librosa.feature.spectral_centroid(y=seg, sr=SR, hop_length=256)[0] if len(seg) > 512 else np.array([0])
        flat = float(np.median(librosa.feature.spectral_flatness(y=seg, hop_length=256)[0])) if len(seg) > 512 else 0
        S = np.abs(np.fft.rfft(seg)) if len(seg) else np.zeros(2); f = np.fft.rfftfreq(len(seg), 1/SR) if len(seg) else np.zeros(2)
        low = float((S[f < 150]**2).sum()/max(1e-9, (S**2).sum()))
        attack = (pk-i)/fps; pos = (pk-i)/max(1, j-i)
        stem = ["drums", "bass", "other"][int(np.argmax([D[pk], B[pk], O[pk]]))]
        pitch = float(np.median(librosa.yin(seg, fmin=80, fmax=2000, sr=SR))) if len(seg) > 2048 and flat < .02 else None
        trend = float(cen[-1]-cen[0]) if len(cen) > 2 else 0
        if sustained: kind = "music entry"
        elif low > .45 and attack < .06: kind = "impact/boom"
        elif dur < .3 and attack < .04: kind = "hit/click"
        elif pos > .7 and dur > .6: kind = "riser"
        elif flat > .05 and .2 <= pos <= .75: kind = "whoosh"
        elif flat < .02 and attack < .06: kind = "tonal sting"
        else: kind = "other"
        events.append(dict(t=round(i/fps, 2), at=fmt(i/fps), kind=kind, dur=round(dur, 2), above_db=round(float(N[pk]-base[i]), 1),
            over_prev_db=round(float(N[pk]-pm[i]), 1), vs_voice_db=round(float(N[pk]-vref), 1), attack_s=round(attack, 2), peak_pos=round(pos, 2), noisy=round(flat, 3),
            low_share=round(low, 2), centroid_hz=int(np.median(cen)), bright_trend_hz=int(trend), stem=stem,
            voice_on=bool(V[pk] > np.percentile(V, 60) - 6), cut_offset_s=cut_near(i/fps), words=around(i/fps),
            in_clip='&gt;&gt;' in around(i/fps, 3, 3) or '>>' in around(i/fps, 3, 3),
            clear=bool(N[pk]-pm[i] >= 6)))
    i = j
# music drops (non-voice falls 12 dB+ under previous 4 s median, 0.5 s+)
drops = []; i = int(4*fps)
musicon = N > -45
while i < T:
    ref = np.median(N[i-int(4*fps):i])
    if ref > -40 and N[i] < ref - 12:
        j = i
        while j < T and N[j] < ref - 9: j += 1
        if (j-i)/fps >= .5:
            back = float(np.median(N[j:j+int(2*fps)]) - ref) if j < T else None
            drops.append(dict(t=round(i/fps, 2), at=fmt(i/fps), dur=round((j-i)/fps, 2), from_db=round(float(ref), 1),
                voice_during=round(float((V[i:j] > -35).mean()), 2), comes_back_db=None if back is None else round(back, 1),
                cut_offset_s=cut_near(i/fps), words=around(i/fps)))
        i = max(j, i+1) + int(.5*fps)
    else: i += 1
# silences
sil = []; q = M < -50; i = 0
while i < T:
    if q[i]:
        j = i
        while j < T and q[j]: j += 1
        if (j-i)/fps >= .3: sil.append(dict(t=round(i/fps, 2), at=fmt(i/fps), dur=round((j-i)/fps, 2), cut_offset_s=cut_near(i/fps), words=around(i/fps)))
        i = j
    else: i += 1
# music-only breaths (voice quiet 1.5 s+, music on)
br = []; vq = V < np.percentile(V, 60) - 20; i = 0
while i < T:
    if vq[i]:
        j = i
        while j < T and vq[j]: j += 1
        d = (j-i)/fps
        if d >= 1.5 and musicon[i:j].mean() > .8: br.append(dict(t=round(i/fps, 2), at=fmt(i/fps), dur=round(d, 2), music_db=round(float(np.median(N[i:j])), 1), words=around(i/fps)))
        i = j
    else: i += 1
L = T/fps/60
# beat filter: a hit that repeats at a steady spacing (part of a sparse beat) is music, not an effect
tt = [e["t"] for e in events]
for e in events:
    if e["kind"] == "music entry": continue
    others = [x for x in tt if x != e["t"] and abs(x - e["t"]) < 12]
    steady = False
    for a in others:
        dlt = a - e["t"]
        if abs(dlt) < 0.4: continue
        if any(abs(b - (e["t"] - dlt)) < 0.15 or abs(b - (a + dlt)) < 0.15 for b in others if b != a): steady = True; break
    if steady: e["kind"] = "beat (music)"
vm = (V > np.percentile(V, 60) - 6) & (N > -60)
fx = [e for e in events if e["kind"] not in ("music entry", "beat (music)") and not e["in_clip"]]
summ = dict(video=slug, minutes=round(L, 2), narration_effects=len(fx), clear_narration_effects=sum(e["clear"] for e in fx), effects=len([e for e in events if e["kind"] != "music entry"]),
    effects_per_min=round(len([e for e in events if e["kind"] != "music entry"])/L, 2),
    kinds={k: sum(e["kind"] == k for e in events) for k in sorted(set(e["kind"] for e in events))},
    effects_on_cut=sum(e["cut_offset_s"] is not None for e in events if e["kind"] != "music entry"),
    drops=len(drops), silences=len(sil), breaths=len(br), voice_over_music_db=round(float(np.median((V-N)[vm])), 1),
    has_cuts=bool(cuts), has_words=bool(words))
json.dump(dict(summary=summ, effects=events, drops=drops, silences=sil, breaths=br), open(out, "w"), indent=1)
print(json.dumps(summ))
