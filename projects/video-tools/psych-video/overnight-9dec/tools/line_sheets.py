"""Screen-vs-voice sheets (overnight 9 Dec): for every line in a draft timeline, 4 frames across the line (start, 1/3, 2/3,
end) plus one 1 s after a graphic ends (the hold rule), with the spoken words under them, so a reader can check that the
screen shows what the voice says at that moment. Usage:
python3 line_sheets.py <render.mp4> <timeline.json> <lines.json> <outdir> [--ids O1,P2n]   (lines.json = [{id,text}])"""
import json, os, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont
mp4, tl, lj, out = sys.argv[1:5]; only = None
if "--ids" in sys.argv: only = set(sys.argv[sys.argv.index("--ids") + 1].split(","))
os.makedirs(out, exist_ok=True); fps = 30
T = json.load(open(tl)); TXT = {d["id"]: d["text"] for d in json.load(open(lj))}
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
FB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
W = 384; H = 216
def grab(t, path):
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", f"{max(t,0):.3f}", "-i", mp4, "-frames:v", "1",
                    "-vf", f"scale={W}:{H}", path], check=True)
rows = []
for i, s in enumerate(T["segs"]):
    if only and s["id"] not in only: continue
    a = s["from"] / fps; d = s["dur"] / fps
    pts = [a + 0.15, a + d / 3, a + 2 * d / 3, a + d - 0.15]
    labs = ["start", "1/3", "2/3", "end"]
    nxt = T["segs"][i + 1] if i + 1 < len(T["segs"]) else None
    imgs = []
    for k, (t, lab) in enumerate(zip(pts, labs)):
        p = f"{out}/_f_{i:03d}_{k}.jpg"; grab(t, p); imgs.append((Image.open(p), f"{lab} {int(t//60)}:{t%60:04.1f}"))
    text = TXT.get(s["id"], f'[{s["kind"]}] ' + (s.get("tag", {}) or {}).get("name", "") + " " + str(s["visual"].get("src", "")).split("/")[-1])
    rows.append((s["id"], s["kind"], s["visual"].get("type"), str(s["visual"].get("src", "")).split("/")[-1], text, imgs, a))
# sheets of 5 rows
for n in range(0, len(rows), 5):
    chunk = rows[n:n + 5]; rh = H + 92
    sheet = Image.new("RGB", (W * 4 + 10, rh * len(chunk)), (18, 18, 18)); dr = ImageDraw.Draw(sheet)
    for r, (lid, kind, vt, src, text, imgs, a) in enumerate(chunk):
        y = r * rh
        for k, (im, lab) in enumerate(imgs):
            sheet.paste(im, (k * W + (k * 3), y)); dr.text((k * W + k * 3 + 4, y + 2), lab, font=F, fill=(255, 255, 0))
        dr.text((4, y + H + 2), f"{lid} [{kind}/{vt}] {src[:60]}", font=FB, fill=(120, 220, 255))
        for j, ln in enumerate(textwrap.wrap(text, 175)[:3]):
            dr.text((4, y + H + 24 + j * 20), ln, font=F, fill=(235, 235, 235))
    sheet.save(f"{out}/sheet_{n//5 + 1:03d}.jpg", quality=82)
for f in os.listdir(out):
    if f.startswith("_f_"): os.remove(os.path.join(out, f))
print(len(rows), "rows,", (len(rows) + 4) // 5, "sheets in", out)
