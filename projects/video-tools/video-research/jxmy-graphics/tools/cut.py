"""Dense frames + animation strips per graph span.
spans.csv lines: gid,start(m:ss),end(m:ss),style,name[,step]   (step default 0.25 s)
usage: python -I cut.py <video_dir>
out: <video_dir>/graphs/<gid>_<style>_<name>/frames/f_MMmSS.SSs.jpg (960 px)
     <video_dir>/graphs/<gid>_.../strip_pNN.jpg (8 cols x 6 rows, 240 px tiles, time labels)"""
import os, sys, subprocess, glob, csv, shutil
from PIL import Image, ImageDraw, ImageFont

FF = r"C:\Users\<user>\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
d = sys.argv[1]
vid = os.path.basename(d.rstrip("\\/"))
title = vid
try:
    import json
    title = json.load(open(glob.glob(os.path.join(d, "*.info.json"))[0], encoding="utf-8"))["title"]
except Exception:
    pass
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 16)
hfont = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 22)

def sec(s):
    m, x = s.split(":")
    return int(m) * 60 + float(x)

def lab(t):
    return f"{int(t//60):02d}m{t%60:05.2f}s"

spans = sys.argv[2] if len(sys.argv) > 2 else os.path.join(d, "spans.csv")
outv = os.path.join(sys.argv[3], "videos", vid) if len(sys.argv) > 3 else d
os.makedirs(outv, exist_ok=True)
if outv != d:
    for j in glob.glob(os.path.join(d, "*.info.json")):
        shutil.copy(j, outv)
    shutil.copy(spans, os.path.join(outv, "spans.csv"))
for row in csv.reader(open(spans, encoding="utf-8-sig")):
    if not row or row[0].startswith("#"):
        continue
    gid, a, b, style, name = [x.strip() for x in row[:5]]
    step = float(row[5]) if len(row) > 5 and row[5].strip() else 0.25
    t0, t1 = sec(a), sec(b)
    g = os.path.join(outv, "graphs", f"{gid}_{style}_{name}")
    fr = os.path.join(g, "frames")
    if os.path.isdir(g):
        shutil.rmtree(g)
    os.makedirs(fr)
    tmp = os.path.join(g, "_tmp"); os.makedirs(tmp)
    # exact sample times: t0, t0+step, ...  (fps filter on a trimmed stream starting at t0)
    subprocess.run([FF, "-v", "error", "-ss", f"{t0:.3f}", "-i", os.path.join(d, "v.mp4"), "-t", f"{t1 - t0:.3f}",
                    "-vf", f"fps={1/step},scale=960:-2", "-q:v", "3", os.path.join(tmp, "x_%05d.jpg")],
                   check=True, creationflags=0x00004000)
    files = sorted(glob.glob(os.path.join(tmp, "*.jpg")))
    times = []
    for i, f in enumerate(files):
        t = t0 + i * step
        times.append(t)
        os.replace(f, os.path.join(fr, f"f_{lab(t)}.jpg"))
    os.rmdir(tmp)
    frames = sorted(glob.glob(os.path.join(fr, "*.jpg")))
    cols, rows, tw = 8, 6, 240
    th = int(tw * 9 / 16)
    per = cols * rows
    for p in range(0, len(frames), per):
        chunk = frames[p:p + per]
        nr = (len(chunk) + cols - 1) // cols
        sh = Image.new("RGB", (cols * tw, 34 + nr * (th + 20)), (16, 16, 16))
        dr = ImageDraw.Draw(sh)
        dr.text((6, 5), f"Jxmy | {title} | {vid} | {gid} {style}: {name} | every {step}s | page {p//per+1}",
                fill=(255, 255, 255), font=hfont)
        for k, f in enumerate(chunk):
            im = Image.open(f).resize((tw, th))
            x, y = (k % cols) * tw, 34 + (k // cols) * (th + 20)
            sh.paste(im, (x, y + 20))
            t = times[p + k]
            dr.text((x + 3, y + 2), f"{int(t//60)}:{t%60:05.2f}", fill=(255, 220, 0), font=font)
        sh.save(os.path.join(g, f"strip_p{p//per+1:02d}.jpg"), quality=85)
    print(gid, style, name, len(frames), "frames")
