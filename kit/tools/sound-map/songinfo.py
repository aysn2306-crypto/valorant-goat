#!/usr/bin/env python3
"""Map a song before placing it: tempo, bar starts, loudness and drum energy per bar, so GPT's by-ear seconds can be
snapped to bar lines (a jump or a cut lands on a downbeat) and its "peak" / "thin section" checked against the levels.
usage: python3 songinfo.py song.mp3 [--snap 12.0 39.0 ...]   (prints the nearest bar start for each second)
Bars are 4 beats from librosa's beat track; the downbeat phase is the one whose bar starts carry the most onset energy.
"""
import sys, numpy as np, librosa
path = sys.argv[1]
snap = [float(x) for x in sys.argv[sys.argv.index("--snap") + 1:]] if "--snap" in sys.argv else []
y, sr = librosa.load(path, sr=22050, mono=True)
dur = len(y) / sr
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="frames")
bt = librosa.frames_to_time(beats, sr=sr)
onset = librosa.onset.onset_strength(y=y, sr=sr)
phase = max(range(4), key=lambda p: onset[beats[p::4]].mean() if len(beats[p::4]) else 0)
bars = bt[phase::4]
H = librosa.effects.percussive(y)
def db(x): return 10 * np.log10(np.mean(x ** 2) + 1e-12)
print(f"{path.split('/')[-1]}: {dur:.1f} s, tempo {float(np.atleast_1d(tempo)[0]):.1f} BPM, bar {np.median(np.diff(bars)):.2f} s, {len(bars)} bars")
print(" bar   start   level  drums")
for i, a in enumerate(bars):
    b = bars[i + 1] if i + 1 < len(bars) else dur
    s0, s1 = int(a * sr), int(b * sr)
    print(f"{i+1:4d} {a:7.2f} {db(y[s0:s1]):7.1f} {db(H[s0:s1]):6.1f}")
for s in snap:
    k = int(np.argmin(np.abs(bars - s)))
    print(f"snap {s:.2f} -> bar {k+1} at {bars[k]:.2f} ({bars[k]-s:+.2f} s)")
