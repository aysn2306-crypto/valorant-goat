#!/usr/bin/env python3
"""Does the render really carry the right voice file at every line? (a wrong or missing file, not just a quiet spot)

    python3 voice_present.py draft.mp4 timeline.json public/ [--min-corr 0.3]

For every segment with a `vo` file, the render's sound is correlated with that file in 1 s windows (best lag within
+-60 ms). A window where the file is talking but the match is under --min-corr = that voice is not there. voice_gaps.py
only sees that the level dropped; this also catches a line playing ANOTHER line's audio, which has a normal level
(it happened: see src_collisions.py). public/ is the folder the timeline's paths are relative to; a flat folder of the
voice files works too. A re-chained or time-stretched voice in the render lowers the match: compare like with like.
Exit 1 when a line is missing or its file can't be found. Needs: ffmpeg, numpy."""
import argparse, json, os, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('render'); ap.add_argument('timeline'); ap.add_argument('vo_dir'); ap.add_argument('--min-corr', type=float, default=0.3)
a = ap.parse_args()
SR = 8000; T = json.load(open(a.timeline)); FPS = T.get('fps', 30)
def dec(p):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-map', '0:a:0', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode: sys.exit(f'voice_present: cannot read {p}: {r.stderr.decode()[-200:]}')
    return np.frombuffer(r.stdout, np.float32)
X = dec(a.render); bad = n_lines = 0
for s in T['segs']:
    if not s.get('vo'): continue
    n_lines += 1
    p = next((q for q in (os.path.join(a.vo_dir, s['vo']), os.path.join(a.vo_dir, os.path.basename(s['vo']))) if os.path.exists(q)), None)
    if not p: print(f"NO FILE {s['id']}: {s['vo']}"); bad += 1; continue
    v = dec(p); n = min(len(v), int(s.get('voDur', s['dur']) / FPS * SR))
    i0 = int(s['from'] / FPS * SR); W = SR; L = int(0.06 * SR); miss = []
    for k in range(L, n - W - L, W):
        w = v[k:k + W]
        if 20 * np.log10(np.sqrt(np.mean(w ** 2)) + 1e-9) < -35: continue
        best = 0
        for lag in range(-L, L + 1, 8):
            b = X[max(0, i0 + k + lag): i0 + k + lag + W]
            if len(b) < W: continue
            best = max(best, abs(w @ b) / (np.linalg.norm(w) * np.linalg.norm(b) + 1e-9))
        if best < a.min_corr: miss.append(round(s['from'] / FPS + k / SR, 1))
    if miss:
        bad += 1; t = miss[0]
        print(f"MISSING {s['id']}: {len(miss)} s of its voice not in the render, from {int(t//60)}:{t%60:04.1f}")
print(f'{n_lines} voice lines checked, {bad} with missing voice')
sys.exit(1 if bad else 0)
