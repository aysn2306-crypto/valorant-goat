"""Word-level timestamps for a clip (faster-whisper), so cuts land only after a sentence ends.
usage: python word_times.py <video> <out.json> [model=small] [lang]
Writes segments with start/end and words; also prints each segment as [start-end] text."""
import sys, json
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
size = sys.argv[3] if len(sys.argv) > 3 else "small"
lang = sys.argv[4] if len(sys.argv) > 4 else None
m = WhisperModel(size, device="cpu", compute_type="int8")
segs, info = m.transcribe(src, language=lang, word_timestamps=True, vad_filter=True)
res = []
for s in segs:
    res.append(dict(start=round(s.start, 2), end=round(s.end, 2), text=s.text.strip(),
                    words=[dict(w=w.word, s=round(w.start, 2), e=round(w.end, 2)) for w in (s.words or [])]))
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text.strip()}", flush=True)
json.dump(dict(lang=info.language, segments=res), open(out, "w"), ensure_ascii=False, indent=1)
