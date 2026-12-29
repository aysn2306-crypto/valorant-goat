"""One sheet of covers for a YouTube search, so a search is judged by eye before any video is opened.

python yt_search_sheet.py "chess board one piece lit" OUTDIR [--shorts] [--n 20]
Writes <slug>.jpg (numbered covers with length and views) and <slug>.tsv (number, id, length, views, channel, title).
No sign-in, no download of any video. Needs: pip install pillow.
"""
import argparse, io, json, pathlib, re, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("query"); ap.add_argument("out")
ap.add_argument("--shorts", action="store_true"); ap.add_argument("--n", type=int, default=20)
a = ap.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
slug = re.sub(r"[^a-z0-9]+", "-", a.query.lower()).strip("-")[:50] + ("-shorts" if a.shorts else "")


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en"}), timeout=30).read()


u = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(a.query) + ("&sp=EgIQCQ%253D%253D" if a.shorts else "")
m = None
for _ in range(4):  # now and then the page comes back in another shape: ask again
    m = m or re.search(r"var ytInitialData = (\{.*?\});</script>", get(u).decode("utf8", "ignore"), re.S)
if not m:
    raise SystemExit("no results came back, reword the search")
data = json.loads(m.group(1))
rows, seen = [], set()


def text(x):
    return (x or {}).get("simpleText") or "".join(r["text"] for r in (x or {}).get("runs", []))


def walk(o):
    if isinstance(o, dict):
        v = o.get("videoRenderer")
        if v:
            rows.append((v["videoId"], text(v.get("lengthText")), text(v.get("shortViewCountText")), text(v.get("ownerText")), text(v.get("title"))))
        s = o.get("shortsLockupViewModel")
        if s:
            m = re.search(r'"videoId": ?"([\w-]{11})"', json.dumps(s))
            t = s.get("overlayMetadata", {})
            if m:
                rows.append((m.group(1), "short", t.get("secondaryText", {}).get("content", ""), "", t.get("primaryText", {}).get("content", "")))
        for x in o.values():
            walk(x)
    elif isinstance(o, list):
        for x in o:
            walk(x)


walk(data)
rows = [r for r in rows if not (r[0] in seen or seen.add(r[0]))][: a.n]
W, H, cols = 320, 180, 5
sheet = Image.new("RGB", (W * cols, (H + 34) * -(-len(rows) // cols)), "black")
d, f = ImageDraw.Draw(sheet), ImageFont.load_default(size=13)
for i, r in enumerate(rows):
    x, y = i % cols * W, i // cols * (H + 34)
    try:
        im = Image.open(io.BytesIO(get(f"https://i.ytimg.com/vi/{r[0]}/mqdefault.jpg"))).convert("RGB")
        sheet.paste(im.resize((W, H)), (x, y))
    except Exception as e:
        d.text((x + 5, y + 5), str(e)[:40], font=f)
    d.text((x + 3, y + H + 1), f"{i+1}. {r[1]} {r[2]} {r[3]}"[:46], font=f, fill="yellow")
    d.text((x + 3, y + H + 16), r[4][:46], font=f, fill="white")
sheet.save(out / f"{slug}.jpg", quality=85)
(out / f"{slug}.tsv").write_text("".join(f"{i+1}\t" + "\t".join(r) + "\n" for i, r in enumerate(rows)))
print(out / f"{slug}.jpg", len(rows))
