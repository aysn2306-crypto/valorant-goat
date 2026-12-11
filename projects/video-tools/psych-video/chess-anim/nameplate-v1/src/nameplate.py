# "BLG Knight" nameplate, copied from the real in-game nameplate (refs_nameplate/np_ref.png, Worlds 2026 final, 14:12).
# 2D overlay that follows the knight's head (knight_screen.py json), flashed for about a second.
#   python nameplate.py <frames_in> <frames_out> <knight_screen.json> <t0> <dur> [red|blue] [size]
# Writes only the frames it changes (same names) into frames_out.
# Font: Constantia Bold (Windows), the closest free match to League's nameplate serif. No Riot font file used.
import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = r"C:\Windows\Fonts\constanb.ttf"
FONT_NUM = r"C:\Windows\Fonts\cambriab.ttf"   # lining digits (Constantia's are old-style)
SS = 4  # supersample

TEAM = {
    "red":  dict(box=(42, 7, 9), hp=(150, 26, 32), hp_hi=(214, 76, 80), notch=(92, 14, 18)),
    "blue": dict(box=(8, 22, 40), hp=(26, 104, 176), hp_hi=(96, 186, 240), notch=(12, 52, 100)),
}

def plate(k, name="BLG Knight", level="10", team="red", mana=0.82):
    """k = output pixels per in-game 1080p pixel. Returns RGBA, anchor = (centre x, bottom y)."""
    c = TEAM[team]
    u = k * SS
    W, H = int(140 * u), int(52 * u)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox, oy = 4.5 * u, 24 * u            # top-left of the level box
    R = lambda x0, y0, x1, y1: (ox + x0 * u, oy + y0 * u, ox + x1 * u, oy + y1 * u)
    # bar frame
    d.rounded_rectangle(R(19.5, 1.0, 131.5, 24.0), radius=2 * u, fill=(104, 98, 84, 255))
    d.rounded_rectangle(R(20.8, 2.3, 130.2, 22.7), radius=1.2 * u, fill=(9, 9, 10, 255))
    # health (full) with the lighter top band and the tick notches
    d.rectangle(R(22.3, 3.6, 128.8, 14.2), fill=c["hp"] + (255,))
    d.rectangle(R(22.3, 3.6, 128.8, 8.2), fill=c["hp_hi"] + (255,))
    x = 22.3 + 6.15
    while x < 128.5:
        d.rectangle(R(x, 3.6, x + 0.9, 8.0), fill=c["notch"] + (255,))
        x += 6.15
    d.rectangle(R(22.3, 13.4, 128.8, 14.2), fill=tuple(int(v * 0.55) for v in c["hp"]) + (255,))
    # mana
    d.rectangle(R(22.3, 16.6, 128.8, 20.6), fill=(6, 12, 18, 255))
    d.rectangle(R(22.3, 16.6, 22.3 + (128.8 - 22.3) * mana, 20.6), fill=(74, 160, 214, 255))
    # level box
    d.rounded_rectangle(R(0, 0, 21.5, 25.0), radius=2.5 * u, fill=(112, 106, 90, 255))
    d.rounded_rectangle(R(1.4, 1.4, 20.1, 23.6), radius=1.6 * u, fill=c["box"] + (255,))
    fl = ImageFont.truetype(FONT_NUM, int(9.5 * u))
    bb = d.textbbox((0, 0), level, font=fl)
    cx, cy = ox + 10.75 * u, oy + 12.5 * u
    d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), level, font=fl, fill=(242, 238, 228, 255))
    # name, centred over the whole plate, with a soft dark shadow like the game's
    fn = ImageFont.truetype(FONT, int(10.5 * u))
    bb = d.textbbox((0, 0), name, font=fn)
    tx = ox + 65.75 * u - (bb[0] + bb[2]) / 2
    ty = oy - 4.0 * u - bb[3]
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((tx + 0.6 * u, ty + 0.9 * u), name, font=fn, fill=(0, 0, 0, 230))
    sh = sh.filter(ImageFilter.GaussianBlur(1.1 * u))
    im = Image.alpha_composite(sh, im)
    ImageDraw.Draw(im).text((tx, ty), name, font=fn, fill=(236, 230, 214, 255))
    im = im.resize((max(1, W // SS), max(1, H // SS)), Image.LANCZOS)
    anchor = (int(ox / SS + 65.75 * k), int((oy + 25.0 * u) / SS))
    return im, anchor

def ease_out(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

def main():
    fin, fout, js, t0, dur = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
    team = sys.argv[6] if len(sys.argv) > 6 else "red"
    size = float(sys.argv[7]) if len(sys.argv) > 7 else 3.5     # x the in-game size
    os.makedirs(fout, exist_ok=True)
    data = json.load(open(js))
    fps, fr = data["fps"], data["frames"]
    f0, f1 = int(round(t0 * fps)) + 1, int(round((t0 + dur) * fps)) + 1
    IN, OUT = 4, 6   # frames to pop in / fade out
    base = None
    for f in range(f0, f1 + 1):
        src = os.path.join(fin, "f_%04d.png" % f)
        bg = Image.open(src).convert("RGBA")
        Wf, Hf = bg.size
        k = Wf / 1920 * size
        if base is None:
            base = plate(k, team=team)
        p = fr[str(f)]
        a_in = ease_out((f - f0 + 1) / IN)
        a_out = min(1.0, (f1 - f) / OUT)
        alpha = max(0.0, min(a_in, a_out))
        s = 0.86 + 0.14 * ease_out((f - f0 + 1) / IN)
        im, (ax, ay) = base
        if s != 1.0:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            ax, ay = int(ax * s), int(ay * s)
        if alpha < 1:
            r, g, b, a = im.split()
            a = a.point(lambda v: int(v * alpha))
            im = Image.merge("RGBA", (r, g, b, a))
        hx, hy = p["x"] * Wf, p["y"] * Hf
        gap = 10 * k
        x, y = int(hx - ax), int(hy - gap - ay)
        y = max(int(4 * k), y)                    # keep it inside the frame on the push-in
        layer = Image.new("RGBA", bg.size, (0, 0, 0, 0))
        layer.paste(im, (x, y), im)
        Image.alpha_composite(bg, layer).convert("RGB").save(os.path.join(fout, "f_%04d.png" % f))
    print("frames", f0, "to", f1, "written to", fout)

if __name__ == "__main__":
    main()


