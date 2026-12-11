"""Measure a downloaded reference for the edit study.

Usage: python3 -I measure.py <ref_dir> [out_dir]
<ref_dir> is psych-video/refs/<slug>/ with frames-2s/ (one frame every 2 s),
scene-times.txt (ffmpeg showinfo log from the scene-change pass) and a .info.json.

Writes to out_dir (default: psych-video/editing/measures/<slug>/):
  cuts.txt        scene-change times (s), average shot length, cuts per minute by minute
  sheet_NN.jpg    contact sheets, one frame every 4 s, 8 x 6 tiles, time burned in,
                  for the by-eye classification (footage / quote-text / graph / face / black)
  black.txt       frames that are almost black (mean brightness < 12)
"""
import json, os, re, sys, glob
from PIL import Image, ImageDraw, ImageStat

ref = sys.argv[1].rstrip('/')
slug = os.path.basename(ref)
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '..', 'measures', slug)
os.makedirs(out, exist_ok=True)

dur = None
for j in glob.glob(os.path.join(ref, '*.info.json')):
    try:
        dur = json.load(open(j, encoding='utf-8')).get('duration')
    except Exception:
        pass

# cuts
st = os.path.join(ref, 'scene-times.txt')
times = []
if os.path.exists(st):
    for line in open(st, encoding='utf-8', errors='ignore'):
        m = re.search(r'pts_time:([\d.]+)', line)
        if m:
            times.append(float(m.group(1)))
lines = []
if times:
    d = dur or times[-1]
    asl = d / (len(times) + 1)
    lines.append(f'duration_s {d:.0f}  cuts {len(times)}  avg_shot_s {asl:.2f}  cuts_per_min {len(times)/(d/60):.1f}')
    per = {}
    for t in times:
        per[int(t // 60)] = per.get(int(t // 60), 0) + 1
    lines.append('cuts by minute: ' + ' '.join(f'{m}:{per.get(m,0)}' for m in range(int(d // 60) + 1)))
    lines.append('times: ' + ' '.join(f'{t:.1f}' for t in times))
open(os.path.join(out, 'cuts.txt'), 'w').write('\n'.join(lines) + '\n')

# sheets, one frame every 4 s (every 2nd 2-s frame)
frames = sorted(glob.glob(os.path.join(ref, 'frames-2s', '*.jpg')))
pick = frames[::2]
cols, rows, tw = 8, 6, 240
black = []
for s in range(0, len(pick), cols * rows):
    chunk = pick[s:s + cols * rows]
    im0 = Image.open(chunk[0]); th = int(tw * im0.height / im0.width)
    sheet = Image.new('RGB', (cols * tw, rows * (th + 16)), (20, 20, 20))
    dr = ImageDraw.Draw(sheet)
    for k, f in enumerate(chunk):
        idx = frames.index(f)
        t = idx * 2
        im = Image.open(f).convert('RGB')
        if ImageStat.Stat(im.convert('L')).mean[0] < 12:
            black.append(t)
        im = im.resize((tw, th))
        x, y = (k % cols) * tw, (k // cols) * (th + 16)
        sheet.paste(im, (x, y + 16))
        dr.text((x + 3, y + 2), f'{t//60}:{t%60:02d}', fill=(255, 220, 0))
    sheet.save(os.path.join(out, f'sheet_{s//(cols*rows)+1:02d}.jpg'), quality=80)
open(os.path.join(out, 'black.txt'), 'w').write(' '.join(str(b) for b in black) + '\n')
print(slug, 'frames', len(frames), 'sheets', (len(pick) + cols * rows - 1) // (cols * rows), '|', lines[0] if lines else 'no scene times')
