import csv, os, glob, sys
from PIL import Image, ImageDraw, ImageFont
root = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(root, "MANIFEST.csv"), encoding="utf-8")))
seen = {}
for r in rows:
    seen.setdefault(r["style"], []).append(r)
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 17)
hf = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 30)
cols, tw, th = 6, 400, 225
styles = sorted(seen, key=lambda s: -len(seen[s]))
nr = (len(styles) + cols - 1) // cols
sh = Image.new("RGB", (cols * tw, 56 + nr * (th + 50)), (16, 16, 16))
dr = ImageDraw.Draw(sh)
dr.text((10, 12), "Jxmy NON-GRAPH graphics: styles from 10 videos (one example each, settled frame)", fill=(255,255,255), font=hf)
for k, s in enumerate(styles):
    r = max(seen[s], key=lambda x: int(x["frames"]))
    fr = sorted(glob.glob(os.path.join(root, r["folder"], "frames", "*.jpg")))
    f = fr[int(len(fr) * 0.8)]
    x, y = (k % cols) * tw, 56 + (k // cols) * (th + 50)
    sh.paste(Image.open(f).resize((tw - 6, th)), (x + 3, y + 46))
    dr.text((x + 6, y + 2), f"{s}  x{len(seen[s])}", fill=(255, 220, 0), font=font)
    dr.text((x + 6, y + 23), f"{r['video_id']} {r['graph']} @{os.path.basename(f)[2:-5]}", fill=(170,170,170), font=font)
sh.save(os.path.join(root, "00-ALL-STYLES.jpg"), quality=88)
