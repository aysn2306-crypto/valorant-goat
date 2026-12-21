#!/usr/bin/env python3
"""Take a passage out of a finished mix without hearing the music jump.

    python3 stem_cut.py --cuts cuts.json --out outdir vo=vo.wav clip=clip.wav sfx=sfx.wav music=music.wav

Needs the mix as separate stems of the same length (48 kHz). cuts.json: [[start_frame, end_frame], ...] of the picture
frames removed (30 fps, --fps for another); an item may be {"cut": [a, b], "at": {"vo": 680.93}} to take the same
length out of one stem at another second (the voice, when its line runs past the picture cut).
Every stem except the music is cut at the picture cut with a 10 ms crossfade. The music loses the same LENGTH at the
nearest place within +-3 s where the sound before the cut matches the sound after it (50 ms waveform match), 30 ms
crossfade, so the beat carries on. Writes outdir/<stem>.wav (float) and splices.json with each music splice time and its
score: 0.6 or more usually passes unheard; lower, listen there first and widen --span. Cut the picture yourself at the
same frames. Mix afterwards with a FIXED gain (not loudnorm), or everything you didn't touch changes level.
Needs: numpy, soundfile."""
import argparse, json, os, sys
import numpy as np, soundfile as sf
SR = 48000
def splice_cut(a, s, e, x):
    """remove a[s:e] with an x-sample crossfade"""
    f = np.linspace(1, 0, x, dtype=np.float32)[:, None]
    return np.concatenate([a[:s - x], a[s - x:s] * f + a[e - x:e] * (1 - f), a[e:]])
def best_music(m, s, L, span):
    mono = m[:, 0]; w = 2400; best = None
    for c in range(max(w, int(s - span * SR)), min(len(m) - L, int(s + span * SR)), 24):
        A = mono[c - w:c]; B = mono[c + L - w:c + L]
        na, nb = np.sqrt((A * A).sum()) + 1e-9, np.sqrt((B * B).sum()) + 1e-9
        sc = float((A * B).sum() / (na * nb) - abs(20 * np.log10(na / nb)) * 0.05)
        if best is None or sc > best[0]: best = (sc, c)
    return best
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--cuts', required=True); ap.add_argument('--out', required=True); ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--span', type=float, default=3.0); ap.add_argument('--music', default='music', help='name of the stem spliced on the beat')
    ap.add_argument('stems', nargs='+', metavar='name=file.wav'); a = ap.parse_args()
    S = SR / a.fps; cuts = [c if isinstance(c, dict) else dict(cut=c) for c in json.load(open(a.cuts))]
    cuts.sort(key=lambda c: c['cut'][0], reverse=True)                       # from the end, so earlier times stay valid
    if any(p['cut'][0] < q['cut'][1] for p, q in zip(cuts, cuts[1:])) or any(c['cut'][1] <= c['cut'][0] for c in cuts): sys.exit('stem_cut: cuts overlap or are empty')
    P = {}
    for x in a.stems:
        k, f = x.split('=', 1); y, sr = sf.read(f, dtype='float32', always_2d=True)
        if sr != SR: sys.exit(f'stem_cut: {f} is {sr} Hz, needs {SR}')
        P[k] = y
    if len({len(v) for v in P.values()}) > 1: print('WARNING: stems differ in length', {k: len(v) for k, v in P.items()})
    out, log = {}, []
    for k, y in P.items():
        for c in cuts:
            s0, s1 = (int(round(f * S)) for f in c['cut']); L = s1 - s0
            if k == a.music:
                sc, s = best_music(y, s0, L, a.span); y = splice_cut(y, s, s + L, 1440)
                log.append(dict(cut=c['cut'], music_splice_s=round(s / SR, 3), score=round(sc, 3)))
            else:
                s = int(round(c['at'][k] * SR)) if k in c.get('at', {}) else s0
                y = splice_cut(y, s, s + L, 480)
        out[k] = y
    n = min(len(v) for v in out.values()); os.makedirs(a.out, exist_ok=True)
    for k, y in out.items(): sf.write(os.path.join(a.out, f'{k}.wav'), y[:n], SR, subtype='FLOAT')
    json.dump(log, open(os.path.join(a.out, 'splices.json'), 'w'), indent=1)
    for l in log: print(l, '' if l['score'] >= 0.6 else '  LOW: listen here')
    print(f'{len(cuts)} cuts, {len(out)} stems, {n / SR:.2f} s')
if __name__ == '__main__': main()
