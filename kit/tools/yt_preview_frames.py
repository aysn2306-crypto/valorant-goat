"""Frame study from YouTube's own preview images, for when the video itself can't be downloaded.

python yt_preview_frames.py VIDEO_ID OUTDIR [--cols 6]
Writes frames/<id>_tSSS.SS.jpg (160x90, about one per second), sheet_NN.jpg (time-labelled), dense_NN.jpg (the tiny
48x27 set, 100 frames over the whole clip) and still_1..3.jpg (HD automatic stills near 25, 50 and 75 percent).
Times come from the interval YouTube publishes with the images (spreading frames over the clip length runs up to 2 s
early by the end). Needs: pip install yt-dlp pillow. If YouTube asks for a sign-in, stop and use another source.
"""
import argparse
import io
import json
import pathlib
import urllib.request

import yt_dlp
from PIL import Image, ImageDraw, ImageFont
from yt_dlp.extractor.youtube import YoutubeIE

ap = argparse.ArgumentParser()
ap.add_argument("id")
ap.add_argument("out")
ap.add_argument("--cols", type=int, default=6)
args = ap.parse_args()
out = pathlib.Path(args.out)
(out / "frames").mkdir(parents=True, exist_ok=True)
font = ImageFont.load_default(size=14)

specs, original = [], YoutubeIE._extract_storyboard


def keep_spec(self, responses, duration):
    for r in responses:
        spec = (r.get("storyboards") or {}).get("playerStoryboardSpecRenderer", {}).get("spec")
        if spec:
            specs.append(spec)
            break
    return original(self, responses, duration)


YoutubeIE._extract_storyboard = keep_spec
with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "ignore_no_formats_error": True}) as y:
    info = y.extract_info("https://www.youtube.com/watch?v=" + args.id, download=False)
boards = sorted((f for f in info.get("formats") or [] if f["format_id"].startswith("sb")), key=lambda f: f["width"])
if not boards or not specs:
    raise SystemExit("no preview images came back for this video")
levels = [x.split("#") for x in specs[0].split("|")[1:]]


def read(url):
    return urllib.request.urlopen(url).read()


def frames(board, level):
    """[(seconds, image)] of one preview set"""
    w, h, total = board["width"], board["height"], int(level[2])
    step = int(level[5]) / 1000 or info["duration"] / total
    found = []
    for part in board["fragments"]:
        im = Image.open(io.BytesIO(read(part["url"]))).convert("RGB")
        cols = max(1, round(im.width / w))
        cw = im.width / cols
        for k in range(cols * max(1, round(im.height / h))):
            if len(found) < total:
                x, top = round(k % cols * cw), k // cols * h
                found.append(im.crop((x, top, round(x + cw), top + h)))
    return [(k * step, im) for k, im in enumerate(found) if k * step <= info["duration"] + .5]


def sheets(items, name, width, cols, per):
    for s in range(0, len(items), per):
        block = items[s:s + per]
        h = round(width * block[0][1].height / block[0][1].width)
        page = Image.new("RGB", (cols * width, -(-len(block) // cols) * (h + 18) + 20), "#111")
        d = ImageDraw.Draw(page)
        d.text((4, 2), f"{args.id} {info['title'][:80]}", fill="white", font=font)
        for n, (t, im) in enumerate(block):
            x, top = n % cols * width, 20 + n // cols * (h + 18)
            page.paste(im.resize((width, h)), (x, top + 18))
            d.text((x + 3, top), f"t={t:.2f}", fill="#ffd84a", font=font)
        page.save(out / f"{name}_{s // per + 1:02d}.jpg", quality=88)


big, small = frames(boards[-1], levels[-1]), frames(boards[0], levels[0])
for t, im in big:
    im.save(out / "frames" / f"{args.id}_t{t:06.2f}.jpg", quality=93)
sheets(big, "sheet", 240, args.cols, args.cols * 7)
sheets(small, "dense", 160, 10, 100)
for n in (1, 2, 3):
    for quality in ("maxres", "sd", "hq"):
        try:
            (out / f"still_{n}.jpg").write_bytes(read(f"https://i.ytimg.com/vi/{args.id}/{quality}{n}.jpg"))
            break
        except OSError:
            continue
(out / "meta.json").write_text(json.dumps({"id": args.id, "title": info["title"], "channel": info.get("channel"),
                                           "duration": info["duration"], "frames": len(big), "dense": len(small)}))
print(args.id, info["duration"], "s,", len(big), "frames,", len(small), "dense")
