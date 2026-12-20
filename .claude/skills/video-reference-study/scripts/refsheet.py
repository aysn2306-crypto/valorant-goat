"""refsheet.py <frames_dir> <out.jpg> [every_n=4] [cols=6]

Contact sheet of a reference graph's frame folder (file name on every tile), so you can
OPEN it with the Read tool and pick the frame where the graph is complete.
Added 11 Dec after draft 12's P1n "reference" turned out to be basketball gameplay:
the frame picked was the last one in the folder, after the graph had ended.
"""
import sys, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 4
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6
names = sorted(f for f in os.listdir(d) if f.lower().endswith((".jpg", ".png")) and not f.startswith("strip"))
names = names[::n] + ([names[-1]] if names and (len(names) - 1) % n else [])
if not names:
    sys.exit("refsheet: no frames in " + d)
tw, th = 320, 180
rows = (len(names) + cols - 1) // cols
c = Image.new("RGB", (tw * cols, th * rows), (20, 20, 20))
for i, f in enumerate(names):
    im = Image.open(os.path.join(d, f)).convert("RGB").resize((tw, th))
    dr = ImageDraw.Draw(im); dr.rectangle((0, 0, tw, 16), fill=(0, 0, 0)); dr.text((4, 2), f, fill=(255, 230, 0))
    c.paste(im, ((i % cols) * tw, (i // cols) * th))
c.save(out, quality=85)
print(f"{out}: {len(names)} tiles from {len(os.listdir(d))} files. Now OPEN it (Read tool) and pick the frame where the graph is finished.")
