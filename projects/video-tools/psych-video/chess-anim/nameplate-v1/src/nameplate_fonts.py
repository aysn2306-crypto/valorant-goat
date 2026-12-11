# Font test: candidate Windows serif fonts vs the real in-game nameplate (refs_nameplate/np_ref.png).
from PIL import Image, ImageDraw, ImageFont
import os
D = os.path.dirname(os.path.abspath(__file__))
ref = Image.open(os.path.join(D, "refs_nameplate", "np_ref.png")).convert("RGB")
fonts = [("constanb.ttf", "Constantia Bold"), ("palab.ttf", "Palatino Bold"), ("georgiab.ttf", "Georgia Bold"),
         ("cambriab.ttf", "Cambria Bold"), ("timesbd.ttf", "Times Bold"), ("pala.ttf", "Palatino")]
W = 680
rows = [ref]
for fn, label in fonts:
    im = Image.new("RGB", (W, 90), (40, 52, 40))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(r"C:\Windows\Fonts", fn), 46)
    for txt, x in (("BLG Viper", 230), ("BLG Knight", 0)):
        pass
    d.text((228, 18), "BLG Viper", font=f, fill=(236, 230, 214))
    d.text((6, 4), label, font=ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 16), fill=(255, 255, 0))
    rows.append(im)
H = sum(r.height for r in rows)
out = Image.new("RGB", (W, H))
y = 0
for r in rows:
    out.paste(r, (0, y)); y += r.height
out.save(os.path.join(D, "refs_nameplate", "font_test.png"))
