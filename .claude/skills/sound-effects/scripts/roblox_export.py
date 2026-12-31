#!/usr/bin/env python3
"""One-shot sound, ready to upload to Roblox: trimmed to its hit, mono, even loudness, 48 kHz ogg. Needs numpy, scipy, ffmpeg.

  roblox_export.py in.wav out.ogg [--from 0.5 --to 1.2] [--stereo] [--swell 0.05] [--semitones -2]

--swell keeps that many seconds before the hit (a whoosh or a riser needs them). Loudest 400 ms at -18 LUFS, peak at most -1 dB.
Prints "peak": the seconds from the start of the file to its loudest instant. Start the sound that much before the hit."""
import argparse, re, subprocess, sys, tempfile
import numpy as np
import scipy.io.wavfile as wavfile

SR = 48000
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("inp")
ap.add_argument("out")
ap.add_argument("--from", dest="a", type=float, default=0)
ap.add_argument("--to", dest="b", type=float)
ap.add_argument("--stereo", action="store_true", help="only for menu sounds, music and ambience")
ap.add_argument("--swell", type=float, default=0)
ap.add_argument("--semitones", type=float, default=0)
o = ap.parse_args()
ch = 2 if o.stereo else 1
cut = ["-ss", str(o.a)] + (["-t", str(o.b - o.a)] if o.b else [])
r = subprocess.run(["ffmpeg", "-v", "error", *cut, "-i", o.inp, "-vn", "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
x = np.frombuffer(r.stdout, np.float32).reshape(-1, ch).astype(np.float64)
if not len(x):
    sys.exit("no sound in that range " + r.stderr.decode()[:200])
if o.semitones:
    t = np.arange(0, len(x), 2 ** (o.semitones / 12))
    x = np.stack([np.interp(t, np.arange(len(x)), x[:, k]) for k in range(ch)], 1)
level = lambda y, n: np.sqrt(np.convolve((y ** 2).mean(1), np.ones(n) / n, "same"))
e = level(x, 240)
start = max(0, int(np.argmax(e > e.max() * .1)) - int((.003 + o.swell) * SR))
loud = np.flatnonzero(level(x, 960) > e.max() * 10 ** (-60 / 20))
x = x[start:loud[-1] + 1]
fi, fo = min(96, len(x)), min(int(.03 * SR), len(x))
x[:fi] *= np.linspace(0, 1, fi)[:, None]
x[-fo:] *= np.linspace(1, 0, fo)[:, None]


def momentary(y):
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        pad = np.zeros((SR // 2, ch))
        wavfile.write(f.name, SR, np.concatenate([pad, y, pad]).astype(np.float32))
        t = subprocess.run(["ffmpeg", "-nostats", "-i", f.name, "-af", "ebur128=metadata=1:framelog=quiet,ametadata=print:key=lavfi.r128.M:file=-",
                            "-f", "null", "-"], capture_output=True, text=True).stdout
    return max(float(v) for v in re.findall(r"r128\.M=(-?[\d.]+)", t))


gain = 10 ** ((-18 - momentary(x)) / 20)
top = 10 ** (-1.5 / 20)
held = np.abs(x * gain).max() > top
x *= min(gain, top / np.abs(x).max())
with tempfile.NamedTemporaryFile(suffix=".wav") as f:
    wavfile.write(f.name, SR, x.astype(np.float32))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f.name, "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "6", o.out], check=True)
print(f"{o.out}: {len(x) / SR:.2f} s, {'stereo' if ch == 2 else 'mono'}, {momentary(x):.1f} LUFS"
      + (" (held down by its peak: turn it up in the game)" if held else "") + f", peak at {int(level(x, 240).argmax()) / SR:.3f} s")
