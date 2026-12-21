#!/usr/bin/env python3
"""Synthetic smoke test for the voice and cut tools (no real voice, no network, about 30 s):
    python3 -I test_voice_tools.py [work folder]
Makes fake "words" (voiced bursts with their own pitch), fake takes, music and a render with numpy and ffmpeg, then runs
chain_lines, breath_pass, rerecord_intake, vo_edit, stem_cut, src_collisions, voice_present and clip_tails on them."""
import json, os, shutil, subprocess, sys, tempfile, zlib
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(os.path.dirname(HERE)); SR = 48000
D = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix='voicetest-'); os.makedirs(D, exist_ok=True)
rng = np.random.default_rng(3); fails = []
def ok(name, cond, note=''):
    print(('PASS ' if cond else 'FAIL ') + name + (f'  ({note})' if note else '')); fails.extend([] if cond else [name])
def run(tool, *args, code=0):
    r = subprocess.run([sys.executable, '-I', os.path.join(KIT, tool), *map(str, args)], capture_output=True, text=True)
    if r.returncode != code: print(r.stdout[-1500:], r.stderr[-1500:])
    ok(f'{os.path.basename(tool)} exit {code}', r.returncode == code); return r.stdout
def P(*x): return os.path.join(D, *x)
def J(name, o): json.dump(o, open(P(name), 'w')); return P(name)
def W(name, y): os.makedirs(os.path.dirname(P(name)), exist_ok=True); sf.write(P(name), y.astype(np.float32), SR, subtype='FLOAT'); return P(name)
def word(w, dur=0.26):
    s = zlib.crc32(w.lower().strip('.,').encode()); t = np.arange(int(dur * SR)) / SR; f = 100 + s % 60
    y = sum(np.sin(2 * np.pi * f * k * t + (s >> k) % 6) / k ** (0.7 + ((s >> k) % 5) / 10) for k in range(1, 25))
    return 0.11 * y / np.abs(y).max() * 3 * np.minimum(1, np.minimum(t, dur - t) / 0.02)
def say(text, gain=1.0, start=0.3, noise=0.0):
    """-> audio, Scribe-style words"""
    parts, ws, cur = [np.zeros(int(start * SR))], [], start
    for w in text.split():
        y = word(w); ws.append(dict(text=w, start=round(cur, 3), end=round(cur + len(y) / SR, 3), type='word')); parts.append(y); cur += len(y) / SR
        g = 0.5 if w[-1] in '.?' else 0.25 if w[-1] == ',' else 0.06; parts.append(np.zeros(int(g * SR))); cur += int(g * SR) / SR
    x = np.concatenate(parts) * gain; return x + rng.standard_normal(len(x)) * noise, ws
rms = lambda y: 20 * np.log10(np.sqrt(np.mean(np.asarray(y, float) ** 2)) + 1e-9)

# --- first take: two lines
L = {'1': 'The red kite flew over the quiet harbour today.', '2': 'Seven boats came home early, and one stayed out all night. Nobody knew why it waited.'}
old, OW, LW, t0 = [], [], {}, 0.0
for k, txt in L.items():
    y, ws = say(txt); W(f'raw/{k}.wav', y); old.append(y)
    LW[k] = dict(dur=len(y) / SR, words=[dict(w=w['text'], type='word', t0=w['start'], t1=w['end'], take_t0=round(w['start'] + t0, 3)) for w in ws]); t0 += len(y) / SR
W('old_take.wav', np.concatenate(old)); J('line_words.json', LW)
run('voice-setup/tools/chain_lines.py', P('raw'), P('lines')); G = json.load(open(P('lines', 'chain.json')))['gain_db']
import pyloudnorm as pyln
v = np.concatenate([sf.read(P('lines', f'{k}.wav'))[0] for k in L]); lu = pyln.Meter(SR).integrated_loudness(v)
ok('chain hits its target', abs(lu + 22.4) < 0.1, f'{lu:.2f} LUFS')

# --- breath pass: noise breath and a click in the pause after "early,"
y = sf.read(P('lines', '2.wav'), dtype='float32')[0]; ws = LW['2']['words']; i = 4
a, b = int((ws[i]['t1'] + .03) * SR), int((ws[i + 1]['t0'] - .09) * SR); y[a:b] += (rng.standard_normal(b - a) * 0.004).astype(np.float32)
c = (a + b) // 2; y[c:c + 40] += 0.12; W('breathy.wav', y)
print(run('voice-setup/tools/breath_pass.py', P('breathy.wav'), J('w2.json', ws), P('clean.wav')).strip().splitlines()[-1])
z = sf.read(P('clean.wav'), dtype='float32')[0]; wd = [np.abs(z[int(q['t0'] * SR):int(q['t1'] * SR) - 720] - y[int(q['t0'] * SR):int(q['t1'] * SR) - 720]).max() for q in ws]
ok('breath 8 dB+ lower', rms(z[a + 700:c - 600]) < rms(y[a + 700:c - 600]) - 8); ok('click 14 dB+ lower', np.abs(z[c:c + 40]).max() < np.abs(y[c:c + 40]).max() * 0.2)
ok('words untouched up to the last 15 ms', max(wd) == 0)

# --- re-record: 7 dB quieter with room noise; line 2's second sentence only (broken read, good read, later stumbled read)
bits, NW, cur = [rng.standard_normal(4 * SR) * 10 ** (-78 / 20)], [], 4.0
for txt in ('The red kite', L['1'], 'Nobody knew why it', 'Nobody knew why it waited.', 'Nobody knew knew why it waited.', 'A new line nobody heard before.'):
    y, ws = say(txt, 10 ** (-7 / 20), 0.8, 10 ** (-78 / 20)); bits.append(y); NW += [dict(q, start=round(q['start'] + cur, 3), end=round(q['end'] + cur, 3)) for q in ws]; cur += len(y) / SR
bits.append(np.zeros(SR)); W('new_take.wav', np.concatenate(bits)); J('new_words.json', NW)
J('units.json', [dict(id='1', sheet=1, phrases=[L['1']]), dict(id='2', sheet=2, phrases=['Seven boats came home early, and one stayed out all night.', 'Nobody knew why it waited.']),
                 dict(id='3', sheet=3, phrases=['A new line nobody heard before.'], new_only=[0]), dict(id='4', sheet=4, phrases=['This sentence was never read aloud.'], new_only=[0])])
print(run('voice-setup/tools/rerecord_intake.py', '--take', P('new_take.wav'), '--words', P('new_words.json'), '--units', P('units.json'), '--lines', P('lines'), '--line-words', P('line_words.json'),
          '--old-take', P('old_take.wav'), '--gain-db', G, '--out', P('rr'), '--apply'))
I = json.load(open(P('rr', 'intake.json'))); U = I['units']
ok('pre-gain about +7 dB', abs(I['pregain_db'] - 7) < 0.4, f"{I['pregain_db']:+.2f}"); ok('level of line 1 within 0.5 LU', abs(U['1']['lufs'] - U['1']['lufs_old']) < 0.5)
ok('stumbled later read skipped and flagged', any('stumble' in f for f in U['2']['flags'])); ok('missing phrase blocks its unit', not U['4']['ok'])
lw = json.load(open(P('line_words.json'))); ok('line 2 keeps its first sentence, new second', [w['w'] for w in lw['2']['words']] == L['2'].split())
ok('new line added, old copies kept', '3' in lw and os.path.exists(P('lines_pre_rr', '1.wav')) and os.path.exists(P('line_words_pre_rr.json')))

# --- vo_edit: swap two lines with 1 s of silence between
T = dict(lines=[dict(line=k, start=o + LW[k]['words'][0]['t0'], end=o + LW[k]['words'][-1]['t1'], words=[dict(w=w['w'], start=w['take_t0'], end=w['take_t0'] + .26) for w in LW[k]['words']]) for k, o in (('1', 0), ('2', len(old[0]) / SR))])
n0 = len(old[0]) / SR; n1 = len(old[1]) / SR
run('lol-second-goat/tools/vo_edit.py', P('old_take.wav'), J('timing.json', T), P('ve.wav'), P('ve.json'), J('pieces.json', [[n0, n0 + n1], ['sil', 1.0], [0, n0]]))
E = json.load(open(P('ve.json'))); s = E['lines'][0]['start']; x = sf.read(P('ve.wav'))[0]
ok('vo_edit moved line 1 and its words', abs(s - (n1 + 1 + .3)) < 0.01 and rms(x[int(s * SR):int((s + .2) * SR)]) > -30 and rms(x[int((n1 + .1) * SR):int((n1 + .9) * SR)]) < -80)

# --- stem_cut: 120 bpm music, a cut that is not on the beat
n = 30 * SR; t = np.arange(n) / SR; beat = np.exp(-((t % 0.5) * 12)) * np.sin(2 * np.pi * 110 * (t % 0.5)) * 0.3
W('music.wav', np.stack([beat, beat], 1)); vo = np.zeros(n); vo[:] = np.arange(n) / n * 0.5; W('vo.wav', np.stack([vo, vo], 1))
print(run('tools/stem-cut/stem_cut.py', '--cuts', J('cuts.json', [[300, 360], [600, 645]]), '--out', P('cut'), f"vo={P('vo.wav')}", f"music={P('music.wav')}").strip())
m = sf.read(P('cut', 'music.wav'))[0][:, 0]; v = sf.read(P('cut', 'vo.wav'))[0][:, 0]
ok('stem_cut length and voice cut place', len(m) == n - 105 * 1600 and abs(v[11 * SR] - (13 * SR) / n * 0.5) < 1e-5)
ok('music has no jump', np.abs(np.diff(m)).max() <= np.abs(np.diff(beat)).max() * 1.05, 'largest sample step vs the original')

# --- a render where line B plays line A's voice
os.makedirs(P('public'), exist_ok=True)
for k, f in (('1', 'BRn.wav'), ('2', 'C3n.wav')): shutil.copy(P('raw', f'{k}.wav'), P('public', f))
d1, d2 = int(len(old[0]) / SR * 30) + 1, int(len(old[1]) / SR * 30) + 1
segs = [dict(**{'from': 0}, dur=d1, kind='talk', id='A', vo='BRn.wav', voDur=d1, visual=dict(type='bars')), dict(**{'from': d1}, dur=d2, kind='talk', id='B', vo='C3n.wav', voDur=d2, visual=dict(type='bars')),
        dict(**{'from': d1 + d2}, dur=60, kind='clip', id='cut-off', visual=dict(type='video', src='BRn.wav'), clipAudio=dict(src='BRn.wav', start=0.3, vol=1)),
        dict(**{'from': d1 + d2 + 60}, dur=d1 + 30, kind='clip', id='clean', visual=dict(type='video', src='BRn.wav'), clipAudio=dict(src='BRn.wav', start=0, vol=1))]
tl = J('timeline.json', dict(fps=30, total=d1 + d2, segs=segs, music=[])); good = np.zeros(int((d1 + d2) * 1600)); good[:len(old[0])] += old[0]; good[d1 * 1600:d1 * 1600 + len(old[1])] += old[1]
wrong = np.zeros_like(good); wrong[:len(old[0])] += old[0]; wrong[d1 * 1600:d1 * 1600 + len(old[0])] += old[0]
for nm, y in (('good', good), ('wrong', wrong)):
    W(nm + '.wav', y + np.interp(np.arange(len(y)), np.arange(n), beat) * 0.1)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=black:s=64x36:r=30:d={len(y)/SR}', '-i', P(nm + '.wav'), '-c:v', 'libx264', '-c:a', 'aac', '-shortest', P(nm + '.mp4')], check=True)
ok('collision found', 'COLLISION' in run('quality-bar/tools/src_collisions.py', tl, code=1))
run('quality-bar/tools/voice_present.py', P('good.mp4'), tl, P('public'))
o = run('quality-bar/tools/voice_present.py', P('wrong.mp4'), tl, P('public'), code=1); ok('only line B reported', 'MISSING B' in o and 'MISSING A' not in o)
o = run('quality-bar/tools/clip_tails.py', tl, P('public')); ln = {l.split()[2]: l for l in o.splitlines() if 'dur' in l}
print(o.strip()); ok('clip_tails flags the cut clip only', 'SHORT' in ln['cut-off'] and 'SHORT' not in ln['clean'])
print('ALL PASS' if not fails else 'FAILED: ' + ', '.join(fails), '| work folder', D); sys.exit(1 if fails else 0)
