"""Transcribe every assembled line on its own and flag repeats/restarts and unclear words."""
import json, re, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from assemble import norm_words
d = json.load(open("out/timing.json", encoding="utf-8"))
a, sr = sf.read("out/voiceover.wav", dtype="float32")
m = WhisperModel("medium.en", device="cpu", compute_type="int8")
out = []
for l in d["lines"]:
    if not l["words"]: continue
    seg = a[int(max(0, l["start"] - 0.05) * sr):int((l["end"] + 0.05) * sr)]
    sf.write("cache/_line.wav", seg, sr)
    segs, _ = m.transcribe("cache/_line.wav", language="en", word_timestamps=True,
                           condition_on_previous_text=False, beam_size=5)
    ws = [w for s in segs for w in s.words]
    toks = [t for w in ws for t in norm_words(w.word)]
    target = norm_words(l["text"])
    rep = []
    for n in (4, 3, 2):
        for i in range(len(toks) - 2 * n + 1):
            if toks[i:i + n] == toks[i + n:i + 2 * n] and " ".join(toks[i:i + n]) not in rep:
                rep.append(" ".join(toks[i:i + n]))
    extra = len(toks) - len(target)
    low = [(w.word.strip(), round(w.probability, 2)) for w in ws if w.probability < 0.45]
    heard = " ".join(w.word.strip() for w in ws)
    flag = []
    if rep: flag.append("REPEAT: " + " / ".join(rep))
    if extra >= 3: flag.append(f"EXTRA {extra} words")
    if low: flag.append("unclear: " + ", ".join(f"{w}({p})" for w, p in low))
    out.append(dict(line=l["line"], flags=flag, heard=heard, text=l["text"]))
    if flag: print(f"{l['line']}: {' | '.join(flag)}\n   heard: {heard}")
json.dump(out, open("out/line_check.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
