# Survey sheets for counting hero moments: one frame every STEP s cut out of 1 fps 10x6 contact sheets, 12x8 tiles of
# 240x135 with the time burned in. usage: python3 condense.py <dir with sheet_*.jpg> <out prefix> <step s> <total s>
# Make the 1 fps sheets first: ffmpeg -i v.mp4 -vf "fps=1,scale=320:180,tile=10x6" sheets/sheet_%03d.jpg
import sys, glob
from PIL import Image, ImageDraw, ImageFont
src, out, step, total = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
sheets = sorted(glob.glob(src + "/sheet_*.jpg"))
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
tiles = []
for t in range(0, total, step):
    si, k = divmod(t, 60)
    if si >= len(sheets): break
    im = Image.open(sheets[si]); tw, th = im.size[0] // 10, im.size[1] // 6
    r, c = divmod(k, 10)
    tiles.append((t, im.crop((c * tw, r * th, c * tw + tw, r * th + th)).resize((240, 135))))
cols, rows = 12, 8; n = cols * rows
for p in range(0, len(tiles), n):
    sh = Image.new("RGB", (cols * 240, rows * 135))
    d = ImageDraw.Draw(sh)
    for i, (t, tile) in enumerate(tiles[p:p + n]):
        x, y = (i % cols) * 240, (i // cols) * 135
        sh.paste(tile, (x, y)); d.rectangle([x, y, x + 64, y + 22], fill="black"); d.text((x + 2, y), f"{t//60}:{t%60:02d}", font=F, fill="yellow")
    sh.save(f"{out}_{p//n+1:02d}.jpg", quality=82)
print(len(tiles))
