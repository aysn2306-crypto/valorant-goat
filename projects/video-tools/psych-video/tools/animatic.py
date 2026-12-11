"""Baseline scratch video (animatic) from a script recording sheet.

Every spoken line becomes a card with its text and its SCREEN cue, timed at the speaking rate; every CLIP and
GRAPHIC becomes a coloured placeholder card timed from its source timestamps. No footage, no audio: it shows the
running order, the runtime and the screen mix before anything is recorded.

    python3 animatic.py DRAFT-2.md OUT_DIR [--wps 3.7]  (3.7 = ay's measured League pace: vo-1121c, 2,223 words in 9:52)
Writes OUT_DIR/animatic.mp4 (960x540, 30 fps), OUT_DIR/timeline.csv and OUT_DIR/REPORT.md.
"""
import csv, os, re, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 960, 540
F = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
font = lambda s, w="Regular": ImageFont.truetype(F % w, s)
# three fields (talk / footage / graph) so the screen mix is visible at a glance
COL = {"talk": ("#141414", "#f2efe8"), "clip": ("#2b3a4a", "#f2efe8"), "graphic": ("#e8e2d4", "#141414"),
       "card": ("#c8501e", "#ffffff"), "slot": ("#5a2a2a", "#ffffff")}
ACCENT = "#c8501e"


def secs(a):
    p = [int(x) for x in a.split(":")]
    return p[0] * 60 + p[1] if len(p) == 2 else p[0]


def clip_len(t):
    m = re.search(r"cut to about (\d+) s", t)
    if m: return float(m.group(1))
    m = re.search(r"(\d+:\d+)-(\d+:\d+)", t)
    if m: return max(3.0, min(30.0, secs(m.group(2)) - secs(m.group(1))))
    m = re.search(r"\b(\d+)-(\d+) s\b", t)
    if m: return max(3.0, min(30.0, int(m.group(2)) - int(m.group(1))))
    if "word card" in t or "title over" in t: return 2.5
    qs = re.findall(r'"([^"]+)"', t)
    return max(3.0, len(max(qs, key=len).split()) / 2.0 * 1.5) if qs else 5.0  # quote card: 1.5x reading time (R15)


def parse(path, wps):
    segs, chap = [], ""
    for l in open(path, encoding="utf-8"):
        l = l.rstrip()
        if l.startswith("## "):
            chap = l[3:].split(" (")[0]
            if chap.startswith("What changed"): break
            continue
        m = re.match(r"^\*\*\[([^\]]+)\]\*\*(.*)$", l)
        if m:
            n, rest = m.groups()
            if "(cut" in rest[:10]: continue
            parts = [p.strip() for p in rest.split(" · ")]
            body = parts[-1]
            screen = next((p[7:].strip() for p in parts if p.startswith("SCREEN:")), "")
            if body.startswith("[SLOT"):
                segs.append(dict(kind="slot", n=n, chap=chap, text="Los Ratones slot (after 5 Dec)", sub=body[:160], dur=35.0))
            elif body.startswith("[AY"):
                segs.append(dict(kind="slot", n=n, chap=chap, text="ay's own line", sub=body[:160], dur=6.0))
            else:
                segs.append(dict(kind="talk", n=n, chap=chap, text=body, sub=screen,
                                 dur=round(len(body.split()) / wps + 0.4, 2)))
            continue
        m = re.match(r"^(CLIP [^:]+|GRAPHIC \d+|END CARD):\s*(.*)$", l)
        if m:
            tag, t = m.groups()
            kind = "graphic" if tag.startswith("GRAPHIC") else "card" if ("word card" in t or "title over" in t or tag == "END CARD") else "clip"
            d = 8.0 if kind == "graphic" else 5.0 if tag == "END CARD" else clip_len(t)
            qs = re.findall(r'"([^"]+)"', t); q = max(qs, key=len) if qs else None
            segs.append(dict(kind=kind, n=tag, chap=chap, text=q if q and kind == "clip" else t.split(" (")[0][:120],
                             sub=t, dur=d))
    return segs


def draw(seg, path, t0):
    bg, fg = COL[seg["kind"]]
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    d.text((40, 28), seg["chap"].upper(), font=font(16, "SemiBold"), fill=ACCENT if seg["kind"] != "card" else fg)
    lab = {"talk": "ay talks", "clip": "FOOTAGE / QUOTE (ay silent)", "graphic": "GRAPHIC", "card": "WORD CARD", "slot": "TO WRITE"}[seg["kind"]]
    d.text((40, 52), f'{seg["n"]}  ·  {lab}  ·  {int(t0 // 60)}:{int(t0 % 60):02d}', font=font(14), fill=fg)
    y = 120
    for ln in textwrap.wrap(seg["text"], 46)[:7]:
        d.text((40, y), ln, font=font(28, "SemiBold"), fill=fg); y += 38
    if seg["sub"]:
        y = max(y + 20, 390)
        for ln in textwrap.wrap(("On screen: " if seg["kind"] == "talk" else "") + seg["sub"], 100)[:4]:
            d.text((40, y), ln, font=font(15), fill=fg); y += 21
    d.text((W - 230, H - 30), "baseline scratch, no footage", font=font(13), fill=fg)
    im.save(path)


def main():
    src, out = sys.argv[1], sys.argv[2]
    wps = float(sys.argv[sys.argv.index("--wps") + 1]) if "--wps" in sys.argv else 3.7
    os.makedirs(f"{out}/frames", exist_ok=True)
    segs = parse(src, wps); t = 0.0; lst = []
    with open(f"{out}/timeline.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["start", "dur", "kind", "id", "chapter", "text"])
        for i, s in enumerate(segs):
            p = f"{out}/frames/{i:03d}.png"; draw(s, p, t)
            w.writerow([f"{int(t // 60)}:{t % 60:05.2f}", s["dur"], s["kind"], s["n"], s["chap"], s["text"][:90]])
            lst += [f"file '{os.path.abspath(p)}'", f"duration {s['dur']}"]; s["start"] = t; t += s["dur"]
    lst.append(f"file '{os.path.abspath(p)}'")
    open(f"{out}/frames/list.txt", "w").write("\n".join(lst) + "\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{out}/frames/list.txt",
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
                    f"{out}/animatic.mp4"], check=True)
    # report: runtime, chapters, screen mix, longest talking run without a clip (APPLY-PLAN A18 / LESSONS 14)
    tot = {}; chaps = {}; run = best = 0.0; best_at = ""
    for s in segs:
        tot[s["kind"]] = tot.get(s["kind"], 0) + s["dur"]
        chaps.setdefault(s["chap"], [s["start"], 0.0]); chaps[s["chap"]][1] += s["dur"]
        if s["kind"] == "talk" and not s["sub"]:
            run += s["dur"]
            if run > best: best, best_at = run, s["n"]
        else: run = 0.0
    fmt = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
    r = [f"# Baseline scratch video: report", f"Source: `{os.path.basename(src)}`, speaking rate {wps} words a second.", "",
         f"**Runtime: {fmt(t)}**", "", "| Chapter | Starts | Length |", "|---|---|---|"]
    r += [f"| {c} | {fmt(v[0])} | {fmt(v[1])} |" for c, v in chaps.items()]
    r += ["", "| On screen | Seconds | Share |", "|---|---|---|"]
    r += [f"| {k} | {v:.0f} | {100 * v / t:.0f}% |" for k, v in sorted(tot.items(), key=lambda x: -x[1])]
    r += ["", f"Longest talking run with nothing new on screen (no clip, card, graphic or SCREEN cue): **{best:.0f} s**, ending at line {best_at}."]
    open(f"{out}/REPORT.md", "w").write("\n".join(r) + "\n")
    print("\n".join(r))


if __name__ == "__main__":
    main()
