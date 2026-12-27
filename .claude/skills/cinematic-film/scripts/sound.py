"""sound.py: sound for a film, made from nothing: no recordings, no licence questions. Every sound is a function, Mix lays them on the clock.

    from sound import *
    m = Mix(9.0)
    m.put('wind', 0, air(4, 60, 500, .5), -18)          name, second, sound, loudness in dB, pan=-1..1
    m.hole(2.90, 2.99)                                  a tiny silence BEFORE a hit makes the hit bigger
    boom(m, 3.0)
    m.save('film.wav')

Own recordings or CC0 files can be mixed in with load('file.mp3'). Claude can't hear: say the sound was measured, not listened to."""
import subprocess

import numpy as np

SR = 48000
rng = np.random.default_rng(11)


def _t(d):
    return np.arange(int(d * SR)) / SR


def _norm(x):
    return x / (np.abs(x).max() + 1e-12)


def cutoff(x, lo=None, hi=None, soft=2):
    """keeps lo to hi Hz"""
    n = len(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    k = np.ones_like(f)
    if lo:
        k *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * soft))
    if hi:
        k *= 1 / np.sqrt(1 + (f / hi) ** (2 * soft))
    return np.fft.irfft(np.fft.rfft(x) * k, n)


def shape(x, fi=0.002, fo=0.05):
    x = x.copy()
    a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR)))
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b) ** 1.5
    return x


def load(file, start=0, length=None, rate=1.0, lo=None, hi=None, fi=0.002, fo=0.06):
    """a recording; rate below 1 is slower and deeper: nearly every big sound is a small one played slowly"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", file, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)[int(start * SR) : None if length is None else int((start + length) * SR)]
    if rate != 1:
        x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    return _norm(shape(cutoff(x, lo, hi), fi, fo))


def thump(f0=120, f1=38, d=0.5, k=0.05):
    """weight: a low tone that drops. f0 to f1 Hz"""
    t = _t(d)
    return shape(np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / k)) / SR) * np.exp(-5 * t / d), 0.001, 0.02)


def air(d, lo, hi, peak=0.6):
    """wind, a rush, something passing: loudest at peak (0..1). peak=.97 = sucked in, peak=.1 = blown out"""
    n = int(d * SR)
    u = np.linspace(0, 1, n)
    return _norm(cutoff(rng.standard_normal(n), lo, hi) * np.where(u < peak, (u / peak) ** 2.5, ((1 - u) / (1 - peak + 1e-9)) ** 1.5))


def sweep(f0, f1, d, wobble=0.0, dirt=0.5, fi=0.02, fo=0.08):
    """a tone that slides, with grit"""
    t = _t(d)
    p = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d) * (1 + wobble * np.sin(2 * np.pi * 31 * t))) / SR
    x = np.sin(p) + dirt * np.sign(np.sin(p * 1.003)) * 0.5 + 0.3 * np.sin(2.01 * p)
    return shape(cutoff(x, None, min(9000, 6 * max(f0, f1))), fi, fo) / 2


def ring(partials, d):
    """metal, glass, a star: [(Hz, loudness, seconds until it is a third as loud), ...]"""
    t = _t(d)
    return shape(_norm(sum(a * np.sin(2 * np.pi * f * t + i) * np.exp(-t / q) for i, (f, a, q) in enumerate(partials))), 0.0005, 0.03)


def pad(d, notes, hi=900, fi=0.6, fo=0.8, breathe=0.25):
    """held chord under a scene, notes in Hz"""
    t = _t(d)
    x = sum(np.sin(2 * np.pi * f * t * (1 + 0.0015 * q) + q * 2 + 0.6 * np.sin(2 * np.pi * (0.21 + 0.07 * q) * t)) + 0.22 * np.sign(np.sin(2 * np.pi * f * 1.003 * (1 + 0.001 * q) * t + q)) for f in notes for q in range(3))
    return _norm(shape(cutoff(x, 30, hi) * (1 - breathe + breathe * np.sin(2 * np.pi * 0.8 * t)), fi, fo))


def crackle(d=0.4, lo=300, hi=5000, seed=0, grain=90):
    """stone, wood or ice that breaks: noise chopped by random gates"""
    r = np.random.default_rng(seed)
    n = int(d * SR)
    g = np.repeat(r.random(n // grain + 1) ** 6, grain)[:n]
    return _norm(shape(cutoff(r.standard_normal(n) * g, lo, hi) * np.exp(-_t(d)[:n] / (d * 0.4)), 0.001, 0.04))


def backwards(x):
    return x[::-1].copy()


class Mix:
    def __init__(self, seconds):
        self.x, self.log = np.zeros((int(seconds * SR), 2)), []

    def put(self, name, t, x, db, pan=0.0):
        i = int(t * SR)
        if i < 0:
            x, i = x[-i:], 0
        x = x[: max(0, len(self.x) - i)] * 10 ** (db / 20)
        a = (pan + 1) * np.pi / 4
        self.x[i : i + len(x), 0] += x * np.cos(a)
        self.x[i : i + len(x), 1] += x * np.sin(a)
        self.log.append((round(t, 3), name, db))
        return self

    def hole(self, a, b, left=0.05):
        self.x[int(a * SR) : int(b * SR)] *= left
        return self

    def save(self, file, loud=-18.0, peak=-1.4):
        """loud: LUFS aimed at. Lows get overtones, so a phone speaker plays them too"""
        x = self.x / max(1e-9, np.abs(self.x).max() / 1.4)
        low = np.stack([cutoff(x[:, c], None, 150) for c in (0, 1)], 1)
        low = np.tanh(low * 5) + 0.35 * np.abs(np.tanh(low * 5))
        x = np.tanh((x + 0.45 * np.stack([cutoff(low[:, c], 170, 900) for c in (0, 1)], 1)) * 1.1)
        x *= 10 ** (peak / 20) / np.abs(x).max()
        x[-int(0.03 * SR) :] *= np.linspace(1, 0, int(0.03 * SR))[:, None]
        for _ in range(3):  # louder or softer until it measures right, peaks rounded off, never clipped
            self._write(file, x)
            now = lufs(file)
            if abs(now - loud) < 0.4:
                break
            top = 10 ** (peak / 20)
            x = np.tanh(x * 10 ** ((loud - now) / 20) / top) * top if now < loud else x * 10 ** ((loud - now) / 20)
        self._write(file, x)
        print(file, "%.1f s, %d sounds, %.1f LUFS, peak %.1f dB" % (len(x) / SR, len(self.log), lufs(file), 20 * np.log10(np.abs(x).max())))

    @staticmethod
    def _write(file, x):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", file], input=x.astype(np.float32).tobytes(), check=True)


def lufs(file):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", file, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e.rsplit("I:", 1)[1].split("LUFS")[0])


def boom(m, t, db=0.0, long=1.0):
    """one big hit in five layers: crack, weight, body, tail, dust"""
    m.put("crack", t, crackle(0.12, 700, 9000, 3, 40), db - 7)
    m.put("weight", t, thump(125, 36, 0.9 * long, 0.06), db - 1)
    m.put("body", t, _norm(cutoff(rng.standard_normal(int(0.7 * long * SR)), 50, 1400) * np.exp(-_t(0.7 * long) / (0.13 * long))), db - 7)
    m.put("tail", t, _norm(cutoff(rng.standard_normal(int(2.6 * long * SR)), 28, 220) * np.exp(-_t(2.6 * long) / (0.7 * long))), db - 9)
    m.put("dust", t + 0.05, air(1.6 * long, 900, 7000, 0.05), db - 22)
