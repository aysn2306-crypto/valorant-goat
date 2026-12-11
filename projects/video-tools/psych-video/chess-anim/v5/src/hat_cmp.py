# python -I hat_cmp.py <labdir> <out.jpg> : ours | ref per angle
import sys
from PIL import Image, ImageDraw, ImageFont
R = r"D:/claude-downloads/tf-hat-refs/"
f = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 20)
refs = [("fig_front", "merch/twisted-fate-figure_0116f26b.jpg", (250, 0, 1150, 900)),
        ("fig_back", "merch/twisted-fate-figure_53d4a8ea.jpg", (250, 0, 1150, 900)),
        ("statue_side", "merch/twisted-fate-statue_19527a59.jpg", (0, 0, 1000, 1000)),
        ("icon_3q", "ay_tf_icon.png", None)]
T = 420
g = Image.new("RGB", (T * 4, T * 2 + 30), (14, 14, 14))
d = ImageDraw.Draw(g)
for i, (n, rp, crop) in enumerate(refs):
    o = Image.open(f"{sys.argv[1]}/lab_{n}.png").convert("RGB").resize((T, T))
    r = Image.open(R + rp).convert("RGB")
    if crop: r = r.crop(crop)
    r = r.resize((T, T))
    g.paste(o, (i * T, 30)); g.paste(r, (i * T, 30 + T))
    d.text((i * T + 6, 4), n, fill=(255, 255, 0), font=f)
g.save(sys.argv[2], quality=88)
