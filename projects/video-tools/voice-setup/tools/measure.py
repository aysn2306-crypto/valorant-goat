"""Measure a voice recording: loudness, peaks, noise floor, tone, plosives, sibilance, room tail, pacing.
usage: python3 measure.py file.wav [label]   (mono 48k wav). Prints JSON."""
import sys, json, wave, subprocess, re
import numpy as np

path = sys.argv[1]
label = sys.argv[2] if len(sys.argv) > 2 else path
w = wave.open(path)
sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
dur = len(x) / sr

def db(v):
    return 20 * np.log10(np.maximum(v, 1e-10))

# EBU R128 via ffmpeg
out = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
summ = out[out.rfind("Summary:"):]
I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
LRA = float(re.search(r"LRA:\s+(-?[\d.]+) LU", summ).group(1))
TP = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1))

# 20 ms frames
hop = int(0.02 * sr)
n = len(x) // hop
fr = x[: n * hop].reshape(n, hop)
rms = db(np.sqrt((fr ** 2).mean(1)))
peak_frames = db(np.abs(fr).max(1))
loud = np.percentile(rms, 95)
speech = rms > loud - 30
# noise floor = quietest 10% of frames
noise = float(np.percentile(rms, 5))
digital_silence_pct = float((rms < -90).mean() * 100)

# pacing: pauses = runs of non-speech >= 0.25 s
runs, cur = [], 0
for s in speech:
    if not s:
        cur += 1
    else:
        if cur:
            runs.append(cur)
        cur = 0
pauses = np.array([r * 0.02 for r in runs if r * 0.02 >= 0.25])

# spectrum over speech frames (Welch-ish with 4096 FFT)
N = 4096
spec = np.zeros(N // 2 + 1)
cnt = 0
win = np.hanning(N)
idx = np.where(speech)[0]
for i in idx[:: max(1, len(idx) // 3000)]:
    a = i * hop
    seg = x[a: a + N]
    if len(seg) < N:
        continue
    spec += np.abs(np.fft.rfft(seg * win)) ** 2
    cnt += 1
spec /= max(cnt, 1)
f = np.fft.rfftfreq(N, 1 / sr)
def band(lo, hi):
    m = (f >= lo) & (f < hi)
    return spec[m].sum()
tot = band(60, 16000)
bands = {k: round(float(10 * np.log10(band(*v) / tot)), 1) for k, v in {
    "rumble_20_60": (20, 60), "low_60_120": (60, 120), "mud_120_300": (120, 300), "body_300_1k": (300, 1000),
    "presence_1k_4k": (1000, 4000), "sibilance_5k_9k": (5000, 9000), "air_9k_16k": (9000, 16000)}.items()}

# plosives: frames where 20-150 Hz energy jumps >= 10 dB above its median and peaks high
def bandframes(lo, hi, size=1024):
    m = None
    vals = []
    hw = np.hanning(size)
    ff = np.fft.rfftfreq(size, 1 / sr)
    m = (ff >= lo) & (ff < hi)
    for i in range(n):
        seg = x[i * hop: i * hop + size]
        if len(seg) < size:
            vals.append(-120.0)
            continue
        vals.append(10 * np.log10(max((np.abs(np.fft.rfft(seg * hw))[m] ** 2).sum(), 1e-12)))
    return np.array(vals)
step = 1  # every frame
low = bandframes(20, 150)
full_e = rms
# plosive: low band within 6 dB of full-band level AND low band > its speech median + 12 dB
lowmed = np.median(low[speech])
plos = np.where((low > lowmed + 12) & speech)[0]
# group events
def group(ix, gap=5):
    ev = []
    for i in ix:
        if ev and i - ev[-1][-1] <= gap:
            ev[-1].append(i)
        else:
            ev.append([i])
    return ev
plos_ev = group(plos)
sib = bandframes(5000, 9000)
mid = bandframes(1000, 4000)
sib_ratio = sib - mid
sib_hits = group(np.where((sib_ratio > 3) & speech)[0])  # sibilant frames louder than presence band by 3 dB+

# room tail: after phrase ends (speech -> 0.3 s+ pause), how fast does level fall 20 dB
tails = []
s = speech.astype(int)
ends = np.where((s[:-1] == 1) & (s[1:] == 0))[0]
for e in ends:
    if e + 20 >= n or e < 10:
        continue
    if speech[e + 1: e + 16].any():
        continue
    ref = rms[max(0, e - 5): e + 1].max()
    after = rms[e + 1: e + 16]
    below = np.where(after < ref - 20)[0]
    tails.append((below[0] + 1) * 20 if len(below) else 300)
res = {
    "label": label, "duration_s": round(dur, 1), "integrated_lufs": I, "lra_lu": LRA, "true_peak_dbfs": TP,
    "speech_rms_p50_dbfs": round(float(np.median(rms[speech])), 1),
    "frames_peaking_above_-3dB_per_min": round(float((peak_frames > -3).sum() / dur * 60), 1),
    "noise_floor_p5_dbfs": round(noise, 1), "digital_silence_pct": round(digital_silence_pct, 1),
    "speech_pct": round(float(speech.mean() * 100), 1),
    "pauses_per_min": round(len(pauses) / dur * 60, 1),
    "pause_median_s": round(float(np.median(pauses)), 2) if len(pauses) else None,
    "pause_p90_s": round(float(np.percentile(pauses, 90)), 2) if len(pauses) else None,
    "tone_bands_db_rel_total": bands,
    "plosive_events_per_min": round(len(plos_ev) / dur * 60, 2),
    "plosive_times_s": [round(e[0] * 0.02, 2) for e in plos_ev[:15]],
    "sibilant_hot_events_per_min": round(len(sib_hits) / dur * 60, 1),
    "room_tail_ms_to_-20dB_median": int(np.median(tails)) if tails else None,
    "room_tail_n": len(tails),
}
print(json.dumps(res, indent=1))
