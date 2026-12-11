"""Overview sheets for one video: 1 frame / 2 s, 10x8 tiles, each labelled with mm:ss.
usage: python -I scan.py <video_dir>"""
import os, sys, subprocess, glob
from PIL import Image, ImageDraw, ImageFont

FF = r"C:\Users\<user>\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
d = sys.argv[1]
step = 2.0
tmp = os.path.join(d, "scan_tmp"); os.makedirs(tmp, exist_ok=True)
out = os.path.join(d, "scan"); os.makedirs(out, exist_ok=True)
if not glob.glob(os.path.join(tmp, "*.jpg")):
    subprocess.run([FF, "-v", "error", "-i", os.path.join(d, "v.mp4"), "-vf", f"fps=1/{step},scale=256:-2",
                    "-q:v", "4", os.path.join(tmp, "s_%05d.jpg")], check=True,
                   creationflags=0x00004000)  # BELOW_NORMAL_PRIORITY_CLASS
files = sorted(glob.glob(os.path.join(tmp, "*.jpg")))
font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 18)
cols, rows = 10, 8
w, h = Image.open(files[0]).size
per = cols * rows
for si in range(0, len(files), per):
    sheet = Image.new("RGB", (cols * w, rows * (h + 22)), (20, 20, 20))
    dr = ImageDraw.Draw(sheet)
    for k, f in enumerate(files[si:si + per]):
        idx = si + k
        t = idx * step  # approx (+-1 s); spans get a margin when cut
        im = Image.open(f)
        x, y = (k % cols) * w, (k // cols) * (h + 22)
        sheet.paste(im, (x, y + 22))
        dr.text((x + 4, y + 1), f"{int(t//60)}:{t%60:04.1f}", fill=(255, 230, 0), font=font)
    t0 = si * step
    sheet.save(os.path.join(out, f"scan_{int(t0//60):02d}m{int(t0%60):02d}s.jpg"), quality=82)
print(len(files), "frames", (len(files) + per - 1) // per, "sheets")
