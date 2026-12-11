# Sound study of one reference video (psych video, 30 Nov 2026).
# Input: stems dir with <slug>_voice.wav / _music.wav / _drums.wav (16 kHz mono, from sep.py), the original audio,
# and an optional caption file (.vtt or "[mm:ss] text" transcript). Output: JSON with levels, music drops (with the
# words around each one), track changes, SFX-like events, and a timeline plot.
# usage: python analyse.py <stems_dir> <slug> <orig_audio> <captions_or_-> <out_dir>
import sys, re, json, numpy as np, soundfile as sf, librosa, pyloudnorm as pyln
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.ndimage import median_filter

SR = 16000; HOP = 320; FPS = SR / HOP  # 50 frames a second
def db(x): return 20 * np.log10(np.maximum(x, 1e-6))
def rms(y): return librosa.feature.rms(y=y, frame_length=1024, hop_length=HOP)[0]
def ts(s): return f"{int(s // 60)}:{s % 60:05.2f}"

def captions(path):
    if path == "-": return []
    out = []; txt = open(path, encoding="utf-8", errors="ignore").read()
    if "-->" in txt:
        for m in re.finditer(r"(\d+):(\d+):(\d+)[.,](\d+) --> [^\n]*\n(.*?)(?:\n\n|\Z)", txt, re.S):
            t = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000
            line = re.sub(r"<[^>]+>", "", m[5]).replace("\n", " ").strip()
            if line and (not out or line != out[-1][1]): out.append((t, line))
    else:
        for m in re.finditer(r"\[(\d+):(\d+)(?::(\d+))?\]\s*(.*)", txt):
            t = (int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3])) if m[3] else int(m[1]) * 60 + int(m[2])
            out.append((t, m[4].strip()))
    # YouTube auto captions roll: each line repeats the end of the one before. Keep only the new words.
    clean = []
    for i, (t, l) in enumerate(out):
        prev = clean[-1][1] if clean else ""
        for k in range(min(len(prev), len(l)), 0, -1):
            if prev.endswith(l[:k]) and k > 8: l = l[k:].strip(); break
        if l: clean.append((t, l))
    return clean

def words_at(cap, t, span=4.0):
    return " / ".join(l for (c, l) in cap if t - span <= c <= t + 1.0)[-220:]

def run(stems, b, orig, cap_path, out):
    v, _ = sf.read(f"{stems}/{b}_voice.wav"); m, _ = sf.read(f"{stems}/{b}_music.wav"); d, _ = sf.read(f"{stems}/{b}_drums.wav")
    vd, md, dd = db(rms(v)), db(rms(m)), db(rms(d)); n = min(len(vd), len(md)); vd, md, dd = vd[:n], md[:n], dd[:n]
    t = np.arange(n) / FPS; cap = captions(cap_path)
    ms = np.convolve(md, np.ones(5) / 5, "same")
    # 15 s rolling 70th percentile = "normal" music level
    ref = np.array([np.percentile(ms[max(0, i - 375):i + 375:5], 70) for i in range(0, n, 25)]); ref = np.repeat(ref, 25)[:n]
    voice_on = vd > (np.percentile(vd, 90) - 25)
    has_music = ms > -55  # absolute: any audible bed
    low = (ms < ref - 18) | (ms < -55)
    # runs of silence in the music, 0.25 s or longer, merged across gaps under 0.15 s
    runs = []; i = 0
    while i < n:
        if low[i]:
            j = i
            while j < n and low[j]: j += 1
            if j - i >= 0.25 * FPS: runs.append([i, j])
            i = j
        else: i += 1
    mg = []
    for a, bb in runs:
        if mg and a - mg[-1][1] < 0.15 * FPS: mg[-1][1] = bb
        else: mg.append([a, bb])
    mel = librosa.feature.melspectrogram(y=m[: n * HOP], sr=SR, hop_length=HOP, n_mels=40); lm = np.log(mel + 1e-9)
    def timbre(a, bb):
        a, bb = max(0, a), min(n, bb)
        if bb - a < 25: return None
        return lm[:, a:bb].mean(1)
    drops = []
    for a, bb in mg:
        pre = float(np.median(ms[max(0, a - 150):max(1, a - 10)])); post = float(np.median(ms[bb + 10:bb + 150])) if bb + 10 < n else float("nan")
        fo = a
        while fo > 0 and ms[fo] < pre - 3 and a - fo < 250: fo -= 1
        ri = bb
        while ri < n - 1 and ms[ri] < post - 3 and ri - bb < 500: ri += 1
        A, B = timbre(a - 400, a - 20), timbre(ri + 20, ri + 400)
        same = float(np.corrcoef(A, B)[0, 1]) if A is not None and B is not None else None
        drops.append(dict(start=ts(t[a]), start_s=round(float(t[a]), 2), dur_s=round((bb - a) / FPS, 2),
                          fade_out_s=round((a - fo) / FPS, 2), fade_in_s=round((ri - bb) / FPS, 2),
                          back_vs_before_db=None if np.isnan(post) else round(post - pre, 1),
                          talking_during=round(float(voice_on[a:bb].mean()), 2),
                          same_track_after=None if same is None else round(same, 3),
                          words=words_at(cap, float(t[a]))))
    # music level vs voice: both measured on frames where the voice is on and the bed is not dropped
    sl = ~low
    both = voice_on & sl
    gaps = (~voice_on) & sl
    # SFX-like events: short bursts in the music stem well above its 4 s median (from the Jxmy sfx.py)
    base = median_filter(md, size=201); hot = (md > base + 9) & (md > -38); ev = []; i = 0
    while i < n:
        if hot[i]:
            j = i
            while j < n and (hot[j] or (j + 3 < n and hot[j:j + 3].any())): j += 1
            dur = (j - i) / FPS
            if 0.05 <= dur <= 3.0:
                pos = int(np.argmax(md[i:j])) / max(1, j - i)
                ev.append(dict(t=ts(t[i]), t_s=round(float(t[i]), 2), dur=round(dur, 2), above_db=round(float(md[i:j].max() - base[i]), 1),
                               kind="riser/whoosh" if pos > 0.6 and dur > 0.4 else "hit", words=words_at(cap, float(t[i]), 2.5)))
            i = j
        else: i += 1
    # loudness of the original mix
    y, sr0 = sf.read(orig) if orig.endswith(".wav") else (None, None)
    if y is None:
        y, sr0 = librosa.load(orig, sr=48000, mono=False); y = y.T if y.ndim > 1 else y
    meter = pyln.Meter(sr0); lufs = round(float(meter.integrated_loudness(y)), 1)
    L = t[-1] / 60
    lv = dict(length=ts(t[-1]), integrated_lufs=lufs,
              voice_minus_music_db=round(float(np.median(vd[both] - ms[both])), 1) if both.sum() else None,
              voice_minus_music_p10_p90=[round(float(np.percentile(vd[both] - ms[both], q)), 1) for q in (10, 90)] if both.sum() else None,
              music_gap_rise_db=round(float(np.median(ms[gaps]) - np.median(ms[both])), 1) if gaps.sum() and both.sum() else None,
              music_present_pct=round(float((has_music & sl).mean() * 100), 1),
              music_dropped_pct=round(float(low.mean() * 100), 1),
              drops_per_min=round(len(drops) / L, 2), sfx_like_per_min=round(len(ev) / L, 2))
    res = dict(video=b, levels=lv, drops=drops, sfx_like=ev)
    json.dump(res, open(f"{out}/{b}.json", "w"), indent=1)
    rows = int(np.ceil(t[-1] / 120)); fig, ax = plt.subplots(rows, 1, figsize=(22, 2.2 * rows), squeeze=False)
    for r in range(rows):
        a = ax[r][0]; s = slice(int(r * 120 * FPS), int((r + 1) * 120 * FPS))
        a.plot(t[s], vd[s], color="tab:blue", lw=0.4, alpha=0.6, label="voice"); a.plot(t[s], ms[s], color="tab:red", lw=0.6, label="music")
        for dr in drops:
            if r * 120 <= dr["start_s"] < (r + 1) * 120: a.axvspan(dr["start_s"], dr["start_s"] + dr["dur_s"], color="k", alpha=0.15)
        for e in ev:
            if r * 120 <= e["t_s"] < (r + 1) * 120: a.axvline(e["t_s"], color="orange", lw=0.8)
        a.set_xlim(r * 120, (r + 1) * 120); a.set_ylim(-75, 0); a.set_xticks(np.arange(r * 120, (r + 1) * 120 + 1, 5)); a.tick_params(labelsize=6); a.grid(alpha=0.3)
    ax[0][0].legend(loc="upper right", fontsize=7); ax[0][0].set_title(f"{b}: voice (blue), music (red), music drops (grey), SFX-like (orange)")
    plt.tight_layout(); plt.savefig(f"{out}/../plots/{b}_timeline.png", dpi=60); plt.close()
    print(b, json.dumps(lv))

if __name__ == "__main__":
    run(*sys.argv[1:6])
