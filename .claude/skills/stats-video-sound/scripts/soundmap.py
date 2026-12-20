#!/usr/bin/env python3
"""Whole-video sound map from a voice/music split (audio-separator Kim_Vocal_2): every song/section change, music
drop, silence, voice-over-bed level, per chapter. Same method for a reference (MOCH) and our draft, so they compare.
usage: soundmap.py mix.wav vocals.wav music.wav chapters.json out.md [label]
chapters.json = [[start_s, "title"], ...] or [{"start":..,"title":..}]
Definitions (measured, 0.1 s hop):
- bed = the music/instrumental stem (includes game sound and crowd). voice = vocal stem (narration + clip speech).
- music change = peak of a chroma+MFCC novelty curve on the bed (16 s checkerboard kernel), at least 20 s apart,
  top peaks only (strength >= 0.35 of the max): song changes and big section changes.
- drop = bed falls >= 12 dB under its own median of the previous 8 s and stays down >= 0.5 s.
- silence = whole mix under -50 dBFS for >= 0.4 s.
- voice over bed = median over 0.4 s blocks where the voice is within 15 dB of its local max.
"""
import sys, json, numpy as np, librosa, soundfile as sf
mixp, vocp, musp, chp, outp = sys.argv[1:6]; label = sys.argv[6] if len(sys.argv) > 6 else mixp
SR = 22050; HOP = 2205   # 0.1 s
def load(p): y, _ = librosa.load(p, sr=SR, mono=True); return y
mix, voc, mus = load(mixp), load(vocp), load(musp)
n = min(len(mix), len(voc), len(mus)); mix, voc, mus = mix[:n], voc[:n], mus[:n]
def rmsdb(y): return 20 * np.log10(librosa.feature.rms(y=y, frame_length=HOP * 2, hop_length=HOP)[0] + 1e-9)
M, V, B = rmsdb(mix), rmsdb(voc), rmsdb(mus)
t = np.arange(len(M)) * 0.1
# novelty on the bed
C = librosa.feature.chroma_cqt(y=mus, sr=SR, hop_length=HOP * 5)            # 0.5 s hop
F = librosa.feature.mfcc(y=mus, sr=SR, n_mfcc=13, hop_length=HOP * 5)
X = np.vstack([librosa.util.normalize(C, axis=0), librosa.util.normalize(F, axis=1)])
S = np.dot(X.T, X) / (np.linalg.norm(X, axis=0)[:, None] * np.linalg.norm(X, axis=0)[None, :] + 1e-9)
L = 32; g = np.outer(np.r_[-np.ones(L), np.ones(L)], np.r_[-np.ones(L), np.ones(L)]) * -1
win = np.outer(np.hanning(2 * L), np.hanning(2 * L)); K = g * win
nov = np.zeros(S.shape[0])
for i in range(L, S.shape[0] - L): nov[i] = np.sum(S[i - L:i + L, i - L:i + L] * K)
nov = np.maximum(nov, 0); nov /= nov.max() + 1e-9
pk = librosa.util.peak_pick(nov, pre_max=20, post_max=20, pre_avg=20, post_avg=20, delta=0.05, wait=40)
changes = [(p * 0.5, nov[p]) for p in pk if nov[p] >= 0.35]
# drops
drops = []; i = 80
while i < len(B):
    ref = np.median(B[i - 80:i])
    if ref > -60 and B[i] < ref - 12:
        j = i
        while j < len(B) and B[j] < ref - 12: j += 1
        if j - i >= 5: drops.append((t[i], (j - i) / 10, ref - np.median(B[i:j])))
        i = j
    i += 1
sil = []; i = 0
while i < len(M):
    if M[i] < -50:
        j = i
        while j < len(M) and M[j] < -50: j += 1
        if j - i >= 4: sil.append((t[i], (j - i) / 10))
        i = j
    i += 1
def vob(a, b):
    i0, i1 = int(a * 10), int(b * 10); v, m = V[i0:i1], B[i0:i1]
    if len(v) < 8: return None
    vb = v.reshape(-1)[: (len(v) // 4) * 4].reshape(-1, 4).mean(1); mb = m[: (len(m) // 4) * 4].reshape(-1, 4).mean(1)
    k = vb > np.percentile(vb, 90) - 15
    d = (vb - mb)[k & (mb > -70)]
    return float(np.median(d)) if len(d) else None
chs = [(c["start"], c["title"]) if isinstance(c, dict) else tuple(c) for c in json.load(open(chp))]; dur = n / SR
def ts(s): return f"{int(s // 60)}:{s % 60:04.1f}"
out = [f"# Sound map: {label}", "", f"Duration {ts(dur)}. Method in draft12/code/d1212/soundmap.py (voice/music split: audio-separator Kim_Vocal_2).", "",
       "## Per chapter", "", "| chapter | start | length | music changes | drops | silences >=0.4 s | voice over bed (dB) | bed spread (dB, p90-p10) | bed under 45 dB down (% of time) |", "|---|---|---|---|---|---|---|---|---|"]
tot = dict(ch=0, dr=0, si=0)
for k, (a, title) in enumerate(chs):
    b = chs[k + 1][0] if k + 1 < len(chs) else dur
    nc = sum(1 for x, _ in changes if a <= x < b); nd = sum(1 for x, _, _ in drops if a <= x < b); ns = sum(1 for x, _ in sil if a <= x < b)
    bb = B[int(a * 10):int(b * 10)]; spread = np.percentile(bb, 90) - np.percentile(bb, 10)
    vv = vob(a, b); quiet = 100 * np.mean(bb < np.percentile(B, 95) - 45)
    vs = f"{vv:.1f}" if vv is not None else "-"
    out.append(f"| {title} | {ts(a)} | {b - a:.0f} s | {nc} | {nd} | {ns} | {vs} | {spread:.1f} | {quiet:.0f} |")
mins = dur / 60
out += ["", f"Totals: {len(changes)} music changes ({len(changes) / mins:.2f} a minute), {len(drops)} drops ({len(drops) / mins:.2f} a minute), "
        f"{len(sil)} silences ({sum(d for _, d in sil):.1f} s), voice over bed whole video {vob(0, dur):.1f} dB.", "",
        "## Every event (time, what, detail)", ""]
ev = [(x, "music change", f"novelty {s:.2f}") for x, s in changes] + [(x, "drop", f"{d:.1f} s, bed down {dd:.0f} dB") for x, d, dd in drops] + \
     [(x, "silence", f"{d:.1f} s") for x, d in sil]
for x, w, d in sorted(ev): out.append(f"- {ts(x)} {w}: {d}")
open(outp, "w").write("\n".join(out) + "\n")
np.savez(outp.replace(".md", ".npz"), t=t, mix=M, voice=V, bed=B, nov=nov)
print("\n".join(out[:40]))
