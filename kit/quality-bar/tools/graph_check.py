#!/usr/bin/env python3
"""Graph check: can a viewer read every graph? Axes with names and values, the numbers the line says, bars that stand on one line.

Why (1 Jan 2027): a draft with four graphs without a single number on an axis passed every check we had, because no check looked at axes.
The reference beside them had its numbers; ours had dropped them, and nobody compared the two before ay did.

GRAPHS.csv is written BEFORE the code, one row for each drawn scene. Columns:
  id     the scene's id in timeline.json (the gate takes its times from there)
  start, end   seconds in the render; only needed without a timeline
  kind   plotted: line, bars, scatter, dots, arrows     other graphs: pie, unit, spider
         no graph: list, table, map, photo, card, title, film, art     never again (ay 1 Jan 2027): dial, podium, blocks
  x, y   "NAME ON SCREEN: first value .. last value", or "NAME: on marks" when every bar or dot carries its own number,
         or "names" for a side that measures nothing: each bar has its team, player or year at its foot, or dots are only spread out
  lines  the script lines said over it, e.g. "94" or "94, 95"
  point  the one thing a viewer learns from it, as a sentence
  who    the players and teams it is about and how they are shown: "Faker: face; T1: logo", or "nobody"
  ref    the reference frame it is built from: a full size picture file, its axis numbers readable. A plotted graph can't go without
  look   after the render: what the held frame says to somebody who can't hear us, with one thing read off it in "quotes"
For a scene that is no graph only id, kind (and start, end) are needed.

What a machine sees: R1 a row with something missing, R2 a kind ay threw out, R3 a graph nobody listed (two axis lines on a frame), R4 an axis
without its name or values, R5 a number the line says that no graph of that line shows, R6 a bar wider than the rest or not standing on the
same line, R7 no reference picture, R8 a "look" that isn't on the frame, R9 years with a slash, a list that runs on to an empty 11, gold at 15 (WARN).
What it can't see is on the sheets it writes (ours beside the reference, two a page): open every page. See BY_EYE below.

  python3 -I graph_check.py draft.mp4 --graphs GRAPHS.csv --script SCRIPT.md --out qa/graphs        exit 1 on any FAIL
  python3 -I graph_check.py draft.mp4 --out qa/graphs        no list yet: every 2 s, finds R3, R4 and R9 only
Needs ffmpeg, numpy, opencv-python-headless, rapidocr-onnxruntime. About a second a frame on one core, four at a time."""
import argparse, csv, difflib, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import get_context
import numpy as np

# spawn, not fork: qa_gate.py has the text reader loaded already, and forked helpers inherit its locks and hang
Pool = get_context("spawn").Pool
PF = os.environ.get("PROJECT_FILES", "/mnt/project-files")
PLOT, OTHER = {"line", "bars", "scatter", "dots", "arrows"}, {"pie", "unit", "spider"}
NOT, NEVER = {"list", "table", "map", "photo", "card", "title", "film", "art"}, {"dial", "podium", "blocks"}
NUM = re.compile(r"^[+\-−–~#]?\d[\d,]*(?:\.\d+)?\s?(?:%|[KkMm]|ST|ND|RD|TH|LP)?$", re.I)
BY_EYE = """By eye, on every sheet, ours beside the reference:
[ ] What does the reference write on its axes and beside its dots? Ours has the same, or a reason
[ ] Read without the voice: what is measured, who is best, by how much
[ ] Values are in something a viewer knows (wins, games, places, %), not "better"
[ ] The player or team the line is about has a face or a logo on the graph, and nothing sits on it
[ ] Bars start at zero, or the break is drawn. The first bar stands at the axis, the plot is filled from left to right
[ ] The point is the thing you see first. It is a graph a fan would stop at, not boxes, blocks or stock shapes
[ ] not-graphs-*.jpg: none of them is a graph after all"""


def ocr_init():
    global ENG
    import cv2; cv2.setNumThreads(1)
    from rapidocr_onnxruntime import RapidOCR
    ENG = RapidOCR(intra_op_num_threads=1)


def num(t):
    """'+1,200' -> 1200.0, '75%' -> 75.0, 'O' read for a nought -> 0; None when it is a word"""
    t = re.sub(r"^[A-Za-z](?=[+\-])", "", t.strip()).replace(" ", "").replace("−", "-").replace("–", "-")
    if re.fullmatch(r"[+\-]?[\dOo][\dOo,.]*%?", t): t = re.sub("[Oo]", "0", t)
    if not NUM.match(t): return None
    k = 1000 if re.search(r"\dk$", t, re.I) else 1
    return float(re.sub(r"[^\d.\-]", "", t)) * k


def scale(toks, axis):
    """values that sit on one line in even steps, or four or more that only rise or only fall: an axis. axis 1 = up the side, 0 = along the bottom"""
    o = 1 - axis; best = []
    for a in toks:
        for edge in (0, 1, 2):                                      # left, middle or right edges in line
            e = lambda b: (b[o], (b[o] + b[o + 2]) / 2, b[o + 2])[edge]
            g = sorted({(round((b[axis] + b[axis + 2]) / 2, 3), b[5]) for b in toks if abs(e(b) - e(a)) < 0.012})
            if len(g) < 3: continue
            p, v = np.array(g).T; tries = []
            for i in range(len(g)):                                 # a stray number in the same column must not spoil it
                for j in range(i + 1, len(g)):
                    if p[j] - p[i] > 0.05 and v[i] != v[j]:
                        k = (v[j] - v[i]) / (p[j] - p[i]); tries.append(np.abs(v[i] + k * (p - p[i]) - v) <= abs(v[j] - v[i]) * 0.04)
            d = np.diff(v)
            if len(g) > 3 and ((d > 0).all() or (d < 0).all()): tries.append(np.ones(len(g), bool))
            for k in tries:
                if k.sum() > max(2, len(best)) and np.ptp(p[k]) > 0.15: best = [x for x, y in zip(g, k) if y]
    return best


def edge_figures(img, have):
    """single figures on an axis ("0", "2", "5") that the reader's text finder skips: every small blob at the left, right and bottom edge, read one by one"""
    import cv2
    h, w = img.shape[:2]; g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); f = h / 1080; out, box, cut = [], [], []
    m = (np.abs(g.astype(int) - cv2.medianBlur(g, 2 * int(20 * f) + 1)) > 45).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, max(3, int(11 * f))), np.uint8))
    _, _, st, _ = cv2.connectedComponentsWithStats(m)
    for x, y, bw, bh, n in st[1:]:
        cx, cy = (x + bw / 2) / w, (y + bh / 2) / h
        if not (14 * f < bh < 60 * f and 5 * f < bw < 90 * f and (cx < 0.2 or cx > 0.8 or cy > 0.78)): continue
        if any(b[0] - 0.004 < cx < b[2] + 0.004 and b[1] - 0.004 < cy < b[3] + 0.004 for b in have): continue
        q = int(4 * f) + 2; box.append((x / w, y / h, (x + bw) / w, (y + bh) / h)); cut.append(np.hstack([img[max(0, y - q):y + bh + q, max(0, x - q):x + bw + q]] * 3))
        if len(cut) > 60: break
    rec = getattr(ENG, "text_recognizer", None) or ENG.text_rec; t = rec(cut)[0] if cut else []
    for b, (x, c) in zip(box, [q[:2] for q in t]):                 # one figure alone is misread, three of the same in a row are not
        x = x.replace(" ", ""); k = len(x) // 3
        if k and x == x[:k] * 3 and float(c) > 0.55 and num(x[:k]) is not None: out.append((*b, x[:k]))
    return out


def axis_lines(gray):
    """(x, bottom y, top y) of a thin straight line up the side and (left, right, y) of one along the bottom, 0..1, or None"""
    import cv2
    h, w = gray.shape; e = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 0), 15, 45)
    L = cv2.HoughLinesP(e, 1, np.pi / 180, 90, minLineLength=int(h * 0.3), maxLineGap=6)
    L = [] if L is None else np.asarray(L).reshape(-1, 4).tolist()
    V = [(x0 / w, max(y0, y1) / h, min(y0, y1) / h) for x0, y0, x1, y1 in L if abs(x0 - x1) <= 1 and x0 < w * 0.45]
    H = [(min(x0, x1) / w, max(x0, x1) / w, y0 / h) for x0, y0, x1, y1 in L if abs(y0 - y1) <= 1 and abs(x1 - x0) > w * 0.4]
    thin = lambda x, y0, y1: np.median(np.abs(gray[int(y0 * h):int(y1 * h), max(0, int(x * w) - 20)].astype(int) - gray[int(y0 * h):int(y1 * h), min(w - 1, int(x * w) + 20)])) < 9
    for x, b, t in sorted(V, key=lambda q: q[2] - q[1]):
        for l, r, y in H:
            if abs(l - x) < 0.02 and abs(y - b) < 0.03 and r - x > 0.4 and thin(x, t, b): return (x, b, t), (l, r, y)
    return None


def bars(img, ax, words=()):
    """runs of colour standing on or hanging from the longest flat line: [(left, width)] in px. Letters are no bars: words = text boxes"""
    import cv2
    h, w = img.shape[:2]; g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    L = cv2.HoughLinesP(cv2.Canny(g, 40, 120), 1, np.pi / 180, 90, minLineLength=int(w * 0.3), maxLineGap=8)
    if L is None: return []
    best = []
    for y in {int(q[1]) for q in np.asarray(L).reshape(-1, 4) if abs(q[1] - q[3]) <= 1 and h * 0.2 < q[1] < h * 0.95}:
        for dy in (-11, 11):
            if not 0 < y + dy < h: continue
            s = img[y + dy].astype(int); bg = np.median(s, axis=0); on = np.abs(s - bg).sum(1) > 60
            if on.mean() > 0.5: on = np.abs(s - np.percentile(s, 10, axis=0)).sum(1) > 60
            d = np.diff(np.r_[0, on, 0]); r = [(a, b - a) for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]) if b - a > 2]
            r = [q for q in r if not any(x0 * w - 2 <= q[0] and q[0] + q[1] <= x1 * w + 2 and y0 * h - 2 <= y + dy <= y1 * h + 2 for x0, y0, x1, y1, *_ in words)]
            if len(r) > len(best): best = r
    return best


def read(job):
    import cv2
    path, t, kind = job; img = cv2.imread(path)
    if img is None: return None
    h, w = img.shape[:2]; r, _ = ENG(img); r = r or []
    tk = [(min(p[0] for p in b) / w, min(p[1] for p in b) / h, max(p[0] for p in b) / w, max(p[1] for p in b) / h, s) for b, s, c in r if float(c) > 0.5]
    if kind in PLOT: tk += edge_figures(img, tk)
    n = [(*b, num(b[4])) for b in tk if num(b[4]) is not None]
    for x0, y0, x1, y1, s in tk:                                    # "-18-16-14" or "300 400": a row of ticks read as one word
        g = [m for m in re.finditer(r"[+\-−]?\d[\d,]*%?", s)]
        if len(g) > 1 and re.fullmatch(r"(?:\s*[+\-−]\d+%?){2,}|\d+(?:\s+\d+)+", s.strip()):
            n += [(x0 + (x1 - x0) * m.start() / len(s), y0, x0 + (x1 - x0) * m.end() / len(s), y1, m.group(), num(m.group())) for m in g]
    return dict(t=t, w=w, path=path, text=[b[4] for b in tk], box=tk, up=scale(n, 1), along=scale(n, 0), axes=axis_lines(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)), bars=bars(img, 0, tk) if kind == "bars" else [])


def flat(s): return re.sub(r"[^a-z0-9%+\-]", "", s.lower().replace("−", "-"))


def on_screen(name, texts):
    n, *a = [flat(x).replace("0", "o") for x in [name, *texts]]              # the reader takes a round O for a nought
    return bool(n) and (any(n in x or difflib.SequenceMatcher(None, n, x).ratio() > 0.8 for x in a) or n in "".join(a))


def tc(s): return f"{int(s // 60)}:{s % 60:04.1f}"


def said(script, ids):
    """figures in those script lines that a viewer expects to see: 69%, 210, 1,600. Years and small counts are left out"""
    out = []
    for i in ids:
        m = re.search(r"^\*\*\[?L?%s\]?\.?\*\*\s*(.+)$" % re.escape(i), script, re.M)
        if m: out += [(q.group(2), bool(q.group(1)), i) for q in re.finditer(r"(\b(?:over|about|almost|around|nearly) )?(?<![\w.,])(\d[\d,]*(?:\.\d+)?%?)(?![\w])(?! minutes?)", m.group(1))]
    out = [(v.rstrip(","), a, i) for v, a, i in out]
    return [(v, a, i) for v, a, i in out if "%" in v or (float(v.replace(",", "") or 0) > 10 and not re.fullmatch(r"(19|20)\d\d", v))]


def text_rules(f):
    y = [s for s in f["text"] if re.search(r"\b20\d\d\s?/\s?\d\d", s)]
    if y: yield "YEAR", y[0]
    for s in f["text"]:
        if re.search(r"g[o0]ld.{0,45}\b15\b", s, re.I): yield "WARN", f'R9 {tc(f["t"])}: "{s}". Never gold at 15 as the measure of a player or a team (ay 1 Jan 2027); only when the line is about that minute.'
    nr = [b for b in f["box"] if re.fullmatch(r"#?\d{1,2}", b[4].strip())]
    for b in nr:
        col = {num(q[4].strip("#")) for q in nr if abs(q[0] + q[2] - b[0] - b[2]) < 0.05}
        if num(b[4].strip("#")) == 11 and {10, 9} & col and not any(q is not b and q[0] > b[2] and abs(q[1] + q[3] - b[1] - b[3]) < 0.05 for q in f["box"]): yield "FAIL", f'R9 {tc(f["t"])}: an empty place 11 on the list. It starts at 10 (ay 1 Jan 2027).'


def check(render, rows, script="", out=".", listed=True):
    """rows: dicts with start and end filled in. Returns [(level, text)]"""
    R = []; os.makedirs(out, exist_ok=True); fd = os.path.join(out, "frames"); os.makedirs(fd, exist_ok=True); jobs = []
    for k, r in enumerate(rows):
        a, b = float(r["start"]), float(r["end"]); r["kind"] = (r.get("kind") or "").strip().lower(); r["_f"] = []
        for q in ([0.5, 0.96] if listed and r["kind"] in NOT else np.linspace(0.3, 0.96, min(10, max(4, int((b - a) / 3)))) if listed else [0.5]):
            jobs.append((k, a + (b - a) * q if (b - a) * (1 - q) > 0.15 else max(a, b - 0.15), r["kind"]))
    def grab(j):
        p = os.path.join(fd, f"{j[1]:08.2f}.png"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{j[1]:.2f}", "-i", render, "-frames:v", "1", p]); return (p, j[1], j[2])
    with ThreadPoolExecutor(4) as T: todo = list(T.map(grab, jobs))
    with Pool(min(4, os.cpu_count() or 1), ocr_init) as P: got = P.map(read, todo, chunksize=2)
    seen = {}; shown = {}; years = []
    for (k, *_), f in zip(jobs, got):
        if not f: continue
        rows[k]["_f"].append(f)
        for lv, s in text_rules(f):
            if lv == "YEAR": years.append((f["t"], s)); continue
            seen.setdefault(s.split(": ", 1)[1], (lv, s))
    R += seen.values()
    if years: R.append(("FAIL", f'R9 years with a slash ("{min(years)[1]}") at {", ".join(tc(t) for t, _ in sorted(years)[:40])}: years take a dash, 2022-24 (ay 1 Jan 2027).'))
    beside = {}                                                       # what scenes that are no graph show: it counts as shown, but asks nothing
    for r in rows:
        F, kind = r["_f"], r["kind"]; w = f'{r["id"]} ({tc(float(r["start"]))})'; add = lambda s, lv="FAIL": R.append((lv, f"{s[:2]} {w}: {s[3:]}"))
        if not F: add("R1 no frame could be read at these times."); continue
        for f in F:
            if f["axes"] and kind not in PLOT and (listed or not (f["up"] and (f["along"] or len(f["text"]) > 5))):
                add(f"R3 two axis lines on screen at {tc(f['t'])}" + (f', but the list calls it "{kind}".' if listed else ", and " + " and ".join(x for x, y in (("no values up the side", f["up"]), ("no values along the bottom", f["along"])) if not y) + ". Look at it.")); break
            if (not listed or kind in NOT) and f["along"] and not f["up"] and len(f["along"]) > 5: add(f"R3 values along the bottom but none up the side at {tc(f['t'])}. Look at it.", "WARN"); break
        if not listed: continue
        if kind in NEVER: add(f"R2 a {kind}: never again (ay 1 Jan 2027). Show the thing itself, or a graph with numbers."); continue
        if kind in NOT:
            for i in re.split(r"[,\s]+", (r.get("lines") or "").strip()):
                if i: beside.setdefault(i, set()).update(t.replace(",", "") for f in F for t in f["text"])
            continue
        if kind not in PLOT | OTHER: add(f'R1 kind "{kind}" is none of the kinds in the list at the top of graph_check.py.'); continue
        miss = [c for c in ("point", "who", "lines", "look") + (("x", "y") if kind in PLOT else ()) if not (r.get(c) or "").strip()]
        if miss: add("R1 empty in GRAPHS.csv: " + ", ".join(miss) + ".")
        T = [t for f in F for t in f["text"]]; nums = [n for n in map(num, T) if n is not None]
        ref = (r.get("ref") or "").strip(); rp = ref if ref.startswith("/") else os.path.join(PF, ref)
        r["_ref"] = rp if ref and os.path.isfile(rp) else None
        if kind in PLOT and not r["_ref"]: add(f'R7 no reference picture ({ref or "empty"}). Find one of the same kind (video-research/jxmy-graphs/MANIFEST.csv), or use a simpler picture.')
        if kind in PLOT:
            words = 0
            for c, side, where in (("x", "along", "along the bottom"), ("y", "up", "up the side")):
                v = (r.get(c) or "").strip()
                if not v: continue
                if v.lower() == "names": words += 1; continue
                name, _, val = v.partition(":")
                if not on_screen(name, T) and not re.fullmatch(r"\s*(19|20)\d\d\s*\.\.+\s*(19|20)\d\d\s*", val): add(f'R4 the name of the {c} axis, "{name.strip()}", is not on screen.')
                if "on marks" in val.lower():
                    if sum(bool(re.search(r"\d", t)) and not re.fullmatch(r"(19|20)\d\d", t.strip()) for t in F[-1]["text"]) < 2: add(f"R4 {c} axis: the bars or dots carry no numbers.")
                else:
                    d = [num(q) for q in re.findall(r"[+\-−#]?\d[\d,.]*%?", re.sub(r"\.\.+", " ", val))]; d = [q for q in d if q is not None]; lo, hi = (min(d), max(d)) if len(d) > 1 else (None, None)
                    if lo is None: add(f"R1 {c} axis: write the first and the last value, like 0 .. 100.")
                    elif not any(len([1 for _, q in f[side] if lo - (hi - lo) * 0.1 <= q <= hi + (hi - lo) * 0.1]) > 2 for f in F): add(f"R4 {c} axis: no values {where} between {lo:g} and {hi:g}. Three or more, or a number on every bar.")
            if words == 2: add("R4 both sides are names: nothing is measured.")
        elif kind in ("pie", "unit") and not nums: add("R4 no number on it.")
        if kind == "bars" and (r.get("y") or "").strip().lower() != "names":      # bars lying down stand on the side, this test looks along the bottom
            for f in F[len(F) // 2:]:                                # earlier they are still growing
                b = f["bars"]; wd = np.array([q[1] for q in b]) if b else np.zeros(1); md = np.median(wd); odd = [q for q in b if q[1] > md * 1.6 + 2]
                even = len(b) > 4 and np.percentile(wd, 80) <= md * 1.4 + 1 and np.percentile(wd, 20) >= md * 0.6 - 1      # else it wasn't bars that were found
                bad = []
                if even and 0 < len(odd) <= len(b) // 5: bad.append(f"R6 {len(odd)} of {len(b)} bars are wider than the rest where they meet the axis ({', '.join(str(q[1]) for q in odd[:3])} px against {md:.0f}), at {tc(f['t'])}.")
                if even and f["axes"] and (gap := min([q[0] / f["w"] for q in b if q[0] / f["w"] > f["axes"][0][0] + 0.006], default=0) - f["axes"][0][0]) > max(0.02, 1.2 * md / f["w"]): bad.append(f"R6 the first bar stands {gap * 100:.0f}% of the picture away from the axis at {tc(f['t'])}: fill the graph from the left.")
                if len(bad) > 1 or (bad and f is F[-1]): [add(x) for x in bad]; break
        q = re.findall(r'["“]([^"”]+)["”]', r.get("look") or "")
        if (r.get("look") or "").strip() and not any(on_screen(x, F[-1]["text"]) for x in q): add('R8 "look" quotes nothing that can be read on the last frame. Open the frame and write what it says.')
        for i in re.split(r"[,\s]+", (r.get("lines") or "").strip()):
            if i: shown.setdefault(i, [set(), w])[0].update(t.replace(",", "") for t in T)
    for i, (have, w) in shown.items():
        for v, loose, _ in said(script, [i]):
            n = v.replace(",", "").rstrip("%"); hit = any(re.search(r"(?<![\d.])" + re.escape(n) + r"(?![\d.]*\d)", h) for h in have | beside.get(i, set()))
            if not hit: R.append(("WARN" if loose else "FAIL", f'R5 line {i} says {v}, no graph of that line shows it (first graph: {w}).'))
    if listed: small([r for r in rows if r["_f"] and r["kind"] not in PLOT | OTHER | NEVER], out); sheets([r for r in rows if r["kind"] in PLOT | OTHER | NEVER and r["_f"]], out)
    return R


def small(rows, out):
    """every scene the list calls no graph, 20 a page: is one of them a graph after all?"""
    import cv2
    for s in range(0, len(rows), 20):
        t = []
        for r in rows[s:s + 20]:
            im = cv2.resize(cv2.imread(r["_f"][-1]["path"]), (480, 270), interpolation=cv2.INTER_AREA); cv2.rectangle(im, (0, 0), (480, 22), (0, 0, 0), -1)
            cv2.putText(im, f'{r["id"]} {tc(r["_f"][-1]["t"])} "{r["kind"]}"', (4, 16), 0, 0.5, (90, 220, 255), 1); t.append(im)
        t += [np.zeros((270, 480, 3), np.uint8)] * (-len(t) % 4)
        cv2.imwrite(os.path.join(out, f"not-graphs-{s // 20 + 1:02d}.jpg"), np.vstack([np.hstack(t[i:i + 4]) for i in range(0, len(t), 4)]), [1, 85])


def sheets(rows, out):
    import cv2
    def half(p):
        im = cv2.imread(p) if p else None; c = np.full((540, 960, 3), 40, np.uint8)
        if im is not None:
            k = min(960 / im.shape[1], 540 / im.shape[0]); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); c[:im.shape[0], :im.shape[1]] = im
        else: cv2.putText(c, "NO REFERENCE", (330, 280), 0, 1.2, (255, 255, 255), 2)
        return c
    for s in range(0, len(rows), 2):
        pg = []
        for r in rows[s:s + 2]:
            bar = np.zeros((44, 1920, 3), np.uint8); cv2.putText(bar, f'{r["id"]} {tc(r["_f"][-1]["t"])}  {(r.get("point") or "no point written")[:120]}'.encode("ascii", "ignore").decode(), (8, 30), 0, 0.8, (90, 220, 255), 2)
            pg += [bar, np.hstack([half(r["_f"][-1]["path"]), half(r.get("_ref"))])]
        cv2.imwrite(os.path.join(out, f"graphs-{s // 2 + 1:02d}.jpg"), np.vstack(pg), [1, 88])


def load(path): return [r for r in csv.DictReader(open(path, encoding="utf-8-sig")) if (r.get("id") or "").strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("render"); ap.add_argument("--graphs"); ap.add_argument("--script"); ap.add_argument("--out", default="graphs"); ap.add_argument("--every", type=float, default=2)
    a = ap.parse_args()
    if a.graphs: rows = load(a.graphs)
    else:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.render], capture_output=True, text=True).stdout)
        rows = [dict(id="frame", kind="", start=t, end=min(d, t + a.every)) for t in np.arange(0, d - 0.3, a.every)]
    R = check(a.render, rows, open(a.script, encoding="utf-8").read() if a.script else "", a.out, bool(a.graphs))
    for lv in ("FAIL", "WARN"):
        for l, s in R:
            if l == lv: print(l, s)
    n = sum(l == "FAIL" for l, _ in R); print(f"{n} FAIL, {len(R) - n} WARN, {len(rows)} " + ("scenes" if a.graphs else "frames")); print(BY_EYE if a.graphs else "No list given: write GRAPHS.csv, this only finds the worst.")
    sys.exit(1 if n else 0)


if __name__ == "__main__": main()
