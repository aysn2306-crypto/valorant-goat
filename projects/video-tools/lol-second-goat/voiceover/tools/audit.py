"""Redo-list audit of out/voiceover.wav against out/timing.json:
per-line speed, low-confidence words, edge clipping."""
import json, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
d = json.load(open("out/timing.json", encoding="utf-8"))
a, sr = sf.read("out/voiceover.wav", dtype="float32")
model = WhisperModel("medium.en", device="cpu", compute_type="int8")
segs, _ = model.transcribe("out/voiceover.wav", language="en", word_timestamps=True, beam_size=5)
words = [w for s in segs for w in s.words]
rates = []
for l in d["lines"]:
    n = len(l["words"]); dur = l["end"] - l["start"]
    # speaking time = line span minus inner pauses > 0.3 s
    ws = l["words"]; gaps = sum(max(0, b["start"] - x["end"]) for x, b in zip(ws, ws[1:]) if b["start"] - x["end"] > 0.3)
    rates.append(n / max(dur - gaps, 0.5) * 60)
med = float(np.median([r for r, l in zip(rates, d["lines"]) if len(l["words"]) >= 6]))
print("median wpm", round(med))
for l, r in zip(d["lines"], rates):
    lw = [w for w in words if l["start"] - 0.05 <= w.start <= l["end"]]
    low = [(w.word.strip(), round(w.probability, 2)) for w in lw if w.probability < 0.5]
    i0, i1 = int(l["start"] * sr), int(l["end"] * sr)
    e0 = 20 * np.log10(np.sqrt(np.mean(a[i0:i0 + int(0.03 * sr)] ** 2)) + 1e-12)
    e1 = 20 * np.log10(np.sqrt(np.mean(a[i1 - int(0.03 * sr):i1] ** 2)) + 1e-12)
    flags = []
    if r > med * 1.18 and len(l["words"]) >= 5: flags.append(f"fast {r:.0f}")
    if low: flags.append("unclear " + ", ".join(f"{w}({p})" for w, p in low))
    if e0 > -40: flags.append(f"start edge {e0:.0f} dB")
    if e1 > -40: flags.append(f"end edge {e1:.0f} dB")
    heard = " ".join(w.word.strip() for w in lw)
    if flags: print(f"{l['line']}: {' | '.join(flags)}\n    heard: {heard}")
