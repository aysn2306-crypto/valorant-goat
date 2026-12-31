#!/usr/bin/env python3
"""Put sounds on the movements of a picture. Everything is in one cue file; needs numpy, scipy, ffmpeg.

  mix.py cues.json --out mix [--video picture.mp4]

Writes mix_with.wav, mix_without.wav, mix_fx.wav (effects only) and, with --video, both as mp4. The voice is the same in both.
Cue file (references/example-cues.json is the one ay liked):
  "duration": seconds, "fps": 30, "base": the voice and music (wav or video; leave out if there is none)
  "sounds": {"page": {"file": "raw/x.wav", "from": 5.38, "to": 5.92}}
  "cues": [{"sound": "page", "at": 2.95, "db": -25, "why": "page sweeps across the middle"}]
Per cue: "at" (or "frame") = when the LOUDEST instant lands: a whoosh, a page, a snap. "start_at" = its first sample: a crash or a boom, which is
  loud from the start and must never be heard before the thing hits. "end_at" = its last sample. The table shows when each is first heard.
  "db" = its loudest 20 ms, or "under_voice": 12 = that far under the loud moments of the voice.
  optional: "semitones", "pan" -1 to 1 or [from, to], "lowpass", "highpass", "room" 0 to 1, "fade_in", "fade_out", "swell" (grows, 1.6)."""
import argparse, json, os, subprocess, sys
import numpy as np
import scipy.io.wavfile as wavfile
import scipy.signal as sg
from scipy.ndimage import maximum_filter1d, uniform_filter1d

SR = 48000
KEYS = {"sound", "at", "frame", "end_at", "start_at", "db", "under_voice", "why", "semitones", "pan", "lowpass", "highpass",
        "room", "fade_in", "fade_out", "swell"}


def load(path, a=None, b=None):
    cut = [] if a is None else ["-ss", str(a)]
    cut += [] if b is None else ["-t", str(b - (a or 0))]
    r = subprocess.run(["ffmpeg", "-v", "error", *cut, "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        sys.exit(f"cannot read {path}: {r.stderr.decode()[:200]}")
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def rms(x, win=.02):
    n = max(1, int(win * SR))
    return np.sqrt(np.convolve((x ** 2).mean(1), np.ones(n) / n, "same"))


def limit(x, ceiling):
    """look-ahead limiter: 3 ms ahead, 60 ms release"""
    L = int(.003 * SR)
    g = np.minimum(1, ceiling / np.maximum(maximum_filter1d(np.abs(x).max(1), 2 * L + 1), 1e-9))
    r, q, k = np.ones_like(g), 1., np.exp(-1 / (.06 * SR))
    for i in range(len(g)):
        q = min(g[i], 1 - (1 - q) * k)
        r[i] = q
    return (x * uniform_filter1d(r, L)[:, None]).astype(np.float32)


def shape(x, c):
    if "swell" in c:
        u = np.linspace(0, 1, len(x))[:, None]
        x = x / (rms(x, .15)[:, None] + .02) * (.03 + .97 * u ** c["swell"])
    if c.get("semitones"):
        t = np.arange(0, len(x), 2 ** (c["semitones"] / 12))
        x = np.stack([np.interp(t, np.arange(len(x)), x[:, k]) for k in (0, 1)], 1)
    for key, kind in (("lowpass", "lp"), ("highpass", "hp")):
        if c.get(key):
            x = sg.sosfilt(sg.butter(2, c[key], kind, fs=SR, output="sos"), x, axis=0)
    return x


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cues")
    ap.add_argument("--out", default="mix")
    ap.add_argument("--video")
    a = ap.parse_args()
    J = json.load(open(a.cues))
    here = os.path.dirname(os.path.abspath(a.cues))
    find = lambda p: p if os.path.isabs(p) else os.path.join(here, p)
    N = int(J["duration"] * SR)
    fps = J.get("fps", 30)
    base = np.zeros((N, 2), np.float32)
    voice = None
    if J.get("base"):
        b = load(find(J["base"]))[:N]
        base[:len(b)] = b
        if len(b) < N:
            f = min(int(.05 * SR), len(b))
            base[len(b) - f:len(b)] *= np.linspace(1, 0, f)[:, None]
        voice = np.percentile(20 * np.log10(rms(b, .1) + 1e-9), 90)
        print(f"voice, loud moments: {voice:.1f} dB")
    fx, room = np.zeros((N, 2)), np.zeros((N, 2))
    cache, bad = {}, 0
    print("  heard loudest      level")
    for c in J["cues"]:
        name = c["sound"]
        if set(c) - KEYS:
            sys.exit(f"unknown setting {sorted(set(c) - KEYS)} in cue '{c.get('why', name)}'")
        if name not in cache:
            s = J["sounds"][name]
            cache[name] = load(find(s["file"]), s.get("from"), s.get("to"))
        if "under_voice" in c and voice is None:
            sys.exit("under_voice needs a base with the voice in it")
        db = c["db"] if "db" in c else voice - c["under_voice"]
        x = shape(cache[name].copy(), c)
        n = len(x)
        fi, fo = min(int(c.get("fade_in", .004) * SR), n), min(int(c.get("fade_out", .03) * SR), n)
        x[:fi] *= np.linspace(0, 1, fi)[:, None]
        x[n - fo:] *= np.linspace(1, 0, fo)[:, None]
        e = rms(x)                                             # after the fades, so "loudest" is what is really heard
        x = x * 10 ** (db / 20) / max(e.max(), 1e-9)
        p = c.get("pan", 0)
        th = ((np.linspace(p[0], p[1], n) if isinstance(p, list) else np.full(n, float(p))) + 1) * np.pi / 4
        x = x * np.stack([np.cos(th), np.sin(th)], 1) * 2 ** .5
        at = c["frame"] / fps if "frame" in c else c.get("at")
        if "end_at" in c:
            i = int(c["end_at"] * SR) - n
        elif "start_at" in c:
            i = int(c["start_at"] * SR)
        elif at is not None:
            i = int(at * SR) - int(e.argmax())
        else:
            sys.exit(f"cue '{c.get('why', name)}' has no time: at, frame, start_at or end_at")
        s, i = max(0, -i), max(i, 0)
        m = min(n - s, N - i)
        note = ""
        if m <= 0:
            sys.exit(f"cue '{c.get('why', name)}' lies outside the {J['duration']} s")
        if s:
            note, bad = f"  ! its first {s / SR:.2f} s fall before the start", bad + 1
        if voice is not None and db > voice:
            note, bad = note + "  ! louder than the voice", bad + 1
        fx[i:i + m] += x[s:s + m]
        room[i:i + m] += x[s:s + m] * c.get("room", 0)
        first = int(np.argmax(e > e.max() * .1))
        print(f"{(i - s + first) / SR:7.2f} {(i - s + int(e.argmax())) / SR:7.2f} s  {db:6.1f} dB  {name:14s} {c.get('why', '')}{note}")
    if room.any():
        r = np.random.default_rng(1)
        k = int(1.3 * SR)
        ir = r.normal(0, 1, (k, 2)) * np.exp(-np.arange(k) / SR / .24)[:, None]
        ir = sg.sosfilt(sg.butter(2, [180, 6000], "bp", fs=SR, output="sos"), ir, axis=0)
        ir /= np.sqrt((ir ** 2).sum(0))
        fx += np.stack([sg.fftconvolve(room[:, k], ir[:, k])[:N] for k in (0, 1)], 1)
    f = min(int(.6 * SR), N)
    fx[-f:] *= np.linspace(1, 0, f)[:, None]
    fx = limit(fx, .55)
    for tag, x in (("with", limit(base + fx, .86)), ("without", limit(base, .86)), ("fx", fx)):
        wavfile.write(f"{a.out}_{tag}.wav", SR, x)
        if a.video and tag != "fx":
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-i", f"{a.out}_{tag}.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                            "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"{a.out}_{tag}.mp4"], check=True)
    print(f"{len(J['cues'])} cues, {bad} warnings -> {a.out}_with, _without, _fx")


main()
