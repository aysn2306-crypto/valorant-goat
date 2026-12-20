#!/usr/bin/env python3
"""Measure songs (or reference beds cut from a creator's video) side by side, to check a candidate is close to the
reference: tempo, dynamic spread (90th-10th percentile of 1 s loudness), brightness (median spectral centroid),
low-end share (<150 Hz) and drum share (percussive energy from HPSS).
usage: python3 reffeat.py ref1.mp3 cand1.mp3 cand2.mp3 ...     (no args: every *.mp3 in the current folder)
From psych-video/draft12/code/d1212/reffeat.py (14 Dec), made into a CLI."""
import sys, glob, numpy as np, librosa
def feat(p, off=0, dur=None):
    y, sr = librosa.load(p, sr=22050, mono=True, offset=off, duration=dur)
    t = float(np.atleast_1d(librosa.beat.beat_track(y=y, sr=sr)[0])[0])
    rms = librosa.feature.rms(y=y, frame_length=22050, hop_length=22050)[0]; db = 20 * np.log10(rms + 1e-9)
    cen = float(np.median(librosa.feature.spectral_centroid(y=y, sr=sr)))
    S = np.abs(librosa.stft(y, n_fft=2048)); f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    low = float(S[f < 150].sum() / S.sum()); H, P = librosa.effects.hpss(y); perc = float(np.sum(P ** 2) / np.sum(y ** 2))
    return t, np.percentile(db, 90) - np.percentile(db, 10), cen, low, perc
for p in (sys.argv[1:] or sorted(glob.glob('*.mp3'))):
    t, dr, cen, low, perc = feat(p)
    print(f"{p.split('/')[-1][:44]:44s} {t:6.1f} BPM  spread {dr:4.1f} dB  bright {cen:5.0f} Hz  low {low:.2f}  drums {perc:.2f}")
