"""ref_card.py: one reference = its pictures + the words said over them + why it is used there.

  words <captions.vtt|.txt> <start> <end>          print what is said before, during and after (times m:ss or seconds)
  card  --frames first.jpg [middle.jpg ...] finished.jpg --source "<creator, video id, time>"
        (--captions FILE --at 5:34-6:33 | --said "<words you read>" | --no-words "<why there are none>")
        --shows "<what the picture does on those words>"  --job "<why it is there, no names, no sport, no colours>"
        --ours "<what OUR line means>"  --verdict use|move|out  --why "<one reason>"  --out card.jpg

The LAST frame is the finished picture and is drawn big. "move" = only the way it is made is taken, not the idea.
Captions: YouTube .vtt, or a .txt with [mm:ss] stamps. Open the saved card with Read before you send it.
"""
import argparse, html, re, sys


def secs(s):
    n = 0.0
    for p in str(s).split(":"):
        n = n * 60 + float(p)
    return n


def stamp(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def load(path):
    """[(second, text)], YouTube's rolling repeats removed."""
    raw, out, t = html.unescape(open(path, encoding="utf-8-sig", errors="replace").read()), [], None
    raw = re.sub(r"\[\s*(music|laughter|applause|__)\s*\]", "", raw, flags=re.I)
    if "-->" in raw:
        for line in raw.splitlines():
            m = re.match(r"\s*([\d:.,]+)\s+-->", line)
            if m:
                t = secs(m[1].replace(",", "."))
                continue
            line = re.sub(r"<[^>]+>", "", line).strip()
            if t is not None and line and not line.isdigit() and not (out and line in [x[1] for x in out[-2:]]):
                out.append((t, line))
    else:
        for m in re.finditer(r"\[(\d+(?::\d+)+(?:\.\d+)?)\]([^\[]*(?:\[(?!\d+:)[^\[]*)*)", raw):
            if m[2].strip():
                out.append((secs(m[1]), " ".join(m[2].split())))
    if not out:
        sys.exit(f"ref_card: no timed words in {path}. Say so on the card (--no-words), don't guess them.")
    return out


def said(path, a, b):
    """Words from a to b, starting with the caption line that is already running at a."""
    cap = load(path)
    first = max((t for t, _ in cap if t <= a), default=a)
    return " ".join(x for t, x in cap if first <= t < b)


def card(o):
    from PIL import Image, ImageDraw, ImageFont
    if len(o.job.split()) < 5 or len(o.shows.split()) < 5 or len(o.ours.split()) < 4:
        sys.exit("ref_card: --shows, --job and --ours are sentences. Write them after reading the words and opening the finished frame.")
    if o.captions and not o.at:
        sys.exit("ref_card: --captions needs --at start-end")
    guess = False
    if o.captions:
        a, b = (secs(x) for x in o.at.split("-"))
        words = said(o.captions, a, b)
    elif o.said:
        words = o.said
    elif o.no_words:
        words, guess = "NO WORDS: " + o.no_words + ". The reason below is a guess.", True
    else:
        sys.exit("ref_card: what is being said there? Give --captions and --at, --said, or --no-words with the reason.")

    def font(size, bold=False):
        try:
            return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
        except OSError:
            return ImageFont.load_default(size)

    W, P, BW = 1920, 30, 1300
    ims = [Image.open(f).convert("RGB") for f in o.frames]
    small, big = ims[:-1][-3:], ims[-1]

    def fit(im, w, h):
        k = min(w / im.width, h / im.height)
        return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)

    big = fit(big, BW if small else W - 2 * P, 731)
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))

    def wrap(text, f, width):
        lines, cur = [], ""
        for w in text.split():
            if cur and probe.textlength(cur + " " + w, font=f) > width:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        return lines + [cur]

    if len(words) > 520:
        words = words[:250].rsplit(" ", 1)[0] + " [...] " + words[-250:].split(" ", 1)[-1]
    colour = {"use": (70, 210, 150), "move": (255, 200, 80), "out": (255, 110, 100)}[o.verdict]
    tag = {"use": "USE IT", "move": "ONLY HOW IT'S MADE", "out": "OUT"}[o.verdict]
    rows = [("They're saying", words, (255, 150, 140) if guess else (190, 195, 200), 24), ("What the picture does", o.shows, (244, 244, 239), 28),
            ("Why it's there", o.job, (244, 244, 239), 28), ("What our line says", o.ours, (120, 200, 255), 28), (tag, o.why, colour, 28)]
    body = [(h, wrap(t, font(s), W - 2 * P - 380), c, s) for h, t, c, s in rows]
    top = 70 + big.height + 24
    c = Image.new("RGB", (W, top + sum(len(ls) * (s + 10) + 18 for _, ls, _, s in body) + P), (18, 20, 22))
    d = ImageDraw.Draw(c)
    d.text((P, 20), o.source, font=font(28, True), fill=(255, 220, 90))
    c.paste(big, (P, 70))
    y = 70
    for im in small:
        im = fit(im, W - 3 * P - BW, (big.height - 2 * 14) // 3)
        c.paste(im, (2 * P + BW, y))
        y += im.height + 14
    y = top
    for h, ls, col, s in body:
        d.text((P, y), h, font=font(25, True), fill=col)
        for l in ls:
            d.text((P + 380, y), l, font=font(s), fill=col)
            y += s + 10
        y += 18
    c.save(o.out, quality=90)
    print(f"saved {o.out}. Open it with Read: is the big picture the FINISHED one, and do the sentences fit it?")


def main():
    if len(sys.argv) == 5 and sys.argv[1] == "words":
        a, b = secs(sys.argv[3]), secs(sys.argv[4])
        for t, x in load(sys.argv[2]):
            if a - 20 <= t <= b + 12:
                print(f"{'  ' if t < a - 3 or t > b else '> '}[{stamp(t)}] {x}")
        return
    if len(sys.argv) < 2 or sys.argv[1] != "card":
        sys.exit(__doc__)
    p = argparse.ArgumentParser(usage=__doc__)
    for k in ("source", "shows", "job", "ours", "why", "out"):
        p.add_argument("--" + k, required=True)
    for k in ("captions", "at", "said", "no-words"):
        p.add_argument("--" + k)
    p.add_argument("--frames", nargs="+", required=True)
    p.add_argument("--verdict", choices=("use", "move", "out"), required=True)
    card(p.parse_args(sys.argv[2:]))


if __name__ == "__main__":
    main()
