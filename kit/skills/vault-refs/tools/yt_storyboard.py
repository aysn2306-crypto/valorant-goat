# Whole-video overview from YouTube's storyboard sprites (the hover-preview frames), no download of the video.
# Runs on ay's PC (YouTube is blocked from cloud containers). NEVER open YouTube in a browser to get the spec:
# pass the 11-character video id and the script reads the spec from the watch page itself, with no window.
#   python yt_storyboard.py <video id> <out.jpg> [cols] [every_n]
#   -> one numbered contact sheet, each cell labelled with its time (m:ss), so you can pick the seconds worth a
#      full-size still (frames.py at, on the downloaded video). SB_LEVEL picks the sprite size, SB_CHUNK splits sheets.
import sys, io, urllib.request
from PIL import Image, ImageDraw, ImageFont

spec, out = sys.argv[1], sys.argv[2]
if len(spec) == 11 and "|" not in spec:          # a video id: read the spec from the watch page (no cookies needed)
    import re
    try:
      html = urllib.request.urlopen(urllib.request.Request("https://www.youtube.com/watch?v=" + spec + "&hl=en",
        headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en", "Cookie": "CONSENT=YES+1"}), timeout=20).read().decode("utf-8", "ignore")
    except Exception as e:
      sys.exit(f"could not read the watch page ({e}). In a cloud container YouTube is blocked: run this on ay's PC.")
    m = re.search(r'"playerStoryboardSpecRenderer":\{"spec":"([^"]+)"', html)
    if not m:
        sys.exit("no storyboard spec found for " + spec)
    spec = m.group(1).replace("\\u0026", "&")
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 10
every = int(sys.argv[4]) if len(sys.argv) > 4 else 1
parts = spec.split("|")
base = parts[0]
levels = parts[1:]
import os
L = int(os.environ.get("SB_LEVEL", len(levels) - 1))   # default highest level = biggest frames; SB_LEVEL=2 for 160x90
w, h, count, gc, gr, interval, name, sigh = levels[L].split("#")
w, h, count, gc, gr, interval = int(w), int(h), int(count), int(gc), int(gr), int(interval)
if interval == 0:
    interval = 1000
per = gc * gr
frames = []
for sheet in range((count + per - 1) // per):
    url = base.replace("$L", str(L)).replace("$N", name.replace("$M", str(sheet))) + "&sigh=" + sigh.replace("rs$", "rs%24")
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read()
    except Exception as e:
        print("sheet", sheet, "failed", e)
        continue
    im = Image.open(io.BytesIO(data)).convert("RGB")
    for k in range(per):
        i = sheet * per + k
        if i >= count:
            break
        x, y = (k % gc) * w, (k // gc) * h
        frames.append((i, im.crop((x, y, x + w, y + h))))
frames = frames[::every]
chunk = int(os.environ.get("SB_CHUNK", "0")) or len(frames)
allframes = frames
for ci in range(0, len(allframes), chunk):
  frames = allframes[ci:ci + chunk]
  outc = out if chunk >= len(allframes) else out.replace(".jpg", f"_{ci // chunk + 1}.jpg")
  rows = (len(frames) + cols - 1) // cols
  sheet = Image.new("RGB", (cols * w, rows * (h + 14)), (20, 20, 20))
  d = ImageDraw.Draw(sheet)
  try:
      f = ImageFont.truetype("arial.ttf", 11)
  except OSError:
      f = ImageFont.load_default()
  for j, (i, im) in enumerate(frames):
      x, y = (j % cols) * w, (j // cols) * (h + 14)
      sheet.paste(im, (x, y + 14))
      t = i * interval // 1000
      d.text((x + 3, y + 1), f"{t // 3600}:{t // 60 % 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}", fill=(255, 230, 120), font=f)
  sheet.save(outc, quality=85)
  print("SHEET", outc, len(frames), "frames, every", interval * every / 1000, "s, size", sheet.size)
