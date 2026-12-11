"""OCR burned-in subtitles from 1-per-second frames into a transcript.
usage: python3 -I ocr_subs.py <frames_dir> <out.txt>
Frames named t00123.jpg (seconds). Joins repeated lines, keeps the first time each line appears."""
import sys, os, re
from rapidocr_onnxruntime import RapidOCR
d, out = sys.argv[1], sys.argv[2]
eng = RapidOCR()
rows, last = [], ''
for f in sorted(os.listdir(d)):
    m = re.match(r't(\d+)\.jpg', f)
    if not m: continue
    res, _ = eng(os.path.join(d, f))
    # keep confident text boxes, order top to bottom then left to right
    boxes = sorted([r for r in (res or []) if r[2] > 0.6], key=lambda r: (round(r[0][0][1] / 20), r[0][0][0]))
    line = ' '.join(r[1] for r in boxes).strip()
    norm = re.sub(r'\W+', '', line.lower())
    if norm and norm != re.sub(r'\W+', '', last.lower()):
        s = int(m.group(1)); rows.append(f'[{s//60:02d}:{s%60:02d}] {line}'); last = line
open(out, 'w').write('\n'.join(rows) + '\n')
print(len(rows), 'lines')
