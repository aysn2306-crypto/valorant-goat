#!/usr/bin/env python3
"""Turn down breaths and mouth clicks in the pauses of a finished voice track, without touching the words.

    python3 breath_pass.py voice.wav words.json out.wav [--db -10] [--click-db -8] [--at 12.4,63.0]

words.json: a list of words, {"w","t0","t1"} in seconds of voice.wav, or a Scribe JSON ({"words":[{text,start,end,type}]}).
Every pause of 0.10 s or more between two words is lowered by --db with 15 ms ramps, from where the last word has died
away to 80 ms before the next word starts (its H or breathy onset stays). Inside it, 1 ms peaks 14 dB over their
surroundings (mouth clicks) go down by --click-db more. --at limits it to the pauses that hold those times.
The thresholds (-35 dBFS = speech, -55 = gone) fit a chained voice at about -22 LUFS: run it after chain_lines.py, and
it warns when the input is far from that. Words come out sample for sample the same, except that the
ramp can start in the last 15 ms before a word's marked end.
Needs: numpy, soundfile, pyloudnorm."""
import argparse, json, sys
import numpy as np, soundfile as sf
SR = 48000; H = 240                                                # 5 ms frames

def _cos_env(n, a0, a1, r0, r1, gdb):
    g = np.ones(n, np.float32); lo = 10 ** (gdb / 20); g[a0:a1] = lo
    if r0: g[a0 - r0:a0] = lo + (1 - lo) * (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, r0)))
    if r1: g[a1:a1 + r1] = lo + (1 - lo) * (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, r1)))
    return g

def breath_pass(y, words, db=-10.0, click_db=-8.0, at=None, log=None):
    """y mono 48 kHz float32 (changed in place), words [(t0, t1), ...] in order -> (y, pauses lowered, clicks lowered)"""
    nfr = len(y) // H; e = 20 * np.log10(np.sqrt((y[:nfr * H].reshape(nfr, H) ** 2).mean(1)) + 1e-9)
    n_p = n_c = 0
    for (p0, p1), (q0, q1) in zip(words, words[1:]):
        if q0 - p1 < 0.10: continue
        if at is not None and not any(p1 - 0.15 <= t <= q0 + 0.15 for t in at): continue
        a, b = int(round(p1 / 0.005)), int(round(q0 / 0.005))
        on = next((k for k in range(max(a, b - 30), min(nfr, b + 20)) if e[k] > -35), b)      # next word is voiced
        de = next((k for k in range(a, min(on, a + 30)) if e[k] < -55), a + 8)                # last word has died away
        lo, hi = de * H, (on - 16) * H
        if hi - lo < int(0.03 * SR): continue
        r = int(0.015 * SR)
        if lo - r < 0 or hi + r > len(y): continue
        y[lo - r:hi + r] *= _cos_env(hi - lo + 2 * r, r, hi - lo + r, r, r, db); n_p += 1; nc = 0
        c0, c1 = lo, max(lo, (on - 6) * H); seg = np.abs(y[c0:c1]); m = len(seg) // 48 * 48
        env = seg[:m].reshape(-1, 48).max(1) if m else np.zeros(0)
        for i in range(len(env)):
            nb = np.median(env[max(0, i - 10):i + 10]) + 1e-9
            if env[i] / nb > 10 ** (14 / 20) and env[i] * 10 ** (10 / 20) > 10 ** (-45 / 20):
                s0 = c0 + i * 48; w0, w1 = max(c0, s0 - 384), min(c1, s0 + 432); rr = 96
                if w0 - rr >= 0 and w1 + rr <= len(y):
                    y[w0 - rr:w1 + rr] *= _cos_env(w1 - w0 + 2 * rr, rr, w1 - w0 + rr, rr, rr, click_db); nc += 1
        n_c += nc
        if log is not None: log.append((lo / SR, hi / SR, nc))
    return y, n_p, n_c

def load_words(p):
    d = json.load(open(p)); d = d['words'] if isinstance(d, dict) else d
    return [(w['t0'], w['t1']) if 't0' in w else (w['start'], w['end']) for w in d if w.get('type', 'word') == 'word']

def main():
    import pyloudnorm as pyln
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('voice'); ap.add_argument('words'); ap.add_argument('out')
    ap.add_argument('--db', type=float, default=-10.0); ap.add_argument('--click-db', type=float, default=-8.0)
    ap.add_argument('--at', help='comma list of seconds: only the pauses holding these times')
    a = ap.parse_args()
    x, sr = sf.read(a.voice, dtype='float32', always_2d=True)
    if sr != SR: sys.exit(f'breath_pass: {a.voice} is {sr} Hz, needs 48000')
    if x.shape[1] > 1 and np.abs(x - x[:, :1]).max() > 0: sys.exit('breath_pass: channels differ; give a voice-only (mono or dual mono) track')
    W = sorted(load_words(a.words)); y = x[:, 0].copy()
    L = pyln.Meter(SR).integrated_loudness(y.astype(np.float64))
    if not -27 < L < -17: print(f'WARNING: {L:.1f} LUFS; the thresholds expect about -22. Chain the voice first.')
    log = []; y, n_p, n_c = breath_pass(y, W, a.db, a.click_db, [float(t) for t in a.at.split(',')] if a.at else None, log)
    sf.write(a.out, y, SR, subtype='FLOAT')
    for s, e, c in log: print(f'{int(s//60)}:{s%60:06.3f}-{int(e//60)}:{e%60:06.3f} {a.db:+.0f} dB' + (f', {c} click peaks {a.click_db:+.0f} dB more' if c else ''))
    print(f'{n_p} pauses lowered, {n_c} click peaks')

if __name__ == '__main__': main()
