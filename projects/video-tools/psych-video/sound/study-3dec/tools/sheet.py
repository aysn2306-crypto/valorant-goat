"""Contact sheet: for each moment, the 2 s frames around it with time, type and words."""
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
fr, out = sys.argv[1], sys.argv[2]; items = json.loads(sys.argv[3])  # [[slug, t, label], ...]
W = 320; rows = []
f = ImageFont.load_default()
for slug, t, label in items:
    ims = []
    for n in (int(t//2)+1, int(t//2)+2):
        p = f"{fr}/{slug}/frames-2s/f{n:05d}.jpg"
        im = Image.open(p).convert("RGB") if os.path.exists(p) else Image.new("RGB", (W, 180))
        ims.append(im.resize((W, int(W*im.height/im.width))))
    h = ims[0].height; row = Image.new("RGB", (W*2+520, h), "white"); row.paste(ims[0], (0, 0)); row.paste(ims[1], (W, 0))
    d = ImageDraw.Draw(row); y = 5
    txt = f"{slug} {int(t//60)}:{t%60:05.2f}\n" + label
    import textwrap
    for line in sum([textwrap.wrap(l, 80) for l in txt.split("\n")], []): d.text((W*2+8, y), line, fill="black", font=f); y += 13
    rows.append(row)
sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)), "white"); y = 0
for r in rows: sheet.paste(r, (0, y)); y += r.height
sheet.save(out, quality=88); print(out, sheet.size)
