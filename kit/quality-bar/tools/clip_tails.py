#!/usr/bin/env python3
"""Is anyone in a clip cut off as they finish? Seconds between the last loud sound of each talking clip and our cut.

    python3 clip_tails.py timeline.json public/ [--min 0.45]

For every segment with clipAudio: the last moment within 12 dB of the clip's loud level, against the segment's end.
SHORT = under --min seconds of air: the speaker or caster is probably cut, or the cut lands on the last word. It reads
level, not words, so a loud crowd or game sound up to the cut also reads SHORT: listen, or use caster_words.py to see
where the sentence ends. A list for the ear, not a gate (always exits 0, except 1 when a clip file is missing).
Needs: ffmpeg, numpy."""
import argparse, json, os, subprocess, sys
import numpy as np
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('timeline'); ap.add_argument('public_dir'); ap.add_argument('--min', type=float, default=0.45)
a = ap.parse_args(); T = json.load(open(a.timeline)); F = T.get('fps', 30); SR = 16000; n = short = missing = 0
for s in T['segs']:
    ca = s.get('clipAudio')
    if not ca: continue
    p = os.path.join(a.public_dir, ca['src'])
    if not os.path.exists(p): print(f"NO FILE {s['id']}: {ca['src']}"); missing += 1; continue
    d = min(s['dur'], ca.get('aDur') or s['dur']) / F
    o = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f"{ca['start']:.3f}", '-t', f'{d:.3f}', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(o, np.int16).astype(float)
    if len(x) < SR // 2: continue
    w = SR // 20; e = np.array([np.sqrt((x[i:i + w] ** 2).mean() + 1e-9) for i in range(0, len(x) - w + 1, w)])
    db = 20 * np.log10(e + 1e-9); idx = np.where(db > np.percentile(db, 90) - 12)[0]
    last = (idx[-1] + 1) * 0.05 if len(idx) else 0; t = s['from'] / F; n += 1; sh = d - last < a.min; short += sh
    print(f"{int(t//60)}:{t%60:05.2f} {s['kind']:7} {s['id']:8} dur {d:5.2f} last loud {last:5.2f} tail {max(0, d-last):4.2f} {'SHORT' if sh else '     '} {os.path.basename(ca['src'])[:60]}")
print(f'{n} clips with sound, {short} SHORT, {missing} files missing'); sys.exit(1 if missing else 0)
