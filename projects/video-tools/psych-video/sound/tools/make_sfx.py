# Makes the psych video's scratch sound effects from scratch (pure synthesis: no samples, no licence questions).
# usage: python make_sfx.py <out_dir>   -> sting.wav, whoosh-soft.wav, hit-low.wav, tick.wav, heartbeat.wav (48 kHz mono)
# They are a working family for the draft; swap for Sonniss/Freesound CC0 picks later if ay wants, same names and jobs.
import sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; out = sys.argv[1]; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(7)
t = lambda d: np.arange(int(d * SR)) / SR
def lp(x, f): return sosfilt(butter(4, f, "low", fs=SR, output="sos"), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
def verb(x, d=2.0, mix=0.35):
    ir = rng.standard_normal(int(d * SR)) * np.exp(-t(d) * 4.0); ir = lp(ir, 3000); ir /= np.abs(ir).sum() ** 0.5
    w = fftconvolve(x, ir)[: len(x) + len(ir) - 1]; y = np.pad(x, (0, len(w) - len(x)))
    return (1 - mix) * y + mix * w / (np.abs(w).max() + 1e-9) * np.abs(x).max()
def norm(x, db): x = x - x.mean(); return x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)
def fade(x, ms=8): n = int(ms * SR / 1000); x[-n:] *= np.linspace(1, 0, n); return x
# chapter sting: low hit with a falling pitch + soft dark minor chord tail, about 2.8 s
T = t(2.8); f = 55 * np.exp(-T * 3) + 38; hit = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-T * 3.5)
thump = lp(rng.standard_normal(len(T)), 180) * np.exp(-T * 18) * 3
pad = sum(np.sin(2 * np.pi * fr * T) for fr in (110, 130.8, 164.8)) * np.minimum(T / 0.15, 1) * np.exp(-T * 1.6) * 0.18
sting = verb(hit + thump + lp(pad, 1200), 2.2, 0.4)[: int(3.2 * SR)]
sf.write(f"{out}/sting.wav", fade(norm(sting, -6)), SR)
# soft whoosh: band noise sweeping up then fading, 0.7 s
T = t(0.7); n = rng.standard_normal(len(T)); env = np.sin(np.pi * np.clip(T / 0.7, 0, 1)) ** 2
segs = [bp(n[i:i + 1200], 250 + 2200 * (i / len(T)), 900 + 4000 * (i / len(T))) for i in range(0, len(T), 1200)]
sf.write(f"{out}/whoosh-soft.wav", fade(norm(np.concatenate(segs)[: len(T)] * env, -12)), SR)
# low soft hit: 62 Hz body + muffled click, 0.9 s
T = t(0.9); h = np.sin(2 * np.pi * 62 * T) * np.exp(-T * 6) + lp(rng.standard_normal(len(T)), 400) * np.exp(-T * 40) * 0.8
sf.write(f"{out}/hit-low.wav", fade(norm(verb(h, 0.8, 0.2)[: len(T)], -8)), SR)
# tick: short damped 2.2 kHz click, 0.09 s
T = t(0.09); k = np.sin(2 * np.pi * 2200 * T) * np.exp(-T * 90) + bp(rng.standard_normal(len(T)), 3000, 8000) * np.exp(-T * 300) * 0.5
sf.write(f"{out}/tick.wav", fade(norm(k, -14)), SR)
# heartbeat: lub-dub, 1.0 s
T = t(1.0)
def thud(at, a): s = np.clip(T - at, 0, None); return np.sin(2 * np.pi * 48 * s) * np.exp(-s * 22) * (T >= at) * a
sf.write(f"{out}/heartbeat.wav", fade(norm(lp(thud(0, 1) + thud(0.28, 0.7), 150), -8)), SR)
print("ok")
