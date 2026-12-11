# Side-by-side for ay: real in-game nameplate | ours, then the flash in the chess shot (red bar | team-cyan bar).
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from nameplate import plate
f = int(sys.argv[1]) if len(sys.argv) > 1 else 340
ref = Image.open(os.path.join(D, "refs_nameplate", "np_viper_4x.png")).convert("RGB")   # 680 wide, in-game x4
ours = Image.new("RGB", ref.size, (34, 44, 34))
p, (ax, ay) = plate(4.0, team="red")
ours.paste(p, (ref.width // 2 - ax, ref.height - 22 - ay), p)
fr = [Image.open(os.path.join(D, t, "f_%04d.png" % f)).convert("RGB").resize((680, 383), Image.LANCZOS) for t in ("tag_red", "tag_blue")]
W = 1360
out = Image.new("RGB", (W, 34 + ref.height + 34 + 383), (16, 16, 18))
d = ImageDraw.Draw(out)
lab = ImageFont.truetype(r"C:\Windows\Fonts\bahnschrift.ttf", 18)
d.text((10, 8), "REAL: Worlds 2026 final, 14:12 (x4)", font=lab, fill=(255, 220, 120))
d.text((690, 8), "OURS: 'BLG Knight' (same x4 scale)", font=lab, fill=(255, 220, 120))
out.paste(ref, (0, 34)); out.paste(ours, (680, 34))
y = 34 + ref.height
d.text((10, y + 8), "In the shot, red bar (true to the game, BLG were red side)", font=lab, fill=(255, 220, 120))
d.text((690, y + 8), "In the shot, team-cyan bar (matches our BLG pieces)", font=lab, fill=(255, 220, 120))
out.paste(fr[0], (0, y + 34)); out.paste(fr[1], (680, y + 34))
dst = os.path.join(D, "out", "nameplate", "nameplate-side-by-side.jpg")
os.makedirs(os.path.dirname(dst), exist_ok=True)
out.save(dst, quality=92)
print(dst)
