"""Find lines in out/voiceover.wav where ay says something twice.
Each speech block of each line is transcribed on its own (Whisper hides repeats when it hears them together),
then a block that starts with words already said earlier in the line is a double.
python doubles_check.py            -> prints doubles and long gaps, writes out/doubles.json"""
import json, numpy as np, soundfile as sf
from assemble import norm_words, words_of, SR, frames_db
from build_edl import blocks_of
d = json.load(open("out/timing.json", encoding="utf-8"))
a, _ = sf.read("out/voiceover.wav", dtype="float32")
found = []
for l in d["lines"]:
    seg = a[int(l["start"] * SR):int(l["end"] * SR)]
    if not seg.any(): continue
    bl = blocks_of(seg)
    texts, toks = [], []
    for b0, b1 in bl:
        ws = words_of(seg[max(0, b0 - int(0.05 * SR)):min(len(seg), b1 + int(0.1 * SR))])
        texts.append(" ".join(w for w, _, _ in ws)); toks.append([t for w, _, _ in ws for t in norm_words(w)])
    dbl = []
    for k, tk in enumerate(toks):   # the same 3 words twice inside one block (restart with no pause)
        for p in range(len(tk) - 4):
            if any(tk[p:p + 4] == tk[q:q + 4] for q in range(p + 4, min(len(tk) - 3, p + 15))):
                dbl.append(f"block {k + 1} says '{' '.join(tk[p:p + 4])}' twice"); break
    for j in range(1, len(toks)):
        head = toks[j][:3]
        if len(head) < 2: continue
        for i in range(j):
            if any(toks[i][p:p + len(head)] == head for p in range(len(toks[i]))):
                dbl.append(f"block {j + 1} '{texts[j][:40]}' repeats block {i + 1} '{texts[i][:40]}'"); break
    # longest silence inside the line
    hop = int(0.01 * SR); q = frames_db(seg, hop) < -42; run = best = 0
    for v in q:
        run = run + 1 if v else 0; best = max(best, run)
    if dbl or best > 80:
        found.append(dict(line=l["line"], doubles=dbl, longest_gap=best / 100, blocks=texts))
        print(l["line"], dbl, f"gap {best / 100:.1f}s")
json.dump(found, open("out/doubles.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("lines flagged:", len(found))
