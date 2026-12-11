"""Per-style contact sheets + MANIFEST.csv for the whole study.
For each graph: 3 frames (25%, 60%, 95% through the span) so build -> settled state reads.
usage: python -I styles.py <root>"""
import os, sys, glob, json, csv
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFont

root = sys.argv[1]
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 15)
hfont = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 26)
by_style = defaultdict(list)
rows = []
for vd in sorted(glob.glob(os.path.join(root, "videos", "*"))):
    vid = os.path.basename(vd)
    try:
        info = json.load(open(glob.glob(os.path.join(vd, "*.info.json"))[0], encoding="utf-8"))
        title, up = info["title"], info.get("upload_date", "")
    except Exception:
        title, up = vid, ""
    for gd in sorted(glob.glob(os.path.join(vd, "graphs", "x*"))):
        name = os.path.basename(gd)
        gid, style, what = name.split("_", 2)
        frames = sorted(glob.glob(os.path.join(gd, "frames", "*.jpg")))
        if not frames:
            continue
        pick = [frames[min(len(frames) - 1, int(len(frames) * p))] for p in (0.25, 0.6, 0.95)]
        by_style[style].append((vid, title, gid, what, pick))
        t0 = os.path.basename(frames[0])[2:-5]; t1 = os.path.basename(frames[-1])[2:-5]
        rows.append([style, vid, title, up, gid, what, t0, t1, len(frames),
                     f"videos/{vid}/graphs/{name}/", f"https://youtu.be/{vid}"])
out = os.path.join(root, "style-sheets"); os.makedirs(out, exist_ok=True)
tw, th = 320, 180
for style, items in sorted(by_style.items()):
    per = 12
    for p in range(0, len(items), per):
        chunk = items[p:p + per]
        W = 3 * tw + 300
        sh = Image.new("RGB", (W, 44 + len(chunk) * (th + 6)), (16, 16, 16))
        dr = ImageDraw.Draw(sh)
        dr.text((8, 8), f"Jxmy graphic style: {style}  ({len(items)} graphs)  frames at 25% / 60% / 95% of each span",
                fill=(255, 255, 255), font=hfont)
        for k, (vid, title, gid, what, pick) in enumerate(chunk):
            y = 44 + k * (th + 6)
            for j, f in enumerate(pick):
                sh.paste(Image.open(f).resize((tw, th)), (j * tw, y))
                dr.text((j * tw + 4, y + 3), os.path.basename(f)[2:-5], fill=(255, 220, 0), font=font)
            tx = 3 * tw + 8
            dr.text((tx, y + 4), f"{vid} {gid}", fill=(255, 220, 0), font=font)
            words, line, ly = what.replace("-", " ").split(), "", y + 26
            for wd in words:
                if len(line) + len(wd) > 30:
                    dr.text((tx, ly), line, fill=(230, 230, 230), font=font); ly += 19; line = ""
                line += wd + " "
            dr.text((tx, ly), line, fill=(230, 230, 230), font=font); ly += 25
            t = title if len(title) < 34 else title[:32] + ".."
            dr.text((tx, ly), t, fill=(150, 150, 150), font=font)
        sh.save(os.path.join(out, f"{style}_p{p//per+1}.jpg"), quality=85)
with open(os.path.join(root, "MANIFEST.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["style", "video_id", "title", "upload_date", "graph", "what", "start", "end", "frames", "folder", "url"])
    w.writerows(sorted(rows))
print(len(rows), "graphs,", len(by_style), "styles")
for s, it in sorted(by_style.items(), key=lambda x: -len(x[1])):
    print(f"  {s}: {len(it)}")
