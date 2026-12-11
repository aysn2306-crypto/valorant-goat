"""Timing preview before ay records: lines that still match the old take keep the old voice (word times mapped onto the
new wording); new or changed lines become silence at ay's pace with a subtitle. Run from video/.
  python3 preview_timeline.py <RECORDING-SCRIPT.md> <old timing.json> <old vo mp3> <out timing.json> <out mp3 (public/...)>"""
import json, re, sys, difflib, subprocess, statistics as st
import numpy as np
script, old_json, old_mp3, out_json, out_mp3 = sys.argv[1:6]
SR = 44100; MATCH = 0.85; GAP = 0.35
d = json.load(open(old_json)); old = {l['line']: l for l in d['lines']}
tok = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
raw = open(script).read()
new = [(m[1], m[2].strip()) for m in re.finditer(r'^(\d+[a-z]?)\. (.*)$', raw, re.M)]
spoken = lambda t: re.sub(r'\*\(.*?\)\*', '', t).split()
L = d['lines']
wps = st.median(len(l['words']) / (l['end'] - l['start']) for l in L)  # ay's pace on the old take
pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', old_mp3, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                                   capture_output=True, check=True).stdout, dtype=np.int16)
out, lines, t = [], [], 0.3
out.append(np.zeros(int(0.3 * SR), np.int16))
for lid, text in new:
    words = spoken(text); nt = [tok(w) for w in words]
    o = old.get(lid); r = 0
    if o:
        ow = [tok(w['w']) for w in o['words']]
        r = difflib.SequenceMatcher(None, nt, ow).ratio()
    if r >= MATCH:
        a, b = o['start'] - 0.06, o['end'] + 0.12
        seg = pcm[int(a * SR):int(b * SR)]
        times = [None] * len(words)
        for blk in difflib.SequenceMatcher(None, nt, ow).get_matching_blocks():
            for k in range(blk.size): times[blk.a + k] = o['words'][blk.b + k]['start'] - a
        known = [(i, x) for i, x in enumerate(times) if x is not None]
        for i in range(len(times)):  # interpolate the new words the old take never said
            if times[i] is None:
                lo = max([k for k in known if k[0] < i], default=(-1, 0.06), key=lambda k: k[0])
                hi = min([k for k in known if k[0] > i], default=(len(words), b - a - 0.12), key=lambda k: k[0])
                times[i] = lo[1] + (hi[1] - lo[1]) * (i - lo[0]) / (hi[0] - lo[0])
        dur, sub = len(seg) / SR, False
    else:
        dur = len(words) / wps + 0.3
        times = [0.15 + i / wps for i in range(len(words))]
        seg, sub = np.zeros(int(dur * SR), np.int16), True
    lines.append({'line': lid, 'start': round(t + times[0], 3), 'end': round(t + dur - (0.12 if not sub else 0.15), 3), 'text': text,
                  'sub': sub, 'match': round(r, 2), 'words': [{'w': w, 'start': round(t + x, 3)} for w, x in zip(words, times)]})
    pause = GAP + (0.6 if '*(' in text else 0)
    out += [seg, np.zeros(int(pause * SR), np.int16)]
    t += dur + pause
audio = np.concatenate(out)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '160k', out_mp3],
               input=audio.tobytes(), check=True)
json.dump({'duration': round(len(audio) / SR, 3), 'audio': out_mp3.split('public/', 1)[-1], 'preview': True, 'lines': lines},
          open(out_json, 'w'), indent=1)
print(f"{len(lines)} lines, {sum(l['sub'] for l in lines)} as subtitles, {len(audio)/SR:.1f}s, pace {wps:.2f} words/s")
