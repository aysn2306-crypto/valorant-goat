# Background of each Jxmy graph (settled frame = last frame in its frames/ folder): outer ring median colour,
# luminance, saturation, hue, and texture (std) -> class: black / dark tinted / mid grey / light / photo-court.
import csv, glob, os, sys, colorsys, json, numpy as np
from PIL import Image
root = sys.argv[1]; rows = []
def classify(img):
    a = np.asarray(img.convert("RGB").resize((320, 180))).astype(float)
    m = np.zeros(a.shape[:2], bool); b = 14
    m[:b, :] = m[-b:, :] = m[:, :b] = m[:, -b:] = True
    ring = a[m]; med = np.median(ring, 0); sd = float(ring.std(0).mean())
    h, l, s = colorsys.rgb_to_hls(*(med / 255))
    L = 0.2126*med[0] + 0.7152*med[1] + 0.0722*med[2]
    if sd > 38: c = "photo/footage"
    elif L > 150: c = "light"
    elif L > 70: c = "mid"
    elif s > 0.18 and L > 12: c = "dark tinted"
    else: c = "near black"
    return c, [int(x) for x in med], round(L, 1), round(s, 2), int(h*360), round(sd, 1)
for r in csv.DictReader(open(os.path.join(root, "MANIFEST.csv"))):
    fs = sorted(glob.glob(os.path.join(root, r["folder"], "frames", "*")))
    if not fs: continue
    c, med, L, s, h, sd = classify(Image.open(fs[len(fs)//2]))
    rows.append(dict(style=r["style"], video=r["video_id"], graph=r["graph"], frame=fs[len(fs)//2].replace(root + "/", ""), cls=c, rgb=med, L=L, sat=s, hue=h, sd=sd))
json.dump(rows, open(sys.argv[2], "w"), indent=0)
from collections import Counter
print(len(rows), Counter(x["cls"] for x in rows))
for c in ["dark tinted", "mid", "light", "photo/footage"]:
    print(c, [(x["style"], x["video"], x["graph"], x["rgb"]) for x in rows if x["cls"] == c][:14])
