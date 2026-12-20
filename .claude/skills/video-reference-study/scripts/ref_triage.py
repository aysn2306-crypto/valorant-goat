# triage.py <pool> <outdir>: numbered low-res review sheets of every frame, near-duplicates and black frames dropped.
import csv, glob, json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageStat

pool, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
COLS, ROWS, TW, TH = 6, 5, 256, 144
font = ImageFont.truetype("arialbd.ttf", 17)


def dhash(im):
    g = im.convert("L").resize((9, 8))
    p = list(g.getdata())
    return sum(1 << i for i in range(64) if p[i + i // 8] > p[i + i // 8 + 1])


rows, n, dropped = [], 0, 0
for folder in sorted(glob.glob(os.path.join(pool, "s2_*"))):
    tag = os.path.basename(folder)
    vid = json.load(open(os.path.join(folder, "source.json")))["id"]
    seen = []
    for f in sorted(glob.glob(os.path.join(folder, "t_*.jpg"))):
        im = Image.open(f).convert("RGB")
        if ImageStat.Stat(im.convert("L")).mean[0] < 14:
            dropped += 1
            continue
        h = dhash(im)
        if any(bin(h ^ o).count("1") < 5 for o in seen):
            dropped += 1
            continue
        seen.append(h)
        n += 1
        rows.append((n, tag, vid, int(os.path.basename(f)[2:8]), f))

with open(os.path.join(out, "index.csv"), "w", newline="", encoding="utf-8") as fh:
    csv.writer(fh).writerows([("n", "tag", "video", "seconds", "path")] + rows)

per = COLS * ROWS
for s in range(0, len(rows), per):
    part = rows[s:s + per]
    sh = Image.new("RGB", (COLS * TW, ((len(part) + COLS - 1) // COLS) * TH))
    d = ImageDraw.Draw(sh)
    for i, (num, tag, vid, t, f) in enumerate(part):
        x, y = (i % COLS) * TW, (i // COLS) * TH
        sh.paste(Image.open(f).convert("RGB").resize((TW, TH)), (x, y))
        lab = str(num)
        d.rectangle([x, y, x + d.textlength(lab, font=font) + 6, y + 20], fill=(0, 0, 0))
        d.text((x + 3, y + 1), lab, fill="yellow", font=font)
    sh.save(os.path.join(out, f"review_{s // per + 1:03d}.jpg"), quality=78)
print(f"kept {n}, dropped {dropped}, sheets {(len(rows) + per - 1) // per}")
