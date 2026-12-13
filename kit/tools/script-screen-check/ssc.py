"""Script-vs-screen checker: does the screen show what the voice is saying, at the moment it says it?

  python ssc.py --render R.mp4 --timeline T.json --lines L.json --vo VO_DIR --out OUT [--words sphinx|elevenlabs|import:F]

Steps (each is cached in OUT, delete the file to redo it):
  1. words.json   word timings of the narration on video time (words.py; sphinx = offline forced alignment)
  2. cuts.json    every shot change (PySceneDetect adaptive) + every place the timeline switches source
  3. screen.json  OCR text and 'ink' of 2 frames a second (screen_scan.py)
  4. flags        lines up each spoken word with the shot under it and writes REPORT.md, flags.csv, sheets/*.jpg

Flag kinds (severity 1 = look first):
  CONFLICT    (1) the voice names a team/stage, the screen shows a different one and not the named one
              (says "semi", shows a trophy lift; says "Gen.G", HUD shows IG)
  NUMBER      (1) the voice says a number while a graphic shows numbers, and the graphic doesn't have it
              (2) ROUNDED: the graphic has it only after rounding ("two percent" over -1.8)
  EMPTY       (1) a graphic sits empty or half-drawn under the voice for 2.5 s or more
  UNSUPPORTED (2) footage under the voice for 2 s+, the voice names teams/players/events, nothing on screen or in the
              clip's name matches any of them
  CUE         (2) a cut brings in a shot that matches a word in the line, but the cut lands 0.7 s+ away from that word
  GRAPH_MISSING (2) the line names an event/stage (MSI, Worlds, semi) and the graph on screen never shows it
  LONG_SHOT   (3) one footage shot under the voice for 12 s+, or one graphic whose text doesn't change for 15 s+
Evidence column says where the match came from: ocr = read off the frame, file = the clip's file name (labels can lie,
RULES: check by eye), tag = the timeline's on-screen tag.
"""
import os, re, sys, json, csv, argparse, subprocess, textwrap
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
FPS = 30
SKIP = set()
# Graphics: a rendered graphic file ("graphic"), a still ("image"), or a visual the edit engine draws in Remotion
# (kit/edit-engine/src/graphics), which has no file and is read off the render. Drawn = every segment of kind
# "graphic" or "card", and any shot whose visual type is not a file type (bars, number, chapter, words, outro, or a
# type a new video adds, such as scatter).
FILE_TYPES = {"video", "image", "graphic"}
DRAWN_KINDS = {"graphic", "card"}

def is_drawn(sg):
    if not sg: return False
    t = (sg.get("visual") or {}).get("type")
    if t in FILE_TYPES: return False
    return sg.get("kind") in DRAWN_KINDS or bool(t)

def is_gfx(sg): return bool(sg) and ((sg.get("visual") or {}).get("type") in ("graphic", "image") or is_drawn(sg))

def voiced(sg):
    """a segment the voice plays over: psych timelines put graphics in "talk" segments, the edit engine has its own
    voiced "graphic" kind"""
    return bool(sg) and sg.get("kind") in ("talk", "graphic")

def gfx_key(s):
    v = s.get("visual") or {}
    return v.get("src") or ("drawn:" + str(s.get("id")).split(".")[0])

# ---------------- helpers ----------------
def norm(w):
    w = w.lower().strip()
    w = re.sub(r"[’`]", "'", w)
    w = re.sub(r"^[^\w]+|[^\w.]+$", "", w).rstrip(".")
    if w.endswith("'s"): w = w[:-2]
    return w

def file_tokens(src):
    b = os.path.splitext(os.path.basename(src or ""))[0]
    b = re.sub(r"([a-z])([A-Z])", r"\1 \2", b)
    toks = [t for t in re.split(r"[^A-Za-z0-9.]+", b.lower()) if t]
    out = set(toks)
    for t in toks:  # W26final -> w26, final
        out.update(x for x in re.findall(r"[a-z]+|\d+", t) if len(x) > 1)
        m = re.match(r"(w\d\d)", t)
        if m: out.add(m.group(1))
    return out

def ocr_has(text_up, form):
    f = form.upper()
    if len(f) <= 2:  # short tags need a word edge: "IG" must not hit "BIG"
        return re.search(r"(?<![A-Z0-9])" + re.escape(f) + r"(?![A-Z0-9])", text_up) is not None
    if len(f) == 3:  # 3-letter tags may run into the next word ("DRXITE"), or sit inside OCR that lost its spaces
        if re.search(r"(?<![A-Z0-9])" + re.escape(f), text_up): return True
        return any(len(tok) >= 12 and f in tok for tok in text_up.split())  # "EVERYLCKANDINTERNATIONAL"
    return f.replace(" ", "") in text_up.replace(" ", "")

# ---------------- numbers said ----------------
UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                     "fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
ORD_SCREEN = re.compile(r"(\d+)(?:ST|ND|RD|TH)\b")
ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10}

def spoken_numbers(words):
    """words = [{word,t0,t1}] of one line -> [(value, t0, t1, text, flags)] ; flags: pct, dec, ord"""
    out = []; i = 0; n = len(words)
    while i < n:
        w = norm(words[i]["word"]).replace(",", "")
        m = re.fullmatch(r"(\d+(?:\.\d+)?)(%?)", w)
        if m:
            v = float(m.group(1)); pct = bool(m.group(2)) or (i + 1 < n and norm(words[i + 1]["word"]) == "percent")
            if not (1990 <= v <= 2035 and "." not in m.group(1)):
                out.append((v, words[i]["t0"], words[i]["t1"], words[i]["word"], dict(pct=pct, dec="." in m.group(1), ord=False)))
            i += 1; continue
        if w in ORD and w not in ("first", "second"):
            out.append((ORD[w], words[i]["t0"], words[i]["t1"], words[i]["word"], dict(pct=False, dec=False, ord=True))); i += 1; continue
        if w in UNITS or w in TENS:
            j = i; total = 0; cur = 0; dec = None; txt = []
            while j < n:
                x = norm(words[j]["word"])
                if x in UNITS: cur += UNITS[x]
                elif x in TENS: cur += TENS[x]
                elif x == "hundred" and cur: cur *= 100
                elif x == "thousand": total += max(cur, 1) * 1000; cur = 0
                elif x == "and" and j + 1 < n and norm(words[j + 1]["word"]) in UNITS.keys() | TENS.keys() and cur >= 100: pass
                elif x == "point" and j + 1 < n and norm(words[j + 1]["word"]) in UNITS:
                    dec = ""; j += 1
                    while j < n and norm(words[j]["word"]) in UNITS:
                        dec += str(UNITS[norm(words[j]["word"])]); j += 1
                    txt.append("point"); break
                else: break
                txt.append(x); j += 1
            v = total + cur
            if dec: v = float(f"{v}.{dec}")
            pct = j < n and norm(words[j]["word"]) == "percent"
            t1 = words[max(j - 1, i)]["t1"]
            out.append((float(v), words[i]["t0"], t1, " ".join(words[k]["word"] for k in range(i, max(j, i + 1))),
                        dict(pct=pct, dec=dec is not None, ord=False)))
            i = max(j, i + 1); continue
        i += 1
    # small counts ("one game", "two of them") are everywhere and rarely drawn: keep %, decimals, ordinals and 10+
    # "A of B" / "A out of B": keep B so a shown percentage can answer it
    res = [x for x in out if x[4]["pct"] or x[4]["dec"] or x[4]["ord"] or x[0] >= 11]
    for k, x in enumerate(out):
        x[4]["of"] = None
        if k + 1 < len(out):
            gap = [norm(w["word"]) for w in words if x[2] < w["t0"] < out[k + 1][1]]
            if gap in (["of"], ["out", "of"], ["of", "their"], ["of", "his"], ["of", "the"]): x[4]["of"] = out[k + 1][0]
        if x[4]["of"] and x not in res: res.append(x)
    return sorted(res, key=lambda x: x[1])

NUM_RE = re.compile(r"(?<![A-Za-z0-9.])[-+\u2212]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?![A-Za-z0-9.])")  # whole tokens only: "2O22" is not a 2
def screen_numbers(frames):
    """numbers read off frames, minus axis tick ladders (3+ evenly spaced values in one column or row)"""
    vals = set()
    for fr in frames:
        nb = []
        for b in fr["boxes"]:
            m = re.fullmatch(r"[-+\u2212]?\d+(?:\.\d+)?%?", b[4].strip())
            if m: nb.append(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, b[4]))
        ticks = set()
        for axis in (0, 1):
            groups = defaultdict(list)
            for c in nb: groups[round(c[axis] / 12)].append(c)
            for g in groups.values():
                if len(g) >= 3:
                    v = sorted({abs(float(c[2].rstrip("%").replace("\u2212", "-"))) for c in g})  # OCR drops minus signs
                    d = {round(b - a, 3) for a, b in zip(v, v[1:])}
                    if len(v) >= 3 and len(d) <= 2:
                        ticks.update(c[2] for c in g)
                    elif len(v) >= 4:  # a ladder with one bar label mixed in: drop the values on the commonest step
                        from collections import Counter
                        st = Counter(round(b - a, 3) for a, b in zip(v, v[1:])).most_common(1)[0][0]
                        lad = [x for x in v if any(abs(abs(x - y) - st) < 1e-6 for y in v if y != x)]
                        if len(lad) >= 3: ticks.update(c[2] for c in g if abs(float(c[2].rstrip("%").replace("\u2212", "-"))) in lad)
        for t in fr["text"]:
            if t in ticks: continue
            vals.update(float(o) for o in ORD_SCREEN.findall(t.upper()))  # "8TH", "1ST"
            for m in NUM_RE.findall(t):
                try: vals.add(abs(float(m.replace(",", "").replace("−", "-"))))
                except ValueError: pass
    return vals

# ---------------- main ----------------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--render", required=True); ap.add_argument("--timeline", required=True)
    ap.add_argument("--lines", required=True); ap.add_argument("--vo", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--words", default=("elevenlabs" if os.environ.get("ELEVENLABS_API_KEY") else "sphinx"))  # ay 11 Dec: ElevenLabs by default
    ap.add_argument("--terms", default=os.path.join(HERE, "terms.json"))
    ap.add_argument("--fps", type=float, default=2.0); ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--no-sheets", action="store_true")
    ap.add_argument("--skip", default="", help="line ids that are deliberate metaphors (e.g. the chess beat): T1,T1b")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    T = json.load(open(a.timeline)); segs = T["segs"]
    global SKIP; SKIP = set(x for x in a.skip.split(",") if x)

    # 1 words
    wp = os.path.join(a.out, "words.json")
    if not os.path.exists(wp):
        import words as W
        rows = W.build(a.timeline, a.lines, a.vo, a.words, cache=os.path.join(a.out, "words.cache.json"))
        json.dump(rows, open(wp, "w"))
    words = json.load(open(wp)); print("words:", len(words))

    # 2 cuts
    cp = os.path.join(a.out, "cuts.json")
    if not os.path.exists(cp):
        csvp = os.path.join(a.out, "scenes.csv")
        subprocess.run([sys.executable, "-m", "scenedetect", "-i", os.path.abspath(a.render), "-o", os.path.abspath(a.out), "-q",
                        "detect-adaptive", "list-scenes", "-f", "scenes.csv", "-q"], check=True)
        lines_ = open(csvp).read().splitlines()
        det = [float(x.split(",")[3]) for x in lines_[2:] if x.split(",")[0].isdigit()][1:]
        json.dump(dict(detected=det), open(cp, "w"))
    det = json.load(open(cp))["detected"]
    tl_cuts = []
    for k in range(1, len(segs)):
        p, s = segs[k - 1], segs[k]
        if (p["visual"].get("src"), p["visual"].get("type"), p["visual"].get("src") or p["id"]) != (s["visual"].get("src"), s["visual"].get("type"), s["visual"].get("src") or s["id"]):
            tl_cuts.append(s["from"] / FPS)
    bounds = sorted(set([0.0] + [round(x, 3) for x in det] + [round(x, 3) for x in tl_cuts] + [T["total"] / FPS]))
    merged = [bounds[0]]
    for b in bounds[1:]:
        if b - merged[-1] >= 0.4: merged.append(b)
    shots = list(zip(merged[:-1], merged[1:]))
    print("shots:", len(shots), f"(detected cuts {len(det)}, timeline source changes {len(tl_cuts)})")

    # 3 screen
    sp = os.path.join(a.out, "screen.json")
    if not os.path.exists(sp):
        subprocess.run([sys.executable, os.path.join(HERE, "screen_scan.py"), a.render, a.out, "--fps", str(a.fps),
                        "--workers", str(a.workers)], check=True)
    S = json.load(open(sp)); frames = S["frames"]; sfps = S["fps"]
    print("frames read:", len(frames))

    def seg_at(t):
        f = t * FPS
        for s in segs:
            if s["from"] <= f < s["from"] + s["dur"]: return s
        return None
    def frames_in(a0, a1):
        return [fr for fr in frames if a0 <= fr["t"] < a1]

    TM = json.load(open(a.terms)); TERMS = TM["terms"]
    CONF = defaultdict(set)
    for x, y in TM["conflicts"]: CONF[x].add(y); CONF[y].add(x)
    say1 = {}; say2 = {}
    for k, v in TERMS.items():
        for f in v["say"]:
            (say2 if " " in f else say1)[f] = k

    # spoken terms per word
    by_line = defaultdict(list)
    for w in words: by_line[w["id"]].append(w)
    said = []  # (term, t0, t1, word)
    for lid, ws in by_line.items():
        i = 0
        while i < len(ws):
            w = norm(ws[i]["word"]); nxt = norm(ws[i + 1]["word"]) if i + 1 < len(ws) else ""
            if f"{w} {nxt}" in say2:
                said.append((say2[f"{w} {nxt}"], ws[i]["t0"], ws[i + 1]["t1"], ws[i]["word"] + " " + ws[i + 1]["word"], lid)); i += 2; continue
            if w in say1: said.append((say1[w], ws[i]["t0"], ws[i]["t1"], ws[i]["word"], lid))
            i += 1

    def evidence(a0, a1):
        """terms visible in [a0,a1): {term: set(sources)}, plus all OCR text and file names"""
        ev = defaultdict(set); texts = []; files = set()
        for fr in frames_in(a0, a1): texts += fr["text"]
        up = " ".join(texts).upper()
        ftoks = set(); tags = ""
        for s in segs:
            if s["from"] / FPS < a1 and (s["from"] + s["dur"]) / FPS > a0:
                ftoks |= file_tokens(s["visual"].get("src")); files.add(os.path.basename(s["visual"].get("src", "") or ""))
                tg = s.get("tag") or {}
                tags += " " + (tg.get("name", "") + " " + tg.get("detail", "")).upper()
        for k, v in TERMS.items():
            for f in v["see"]:
                if ocr_has(up, f): ev[k].add("ocr")
                if f.replace(" ", "") in ftoks or f in ftoks: ev[k].add("file")
                if tags.strip() and ocr_has(tags, f): ev[k].add("tag")
        return ev, texts, files

    def talking(t):
        return any(w["t0"] - 0.05 <= t <= w["t1"] + 0.05 for w in words)

    gsegs = [s for s in segs if is_gfx(s)]
    gstat = defaultdict(int)
    print(f"graphics in the timeline: {len(gsegs)} ({sum(is_drawn(s) for s in gsegs)} drawn in Remotion: "
          f"{', '.join(str(s['id']) + ' ' + str(s['visual'].get('type') or s.get('kind')) for s in gsegs if is_drawn(s))[:200]})")
    flags = []
    def flag(kind, sev, t0, t1, lid, said_txt, screen_txt, ev="", note=""):
        flags.append(dict(kind=kind, sev=sev, t0=round(t0, 2), t1=round(t1, 2), id=lid, said=said_txt, screen=screen_txt, evidence=ev, note=note))

    def line_text(lid, t0=None, t1=None, pad=0.0):
        ws = by_line.get(lid, [])
        if t0 is not None: ws = [w for w in ws if w["t1"] >= t0 - pad and w["t0"] <= t1 + pad]
        return " ".join(w["word"] for w in ws)

    # ---- per shot: CONFLICT / UNSUPPORTED ----
    for (s0, s1) in shots:
        sg = seg_at((s0 + s1) / 2)
        if not voiced(sg) or sg["id"] in SKIP: continue
        st = [x for x in said if s0 - 0.2 <= (x[1] + x[2]) / 2 < s1]
        if not st: continue
        ev, texts, files = evidence(s0, s1)
        vis_type = sg["visual"].get("type")
        lid = st[0][4]
        for kind in ("team", "stage"):
            sk = {x[0] for x in st if TERMS[x[0]]["kind"] == kind}
            vk = {k for k in ev if TERMS[k]["kind"] == kind}
            if not sk or not vk or sk & vk: continue
            if kind == "stage":
                bad = {v for v in vk if any(v in CONF[s] for s in sk)}
                if not bad: continue
                vk = bad
            if kind == "team" and (vis_type == "graphic" or is_drawn(sg)): continue  # graphs show many teams on purpose
            flag("CONFLICT", 1, s0, s1, lid, f"says {', '.join(sorted(sk))}: \"{line_text(lid, s0, s1)}\"",
                 f"shows {', '.join(sorted(vk))}", "; ".join(f"{k}:{'/'.join(sorted(ev[k]))}" for k in sorted(vk)), ", ".join(sorted(files)))
        if vis_type == "video" and s1 - s0 >= 2.0:
            named = {x[0] for x in st if TERMS[x[0]]["kind"] in ("team", "player", "event", "stage")}
            if named and not (named & set(ev)):
                flag("UNSUPPORTED", 2, s0, s1, lid, f"names {', '.join(sorted(named))}: \"{line_text(lid, s0, s1)}\"",
                     "nothing on screen or in the clip name matches; OCR: " + (" | ".join(dict.fromkeys(texts))[:120] or "(no text)"),
                     "", ", ".join(sorted(files)))

    # ---- NUMBER ----
    def shot_of(t):
        return next(((s0, s1) for s0, s1 in shots if s0 <= t < s1), (t - 1, t + 1))
    for lid, ws in by_line.items():
        if lid in SKIP: continue
        for v, t0, t1, txt, fl in spoken_numbers(ws):
            sg = seg_at((t0 + t1) / 2)
            if not is_gfx(sg): continue
            gstat["number_said"] += 1
            s0, s1 = shot_of((t0 + t1) / 2)
            frs = frames_in(max(s0, t0 - 1.0), min(s1, t1 + 2.5))
            vals = screen_numbers(frs)
            if len(vals) < 2: continue
            if any(abs(v - s) <= max(0.15, 0.002 * v) for s in vals): continue
            after = [norm(w["word"]) for w in ws if w["t0"] > t1][:1]
            if after and after[0] in ("minute", "minutes", "seconds", "second", "years", "year", "days", "weeks", "hours", "games", "series") and not fl["pct"]:
                # "fifteen minutes", "twenty games": a unit or a threshold; only flag if no text on screen holds it
                pass
            dig = (f"{v:g}" if fl["dec"] else str(int(v)))
            if len(dig.replace(".", "")) >= 2 and any(re.search(r"(?<![\d.])" + re.escape(dig) + r"(?![\d.])", t) for fr in frs for t in fr["text"]): continue  # inside merged OCR ("AT15MINUTES")
            if fl["pct"] and any(abs(v - s * 100) <= 0.5 for s in vals if s <= 1): continue
            if fl.get("of") and any(abs(100 * v / fl["of"] - s) <= 1.0 for s in vals): continue  # "ten of thirty one" over 32%
            prev = [x for x in spoken_numbers(ws) if x[4].get("of") == v and x[2] <= t0]
            if prev and any(abs(100 * prev[-1][0] / v - s) <= 1.0 for s in vals): continue  # the B of "A of B"
            near = [s for s in vals if abs(v - s) <= 0.5 + 0.01 * v]
            ctx = line_text(lid, t0, t1, pad=1.5)
            if near:
                flag("NUMBER", 2, t0, t1, lid, f"says \"{txt}\" ({v:g}): \"{ctx}\"", f"graphic shows {', '.join(f'{x:g}' for x in sorted(near))}",
                     "ocr", "ROUNDED: say the exact number, or round it on the graphic")
            else:
                shown = ", ".join(f"{x:g}" for x in sorted(vals)[:12])
                flag("NUMBER", 1, t0, t1, lid, f"says \"{txt}\" ({v:g}): \"{ctx}\"", f"graphic never shows it (reads {shown})", "ocr", "")

    # ---- GRAPH_MISSING: the line names a team / event / stage, the graph on screen never shows it ----
    for (s0, s1) in shots:
        sg = seg_at((s0 + s1) / 2)
        if not voiced(sg) or not is_gfx(sg) or sg["id"] in SKIP: continue
        st = [x for x in said if s0 - 0.2 <= (x[1] + x[2]) / 2 < s1 and TERMS[x[0]]["kind"] in ("event", "stage")]
        if not st: continue
        ev, texts, files = evidence(s0, s1)
        if len(" ".join(texts)) < 20: continue  # a graph with hardly any text: EMPTY handles it
        miss = sorted({x[0] for x in st} - set(ev))
        if miss and len(miss) == len({x[0] for x in st}):
            flag("GRAPH_MISSING", 2, s0, s1, st[0][4], f"names {', '.join(miss)}: \"{line_text(st[0][4], s0, s1)[:200]}\"",
                 "the graph never shows " + ", ".join(miss) + "; it reads: " + " | ".join(dict.fromkeys(texts))[:120], "ocr", ", ".join(sorted(files)))

    # ---- EMPTY (graphics) ----
    runs = []  # contiguous graphic runs with the same source
    for s in segs:
        if (s["visual"].get("type") != "graphic" and not is_drawn(s)) or not voiced(s): continue
        a0, a1 = s["from"] / FPS, (s["from"] + s["dur"]) / FPS
        if runs and runs[-1][2] == gfx_key(s) and abs(runs[-1][1] - a0) < 0.05: runs[-1][1] = a1; runs[-1][3].append(s["id"])
        else: runs.append([a0, a1, gfx_key(s), [s["id"]]])
    gstat["empty_runs"] = len(runs)
    import numpy as np, cv2
    fdir = os.path.join(a.out, "frames")
    def mask(t):
        p = os.path.join(fdir, f"f_{int(round(t * sfps)) + 1:05d}.jpg")
        g = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        if g is None: return None
        g = cv2.resize(g, (240, 135), interpolation=cv2.INTER_AREA)[int(135 * 0.2):]  # skip the title band
        bg = int(np.bincount((g // 8).ravel(), minlength=32).argmax()) * 8 + 4
        return np.abs(g.astype(int) - bg) > 24
    for a0, a1, src, ids in runs:
        if all(i in SKIP for i in ids): continue
        frs = frames_in(a0, a1)
        if len(frs) < 4: gstat["empty_short"] += 1; continue
        gstat["empty_checked"] += 1
        ms = [(fr, mask(fr["t"])) for fr in frs]
        ms = [(fr, m) for fr, m in ms if m is not None]
        if not ms: continue
        cnt = sorted(m.sum() for _, m in ms); full_n = cnt[int(0.9 * (len(cnt) - 1))]
        if full_n < 60: continue
        full = next(m for _, m in ms if m.sum() >= full_n)
        def comp(m): return float((m & full).sum()) / max(1, full.sum())
        run_s = None; low = 1.0
        for fr, m in ms + [(None, None)]:
            c = comp(m) if m is not None else 1.0
            empty = fr is not None and c < 0.25 and talking(fr["t"])
            if empty:
                if run_s is None: run_s, low = fr["t"], c
                low = min(low, c)
            if not empty and run_s is not None:
                end = fr["t"] if fr else a1
                if (end - run_s >= 3.0 and run_s - a0 <= 1.5) or end - run_s >= 5.0:  # opens empty, or sits empty a long time
                    lid = (seg_at(run_s + 0.01) or {}).get("id", ids[0])
                    flag("EMPTY", 1, run_s, end, lid, f"\"{' '.join(w['word'] for w in words if run_s <= w['t0'] < end)[:200]}\"",
                         f"graph drawn to {low:.0%} of its full state for {end - run_s:.1f} s while the voice talks",
                         "pixels", src if str(src).startswith("drawn:") else os.path.basename(src))
                run_s = None

    # ---- CUE: a cut inside a line brings in a shot that names something the line says, but not on that word ----
    line_start = {lid: min(w["t0"] for w in ws) for lid, ws in by_line.items()}
    for c in merged[1:-1]:
        nxt = next(((s0, s1) for s0, s1 in shots if abs(s0 - c) < 0.01), None)
        prv = next(((s0, s1) for s0, s1 in shots if abs(s1 - c) < 0.01), None)
        if not nxt or not prv: continue
        sg = seg_at(c + 0.05)
        if not voiced(sg) or sg["id"] in SKIP: continue
        inside = [w for w in words if w["t0"] - 0.6 <= c <= w["t1"] + 0.6]
        if not inside or c - line_start.get(inside[0]["id"], c) < 0.5: continue  # cuts on a line's first word are planned per line
        ev_in, _, f_in = evidence(nxt[0], min(nxt[1], nxt[0] + 3))
        ev_out, _, _ = evidence(max(prv[0], prv[1] - 3), prv[1])
        new = {k for k in ev_in if k not in ev_out and TERMS[k]["kind"] in ("team", "player", "stage", "thing", "event")
               and ev_in[k] - {"tag"}}
        if not new: continue
        if any(x[0] in ev_in and abs(x[1] - c) < 0.7 for x in said): continue  # some word the new shot shows lands on the cut
        k0 = next((k for k, w in enumerate(words) if w["t0"] >= c - 0.4), None)
        if k0 and words[k0]["t0"] <= c + 0.4 and re.search(r"[.?!]$", words[k0 - 1]["word"]): continue  # cut on a new sentence
        lid = inside[0]["id"]
        cand = [x for x in said if x[0] in new and x[4] == lid and c - 4 <= x[1] <= c + 4]
        if not cand: continue
        best = min(cand, key=lambda x: abs(x[1] - c))
        d = best[1] - c
        if abs(d) >= 1.0:
            when = "before" if d > 0 else "after"
            flag("CUE", 2, c, c, lid, f"\"{best[3]}\" at {fmt(best[1])}: \"{line_text(lid, best[1], best[2], pad=2)}\"",
                 f"the shot showing {best[0]} comes in {abs(d):.1f} s {when} the word", "/".join(sorted(ev_in[best[0]])), ", ".join(sorted(f_in)))

    # ---- LONG_SHOT: one footage shot under the voice for 12 s+, or one graphic whose text stays the same for 15 s+ ----
    for (s0, s1) in shots:
        sg = seg_at((s0 + s1) / 2)
        if not voiced(sg) or sg["id"] in SKIP or s1 - s0 < 12: continue
        if not any(s0 <= w["t0"] < s1 for w in words): continue
        typ = sg["visual"].get("type")
        frs = frames_in(s0, s1); n = max(1, len(frs) // 3)
        a_ = set(x for f in frs[:n] for x in f["text"]); b_ = set(x for f in frs[-n:] for x in f["text"])
        jac = len(a_ & b_) / max(1, len(a_ | b_))
        if typ == "video" or (is_gfx(sg) and s1 - s0 >= 15 and jac >= 0.6):
            what = "one footage shot" if typ == "video" else "one graphic with the same text on screen"
            flag("LONG_SHOT", 3, s0, s1, sg["id"], f"\"{line_text(sg['id'], s0, s1)[:200]}\"", f"{what} for {s1 - s0:.0f} s under the voice",
                 "cuts" if typ == "video" else "ocr", os.path.basename(sg["visual"].get("src", "")))

    flags.sort(key=lambda f: (f["t0"], f["sev"]))
    ded = []
    for f in flags:  # one flag per problem: same kind, same line, within 4 s -> merge
        p = next((g for g in reversed(ded[-6:]) if g["kind"] == f["kind"] and g["id"] == f["id"] and f["t0"] - g["t1"] < 4), None)
        if p and f["kind"] in ("EMPTY", "UNSUPPORTED", "GRAPH_MISSING", "LONG_SHOT"):
            p["t1"] = max(p["t1"], f["t1"]); p["note"] = (p["note"] + " (+ the next shot)").strip()
        else: ded.append(f)
    flags = ded
    with open(os.path.join(a.out, "flags.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["n", "time", "kind", "sev", "id", "said", "screen", "evidence", "note", "t0", "t1"])
        w.writeheader()
        for n, f in enumerate(flags, 1): w.writerow(dict(f, n=n, time=fmt(f["t0"])))
    json.dump(flags, open(os.path.join(a.out, "flags.json"), "w"), indent=1)
    if not a.no_sheets: sheets(a.render, flags, os.path.join(a.out, "sheets"), words)
    gline = (f"Graphics checked: {len(gsegs)} in the timeline ({sum(is_drawn(s) for s in gsegs)} drawn in Remotion); "
             f"numbers said over a graphic: {gstat['number_said']}; EMPTY runs: {gstat['empty_runs']} "
             f"({gstat['empty_checked']} measured, {gstat['empty_short']} under 2 s so not measured).")
    print(gline)
    write_report(a, flags, len(words), len(shots), len(frames), words, gline)
    print(len(flags), "flags ->", os.path.join(a.out, "REPORT.md"))

def fmt(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"

def sheets(render, flags, out, words):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(out, exist_ok=True)
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    FB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    W, H = 384, 216
    for n, f in enumerate(flags, 1):
        t0, t1 = f["t0"], f["t1"]
        pts = [t0 - 0.5, (t0 + t1) / 2, t1 + 0.5] if t1 - t0 > 0.3 else [t0 - 0.6, t0 + 0.1, t0 + 0.8]
        ims = []
        for k, t in enumerate(pts):
            p = os.path.join(out, f"_t{k}.jpg")
            subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-ss", f"{max(t, 0):.3f}", "-i", render, "-frames:v", "1",
                            "-vf", f"scale={W}:{H}", p], check=True)
            ims.append((Image.open(p).copy(), t))
        sh = Image.new("RGB", (W * 3 + 6, H + 130), (18, 18, 18)); dr = ImageDraw.Draw(sh)
        for k, (im, t) in enumerate(ims):
            sh.paste(im, (k * (W + 3), 0))
            near = [w["word"] for w in words if t - 0.6 <= (w["t0"] + w["t1"]) / 2 <= t + 0.6]
            dr.text((k * (W + 3) + 4, 2), fmt(t) + "  " + " ".join(near)[:40], font=F, fill=(255, 255, 0))
        dr.text((4, H + 4), f"#{n} {f['kind']} (sev {f['sev']}) {fmt(t0)} line {f['id']}", font=FB, fill=(120, 220, 255))
        y = H + 28
        for ln in (textwrap.wrap("SAID: " + f["said"], 130)[:2] + textwrap.wrap("SCREEN: " + f["screen"], 130)[:2]):
            dr.text((4, y), ln, font=F, fill=(235, 235, 235)); y += 20
        sh.save(os.path.join(out, f"flag_{n:03d}.jpg"), quality=85)
    for x in os.listdir(out):
        if x.startswith("_t"): os.remove(os.path.join(out, x))

def write_report(a, flags, nw, ns, nf, words, gline=""):
    from collections import Counter
    src = Counter(w["src"] for w in words)
    L = [f"# Script vs screen: {os.path.basename(a.render)}", "",
         f"Words timed: {nw} ({', '.join(f'{k} {v}' for k, v in src.items())}). Shots: {ns}. Frames read: {nf}.",
         gline,
         f"Flags: {len(flags)} ({', '.join(f'{k} {v}' for k, v in Counter(f['kind'] for f in flags).most_common())}).",
         "Sheets: sheets/flag_NNN.jpg (3 frames with the words said at each). Severity 1 = look first.", "",
         "| # | Time | Kind | Sev | Line | Said | Screen | Evidence |", "|---|---|---|---|---|---|---|---|"]
    for n, f in enumerate(flags, 1):
        cell = lambda s: str(s).replace("|", "/").replace("\n", " ")[:220]
        L.append(f"| {n} | {fmt(f['t0'])} | {f['kind']} | {f['sev']} | {f['id']} | {cell(f['said'])} | {cell(f['screen'])} | {cell(f['evidence'] + ' ' + f['note'])} |")
    open(os.path.join(a.out, "REPORT.md"), "w").write("\n".join(L) + "\n")

if __name__ == "__main__":
    main()
