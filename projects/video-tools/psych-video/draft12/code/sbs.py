"""sbs.py clip.mp4 t_s old_sidebyside.jpg out.jpg "label"  -> ours (new still) | ref (right half of the old side-by-side)"""
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
clip, t, old, out, lab = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", clip, "-frames:v", "1", "/tmp/_sbs.png"], check=True)
o = Image.open(old).convert("RGB"); W, H = o.size; hw = W // 2
ref = o.crop((hw, 0, W, H))
st = Image.open("/tmp/_sbs.png").convert("RGB")
head = 40
st = st.resize((hw, int(st.height * hw / st.width)))
Hn = max(H, st.height + head)
c = Image.new("RGB", (hw * 2, Hn), (20, 20, 20)); c.paste(ref, (hw, 0)); c.paste(st, (0, head))
d = ImageDraw.Draw(c)
try: fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except Exception: fnt = None
d.text((10, 12), f"OURS (draft 12): {lab} @ {t:.1f} s", fill=(255, 220, 80), font=fnt)
c.save(out, quality=88)
