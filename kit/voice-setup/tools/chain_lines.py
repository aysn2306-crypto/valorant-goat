#!/usr/bin/env python3
"""The PD300X voice chain on a folder of voice lines, with ONE gain for the whole track (so lines keep their balance).

    python3 chain_lines.py in_dir out_dir [--target -22.4]

Every in_dir/*.wav goes through AF (light EQ, 2:1 compression, de-esser, limiter), then all lines together are set to
--target LUFS. Writes 48 kHz mono float WAVs and out_dir/chain.json with the gain, which rerecord_intake.py needs so a
later re-record gets exactly the same chain and gain. -22.4 is where the voice sat in a mix that is mastered to -14
afterwards; it is not a delivery level (chain.sh is the one that ends at -14).
The EQ was set on a 15 Dec 2026 take of the Maono PD300X against an approved voice track (chain.sh was tuned on the
older Seiren mic). A new mic, room or gain setting needs new numbers: compare with spec.py first.
Needs: ffmpeg, numpy, soundfile, pyloudnorm."""
import argparse, glob, json, os, subprocess, sys
import numpy as np, soundfile as sf
SR = 48000
AF = ("highpass=f=70:poles=2,"
      "equalizer=f=800:t=q:w=1.2:g=-4,"
      "equalizer=f=4200:t=q:w=0.9:g=-2,"
      "equalizer=f=8000:t=q:w=1.5:g=1.5,"
      "deesser=i=0.2:m=0.5:f=0.5,"
      "acompressor=threshold=-26dB:ratio=2:attack=10:release=150:makeup=1dB:knee=6,"
      "alimiter=limit=0.89:attack=3:release=50:level=disabled")

def af(x):
    """the chain on a mono 48 kHz array, before the gain"""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'volume=-3dB,' + AF,
                        '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], input=np.asarray(x, np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()

def main():
    import pyloudnorm as pyln
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('in_dir'); ap.add_argument('out_dir'); ap.add_argument('--target', type=float, default=-22.4)
    a = ap.parse_args()
    files = sorted(glob.glob(os.path.join(a.in_dir, '*.wav')))
    if not files: sys.exit(f'chain_lines: no .wav in {a.in_dir}')
    if os.path.abspath(a.in_dir) == os.path.abspath(a.out_dir): sys.exit('chain_lines: out_dir must not be in_dir')
    os.makedirs(a.out_dir, exist_ok=True); outs = {}
    for f in files:
        y = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        outs[os.path.basename(f)] = af(np.frombuffer(y, np.float32))
    allv = np.concatenate(list(outs.values()))
    L = pyln.Meter(SR).integrated_loudness(allv.astype(np.float64)); gdb = a.target - L; g = 10 ** (gdb / 20)
    for k, v in outs.items(): sf.write(os.path.join(a.out_dir, k), (v * g).astype(np.float32), SR, subtype='FLOAT')
    pk = float(np.abs(allv * g).max())
    json.dump(dict(gain_db=round(gdb, 4), target_lufs=a.target, lines=len(outs), af=AF), open(os.path.join(a.out_dir, 'chain.json'), 'w'), indent=1)
    print(f'chain: {len(outs)} lines, track {L:.1f} LUFS -> {a.target} (gain {gdb:+.2f} dB), peak {pk:.3f}')
    if pk > 1: print('WARNING: peak over 1.0 (kept as float; the master limiter must catch it)')

if __name__ == '__main__': main()
