"""Scratch voice timeline for script v19 / v19b (24 Nov 2026; SCRIPT=script_v19 for the old order).
Lines marked with an old take play ay's take from the final (sourced from the clean masters, at the places the final
used them, found by aligning the final's audio: final-words.json). New lines are silence at ay's pace with the text as a
subtitle. From line 64 (the pyramid) on, the final's own timing is kept exactly, so the old video can be spliced on.
Run:  python3 build_scratch_vo.py <final-words.json> <out timing.json> <out wav>
"""
import json, subprocess, sys, os, re, difflib
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import importlib
_sc = importlib.import_module(os.environ.get('SCRIPT', 'script_v19b'))  # v19b since 24 Nov 14:23 (ay's pick)
S, TAIL_FROM = _sc.S, _sc.TAIL_FROM

FW, OUT_JSON, OUT_WAV = sys.argv[1:4]
SR = 48000
V = "/mnt/project-files/lol-second-goat/voiceover"
LEAD = 6.55            # cold open length in Draft.tsx (caster from 29.85 to 36.4)
FIRST = 7.33 - LEAD    # ay's first word sits where it did in the final
WPS = 3.3              # new lines: ay's talking pace in the final is 3.6 words/s; a little slower for new lines

def load(args):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", *args, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                                        capture_output=True, check=True).stdout, np.int16).astype(np.float32)
parts = [f"{V}/assembled/vo-1121c-master.part{i}.flac" for i in (1, 2, 3)]
args = []
for p in parts: args += ["-i", p]
master = load(args + ["-filter_complex", "[0:a][1:a][2:a]concat=n=3:v=0:a=1"])
clips = {"vo-1123-line14": load(["-i", f"{V}/vo-1123-line14.wav"]), "vo-1123-line34": load(["-i", f"{V}/vo-1123-line34.wav"]),
         "vo-1123-outro": load(["-i", f"{V}/vo-1123-outro.wav"])}
fw = {l["line"]: l for l in json.load(open(FW))}
src_of = lambda l: clips.get(l["src"], master)

out, lines, t = [np.zeros(int(FIRST * SR) - int(0.06 * SR), np.float32)], [], FIRST - 0.06

def take(lid, a, b):
    """kept words a..b of old line lid -> (audio, [(word, offset)])"""
    l = fw[lid]; ws = l["words"][a:b]; src = src_of(l)
    kept = [(i, w) for i, w in enumerate(ws) if w["start"] is not None]
    runs, cur = [], []
    for i, w in kept:
        if cur and (i != cur[-1][0] + 1 or not (0 <= w["src"] - cur[-1][1]["src"] < 2.5)): runs.append(cur); cur = []
        cur.append((i, w))
    if cur: runs.append(cur)
    audio, words, off = [], [], 0.0
    for r in runs:
        s0 = r[0][1]["src"] - 0.06
        e0 = r[-1][1]["src"] + (r[-1][1]["end"] - r[-1][1]["start"]) + 0.10
        seg = src[int(s0 * SR):int(e0 * SR)]
        # 8 ms fades so joins inside a line don't click
        n = min(len(seg) // 2, int(0.008 * SR)); seg = seg.copy(); seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
        for _, w in r: words.append((w["w"], off + (w["src"] - s0)))
        audio.append(seg); off += len(seg) / SR
    return np.concatenate(audio), words

for e in S:
    if e["scratch"]:
        _, lid, a, b = e["scratch"]
        seg, words = take(lid, a, b)
        dur, sub = len(seg) / SR, False
    else:
        ws = e["say"].split()
        dur = len(ws) / WPS + 0.3
        words = [(w, 0.15 + i / WPS) for i, w in enumerate(ws)]
        seg, sub = np.zeros(int(dur * SR), np.float32), True
    lines.append({"line": e["id"], "start": round(t + words[0][1], 3), "end": round(t + dur - (0.10 if not sub else 0.15), 3),
                  "text": e["say"], "sub": sub, "status": e["status"],
                  "words": [{"w": w, "start": round(t + x, 3)} for w, x in words]})
    out += [seg, np.zeros(int(e["pause"] * SR), np.float32)]
    t += dur + e["pause"]

# tail: from line 64 on, the final's own timing (video time - LEAD), so the old picture lines up after the splice
order = list(fw)
tail_ids = order[order.index(TAIL_FROM):]
old64 = fw[TAIL_FROM]["words"][0]["start"] - LEAD
cut_new = t  # line 64 starts here
for lid in tail_ids:
    l = fw[lid]; kept = [w for w in l["words"] if w["start"] is not None]
    if not kept: continue
    seg, words = take(lid, 0, None)
    lines_start = cut_new + (kept[0]["start"] - LEAD - old64)  # first word time on the new timeline
    take_start = lines_start - words[0][1]
    cur = sum(len(x) for x in out) / SR
    if take_start > cur: out.append(np.zeros(int((take_start - cur) * SR), np.float32))
    elif take_start < cur - 0.01:  # overlap (shouldn't happen): trim the overlap
        seg = seg[int((cur - take_start) * SR):]; words = [(w, x - (cur - take_start)) for w, x in words]; take_start = cur
    out.append(seg)
    lines.append({"line": lid, "start": round(take_start + words[0][1], 3), "end": round(take_start + len(seg) / SR - 0.1, 3),
                  "text": l.get("text") or "", "sub": False, "status": "KEEP",
                  "words": [{"w": w, "start": round(take_start + x, 3)} for w, x in words]})
audio = np.concatenate(out)
audio = np.concatenate([audio, np.zeros(int(0.5 * SR), np.float32)])
pcm = np.clip(audio, -32768, 32767).astype(np.int16)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", OUT_WAV], input=pcm.tobytes(), check=True)
json.dump({"duration": round(len(audio) / SR, 3), "audio": OUT_WAV.split("public/", 1)[-1], "preview": True,
           "tail_from": TAIL_FROM, "tail_new_start": round(cut_new, 3), "tail_old_start": round(old64, 3), "lines": lines},
          open(OUT_JSON, "w"), indent=1)
n_new = sum(1 for e in S if not e["scratch"])
print(f"{len(lines)} lines ({n_new} new as subtitles), {len(audio)/SR:.1f} s voice; pyramid line {TAIL_FROM} at {cut_new:.2f} (was {old64:.2f})")
