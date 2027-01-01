"""Pre-draft QA gate (quality-bar/QA-GATE.md). Every draft runs this before ay sees it; any FAIL blocks the draft.

What it checks automatically (each check names the ay rule it comes from):
  T1 footage shown twice (same source file, overlapping source time, different lines)      LOCKED 19-20 Nov, RULES "never reuse"
  T2 one source file used 3+ times across different lines (likely screen != speech)        RULES 2 Dec "screen matches speech"
  T3 a graphic replayed from its start for a different line                                RULES "never reuse a graphic"
  C1 a clip that runs into the source's next shot (shot change in its last 1.2 s)                ay 5 Dec 08:12
  G1 a new/changed graphic with no reference side-by-side in quality-bar/REF-REGISTRY.csv        ay 5 Dec 04:36
  G2 a one-frame glitch in a new/changed animated graphic (frame-by-frame scan)                  ay 5 Dec 08:12
  G4 a graph nobody can read: axes without names or values, the line's numbers missing, uneven
     bars, a dial, no reference picture (graph_check.py with the video's GRAPHS.csv)              ay 1 Jan 2027
  T4 a graph that opens as a title over empty axes for more than 3 s                       LOCKED 24 Nov "no empty screens"
  T5 visuals changed since the last draft ay watched, on lines ay did not name             RULES 2 Dec 08:05 R1/R2
  T6 lines in the last draft that are gone now (only ay cuts)                              RULES 3 Dec 05:25, memory 3 Dec 08:21
  S1 screen text: cut off at the frame edge, colliding text, a line through a label,
     words too small for a phone, banned words (source/method footers, internal codes, AI) ay 1 Dec 21:37, 27 Nov 01:29, toolkit qc
  S2 clutter: more text blocks on one graph than the League final's busiest 10%            ay 2 Dec "no clutter"
  W1 script: chapter headings kept, banned phrases, lines reused from the League video,
     sentences over 45 words, 4+ numbers in one sentence, "choke" count, voice numbers     RULES 3 Dec 00:13, VOICE-GUIDE
  V1 script: facts have a source, ay's lines are ay's, no fillers, every part says why
     (goat-script voice_check.py); a timeline with no --script FAILs too                  ay 30 Dec 14:35
  W2 ay's ideas: every IN item in AY-IDEAS-AUDIT.md is present; every open item listed     RULES 3 Dec 06:41
  R1 render (if given): black gaps, long silences, loudness                                CLAUDE.md QC
It also writes SHOT-CHECK sheets: one frame per line with the line's words under it, for the by-eye screen = speech pass.

Usage (from anywhere; paths are examples):
  python3 qa_gate.py --timeline psych-video/draft-v9/render/timeline-9.json \
      --prev-timeline psych-video/draft-v8/timeline-8-2.json --allowed 2,3n,R4 \
      --script psych-video/draft-v9/SCRIPT-DRAFT9.md --ideas psych-video/draft-v9/AY-IDEAS-AUDIT.md \
      --media-root psych-video --out quality-bar/runs/draft-9  [--render path/to/draft.mp4]
  Edit-engine video (drawn in Remotion: every segment of kind graphic or card, and any shot whose visual type is not
  video, image or a rendered graphic file, so a type a new video adds, such as scatter, is checked too):
  python3 qa_gate.py --timeline <work copy>/src/timeline.json --media-root <work copy>/public \
      --render <work copy>/out/draft.mp4 --script <video>/SCRIPT.md --out <video>/qa/draft-1
Drawn graphics have no file, so every graphic check (S1/S2 OCR, T4 empty open, G1 reference row, G2 glitches) reads
them from --render; without --render the gate FAILs (G0) instead of skipping them. G1 keys a drawn graphic on its
segment id (the "graphic" column of quality-bar/REF-REGISTRY.csv, e.g. L1 or L2.2; the line id L2 also matches).
Media root: without --media-root the gate tries the timeline's sibling public/ (src/timeline.json -> public/), then
edit-engine/public, then psych-video, and prints the one it used. A clip or graphic file that is not found is a FAIL.
GRAPHS.csv: one row for each graphic, written before the code (columns: graph_check.py). Read from --graphs, else from beside the script.
--short (automatic when the timeline is under 90 s): one ## chapter heading is enough for W1.
--no-voice "why" turns V1 into a WARN that has to be told to ay with the draft (demo footage, a cut with no script).
Needs: ffmpeg, numpy, pip install rapidocr-onnxruntime opencv-python-headless (for S1/S2)."""
import argparse, json, os, re, subprocess, sys, statistics as st, collections, tempfile
import numpy as np

PF = os.environ.get("PROJECT_FILES", "/mnt/project-files")  # --root overrides
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
FILE_TYPES = {"video", "image", "graphic"}  # visuals backed by a file; "graphic" = a graphic rendered elsewhere into a file
DRAWN_KINDS = {"graphic", "card"}            # edit-engine kinds whose picture is drawn in Remotion (src/graphics)


def _seg(x):
    """accept a segment or a bare visual"""
    return x if isinstance(x, dict) and "visual" in x else {"visual": x or {}}


def is_drawn(x):
    """drawn in Remotion, no file: every segment of kind graphic or card, and any shot whose visual type is not a file
    type (bars, number, chapter, words, outro, or a type a new video adds, such as scatter)"""
    s = _seg(x); t = (s.get("visual") or {}).get("type")
    if t in FILE_TYPES: return False
    return s.get("kind") in DRAWN_KINDS or bool(t)


def is_graphic(x):
    s = _seg(x); t = (s.get("visual") or {}).get("type")
    return t == "graphic" or is_drawn(s) or (s.get("kind") in DRAWN_KINDS and t == "image")


def gkey(s):
    """a graphic's name: its file for a rendered graphic, its segment id for a drawn one"""
    v = s.get("visual") or {}
    return os.path.basename(v.get("src", "") or "") if v.get("type") == "graphic" else str(s.get("id"))


def base_id(i): return str(i).split(".")[0]
LEAGUE_CLUTTER_P90 = 40  # text blocks on one frame, League final, 90th percentile (quality-bar/LEAGUE-CALIBRATION.md)

BANNED_PHRASES = {
    r"\bhonestly\b": "ay 3 Dec 00:13: no 'honestly' filler",
    r"some of it surprised me": "ay 3 Dec 00:13",
    r"everyone'?s got an opinion|i wanted an answer": "ay 3 Dec 00:13: League line reused",
    r"\bA\.?I\.?\b": "ay 23 Nov: never 'AI' in the voice, say 'model'",
    r"negligible|basically nothing|no difference": "ay 2 Dec: never call a real effect nothing",
    r"here'?s the thing|which raises|now the surprise|that'?s the trap": "VOICE-GUIDE AI tells",
    r"performance rating from chess": "ay draft 7 n22",
    r"24,000|twenty[- ]four thousand": "ay draft 5 n5: don't say 24,000 games",
    r"silver scrapes": "ay draft 5 n22",
    r"\btoolkit\b": "ay 1 Dec 20:09: no viewer toolkit advice",
    r"\[DATA|source needed|\bTBD\b|\bXX\b": "placeholder left in: name it to ay before the draft",
}
NUMWORD = r"\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|half|percent|\d[\d,.]*%?)\b"


class Report:
    def __init__(self): self.rows = []
    def add(self, level, code, msg): self.rows.append((level, code, msg))
    def count(self, lvl): return sum(r[0] == lvl for r in self.rows)


def ts(frames): s = frames / FPS; return f"{int(s // 60)}:{s % 60:04.1f}"


def index_media(roots):
    idx = {}
    for r in roots:
        for d, _, fs in os.walk(r):
            for f in fs:
                if f.lower().endswith((".mp4", ".png", ".jpg", ".mov", ".webm")):
                    idx.setdefault(f, os.path.join(d, f))
    return idx


def load_tl(p):
    d = json.load(open(p)); return d["segs"], d.get("total")


def script_lines(p):
    t = open(p, encoding="utf-8").read()
    rows = []
    for m in re.finditer(r"^\*\*\[?([A-Za-z0-9][\w.-]*?)\]?\.?\*\*\s*(?:\*\([^)]*\)\*\s*)?(?:[^·\n]{0,40}·\s*)?(.+)$", t, re.M):
        rows.append((m.group(1).rstrip("."), re.sub(r"\[(changed|new|moved)[^\]]*\]", "", m.group(2), flags=re.I).strip()))
    heads = re.findall(r"^##\s+(.+)$", t, re.M)
    return rows, heads, t


def sentences(text): return [s for s in re.split(r"(?<=[.!?])\s+", text) if s.split()]


# ---------------- timeline checks ----------------
def check_timeline(segs, rep, lines_by_id):
    vids = collections.defaultdict(list)
    graphics = collections.defaultdict(list)
    for s in segs:
        v = s.get("visual") or {}
        if is_drawn(s):
            graphics["drawn:" + json.dumps(v, sort_keys=True)].append((0.0, base_id(s.get("id")), s["from"]))
            continue
        src = os.path.basename(v.get("src", "") or "")
        if not src: continue
        start = float(v.get("start") or 0); rate = float(v.get("rate") or 1); dur = s["dur"] / FPS * rate
        if v.get("type") == "video": vids[src].append((start, start + dur, s.get("id"), s["from"], s["from"] + s["dur"]))
        if v.get("type") == "graphic": graphics[src].append((start, s.get("id"), s["from"]))
    for src, uses in vids.items():
        ids = {u[2] for u in uses}
        for i in range(len(uses)):
            for j in range(i + 1, len(uses)):
                a, b = uses[i], uses[j]
                contiguous = abs(a[4] - b[3]) <= 2 or abs(b[4] - a[3]) <= 2  # one shot running on into the next line
                if a[2] != b[2] and not contiguous and min(a[1], b[1]) - max(a[0], b[0]) > 0.5:
                    rep.add("FAIL", "T1", f"Same shot twice: {src} {a[0]:.0f}-{a[1]:.0f}s under line {a[2]} ({ts(a[3])}) and {b[0]:.0f}-{b[1]:.0f}s under line {b[2]} ({ts(b[3])}).")
        if len(ids) >= 3:
            what = "; ".join(f"{u[2]} @{ts(u[3])}: \"{(lines_by_id.get(u[2], '') or '')[:60]}\"" for u in uses)
            rep.add("WARN", "T2", f"{src} is used under {len(ids)} different lines. Check each line is about what this clip shows: {what}")
    for src, uses in graphics.items():
        uses.sort(key=lambda u: u[2])
        name = "a drawn " + json.loads(src[6:]).get("type", "graphic") + " graphic with the same data" if src.startswith("drawn:") else src
        for k in range(1, len(uses)):
            prev, cur = uses[k - 1], uses[k]
            if cur[1] != prev[1] and cur[0] <= prev[0] + 0.5:
                rep.add("FAIL", "T3", f"Graphic replayed: {name} starts again at {cur[0]:.1f}s for line {cur[1]} ({ts(cur[2])}); it already played for line {prev[1]} ({ts(prev[2])}).")


def first_content(path, start, maxdur):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.2f}", "-t", f"{maxdur:.2f}", "-i", path, "-vf", "fps=4,scale=160:90,format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    if not raw: return None
    a = np.frombuffer(raw, np.uint8)[: (len(raw) // 14400) * 14400].reshape(-1, 90, 160).astype(float)
    base = a[0, 20:, :]
    for i, x in enumerate(a):
        if np.mean(np.abs(x[20:, :] - base) > 25) > 0.006: return i / 4
    return len(a) / 4


def check_empty_open(segs, media, rep, render=None):
    n = 0
    for s in segs:
        v = s.get("visual") or {}
        if not is_graphic(s): continue
        if is_drawn(s):
            if not render: continue  # G0 reports it
            p, st0 = render, s["from"] / FPS
        else:
            p = media.get(os.path.basename(v.get("src", "")))
            if not p: rep.add("FAIL", "T4", f"Line {s.get('id')} ({ts(s['from'])}): graphic file not found under the media root, empty-open not checked ({v.get('src')}). Give --media-root."); continue
            st0 = float(v.get("start") or 0)
            if st0 > 0.5: continue  # continuing an already-built graph
        fc = first_content(p, st0, s["dur"] / FPS); n += 1
        if fc is not None and fc > 3:
            rep.add("FAIL", "T4", f"Line {s.get('id')} ({ts(s['from'])}): {gkey(s)} shows a title over an empty graph for {fc:.1f} s while ay talks (limit 3 s).")
    return n


def check_diff(segs, prev, allowed, rep, prev_lines=None):
    def vis(ss):
        m = collections.defaultdict(list)
        for s in ss:
            v = s.get("visual") or {}
            m[s.get("id")].append(os.path.basename(v.get("src", "") or v.get("type", "")))
        return m
    a, b = vis(prev), vis(segs)
    if "*" in allowed:
        rep.add("INFO", "T5", "Diff vs the last draft skipped: ay approved a restructure for this draft (--allowed '*').")
        return
    for lid, old in a.items():
        if lid not in b:
            rep.add("WARN", "T6", f"Line {lid} was in the last draft and is gone. A line never goes silently: put it back, or keep the version that has it and name the cut in the delivery.")
        elif set(old) != set(b[lid]) and lid not in allowed:
            rep.add("WARN", "T5", f"Line {lid}: visuals changed ({', '.join(old)} -> {', '.join(b[lid])}) and ay didn't name this line. Restore unless ay asked (R1/R2).")


# ---------------- screen text ----------------
def check_screen_text(segs, media, rep, outdir, render=None):
    try:
        sys.path.insert(0, HERE); import screen_text as stx; eng = stx.ocr_engine()
    except Exception as e:
        n = sum(is_graphic(s) or (s.get("visual") or {}).get("type") == "image" for s in segs)
        rep.add("FAIL" if n else "WARN", "S1", f"Screen-text checks could not run on {n} graphics and images (OCR not installed: {e}). Install it in this container: pip install rapidocr-onnxruntime opencv-python-headless (or pass --no-ocr and say in the delivery that screen text was not checked)."); return
    td = tempfile.mkdtemp(); checked = [0]
    for s in segs:
        v = s.get("visual") or {}
        if not (is_graphic(s) or v.get("type") == "image"): continue
        dur = s["dur"] / FPS
        for frac, tag in ((0.5, "mid"), (1.0, "end")):
            if render:
                src, t = render, s["from"] / FPS + max(0, dur * frac - 0.4)
            else:
                src = media.get(os.path.basename(v.get("src", "")))
                if not src or is_drawn(s): continue
                t = float(v.get("start") or 0) + max(0, dur * frac - 0.4)
            if src.lower().endswith((".png", ".jpg")):
                p = src
            else:
                p = os.path.join(td, f"{s['from']}_{tag}.png")
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", p])
                if not os.path.exists(p): continue
            f = stx.analyse(p, eng); checked[0] += 1
            where = f"line {s.get('id')} ({ts(s['from'])}, {tag})"
            if f["banned"]: rep.add("FAIL", "S1", f"{where}: banned words on screen {f['banned']} (no source/method lines, internal codes or 'AI' on screen, ay 1 Dec 21:37).")
            if f["overlap"]: rep.add("FAIL", "S1", f"{where}: text collides: {f['overlap'][:3]}")
            if f["crossed"]: rep.add("WARN", "S1", f"{where}: a line runs through text (label over a bar or box edge?): {f['crossed'][:4]}")
            if f["edge"] and tag == "end": rep.add("FAIL", "S1", f"{where}: text cut off at the frame edge on the held frame: {f['edge'][:4]}")
            if len(f["small"]) >= 4: rep.add("WARN", "S1", f"{where}: {len(f['small'])} text blocks under 28 px at 1080p (too small on a phone): {f['small'][:5]}")
            if f["boxes"] > LEAGUE_CLUTTER_P90: rep.add("WARN", "S2", f"{where}: {f['boxes']} text blocks on screen, busier than the League final's busiest 10% ({LEAGUE_CLUTTER_P90}).")
    rep.add("INFO", "S1", f"Screen text read on {checked[0]} frames of graphics and images.")


def shot_sheets(segs, media, lines_by_id, outdir, render=None):
    os.makedirs(outdir, exist_ok=True); td = tempfile.mkdtemp(); tiles = []
    for s in segs:
        v = s.get("visual") or {}; dur = s["dur"] / FPS
        if render: src, t = render, s["from"] / FPS + dur / 2
        else:
            src = media.get(os.path.basename(v.get("src", "") or ""))
            if not src: continue
            t = float(v.get("start") or 0) + dur / 2 * float(v.get("rate") or 1)
        p = os.path.join(td, f"{len(tiles):03d}.png")
        txt = f"{s.get('id')} {ts(s['from'])}  " + (lines_by_id.get(s.get("id"), "") or s.get("kind", ""))[:70]
        txt = txt.replace(":", "\\:").replace("'", "").replace("%", "\\%").replace(",", "\\,")
        vf = f"scale=480:270,pad=480:300:0:0,drawtext=text='{txt}':x=4:y=278:fontsize=12:fontcolor=white"
        if src.lower().endswith((".png", ".jpg")):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", vf, "-frames:v", "1", p])
        else:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-vf", vf, "-frames:v", "1", p])
        if os.path.exists(p): tiles.append(p)
    sheets = []
    for k in range(0, len(tiles), 24):
        lst = os.path.join(td, f"l{k}.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in tiles[k:k + 24]))
        out = os.path.join(outdir, f"shot-check-{k // 24 + 1:02d}.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "tile=4x6:padding=4", "-frames:v", "1", "-q:v", "4", out])
        sheets.append(out)
    return sheets


# ---------------- script checks ----------------
def league_shingles():
    """7-word runs of the League video as ay said it: draft-v26/vo-timing.json, else the carried SCRIPT-AS-SAID.md"""
    js, md = f"{PF}/lol-second-goat/draft-v26/vo-timing.json", f"{PF}/lol-second-goat/SCRIPT-AS-SAID.md"
    if os.path.exists(js):
        lg = " ".join((l.get("said") or l["text"]) for l in json.load(open(js))["lines"]); src = js
    elif os.path.exists(md):
        lg = " ".join(re.findall(r"^\s*\d+[a-z]?\.\s+(?:\(NEW\)\s*)?(.+)$", open(md, encoding="utf-8").read(), re.M)); src = md
    else: return None, None
    lw = re.findall(r"[a-z']+", lg.lower())
    return {" ".join(lw[i:i + 7]) for i in range(len(lw) - 6)}, src


def check_script(path, rep, short=False):
    rows, heads, raw = script_lines(path)
    if not rows:
        rep.add("FAIL", "W1", f"Script checks could not run: 0 lines parsed from {path}. The gate reads lines written as **ID.** text (for example **L1.** The line). Rewrite the script copy in that form, or leave out --script and say so in the delivery.")
        return {}
    rep.add("INFO", "W1", f"{len(rows)} script lines parsed from {path}.")
    if len(heads) < (1 if short else 2): rep.add("FAIL", "W1", "Chapter headings missing: every script copy keeps them (ay 2 Dec)." + ("" if short else " A Short or test cut under 90 s needs one: pass --short."))
    text = " ".join(t for _, t in rows)
    for pat, why in BANNED_PHRASES.items():
        for lid, t in rows:
            for m in re.finditer(pat, t, re.I):
                rep.add("FAIL", "W1", f"Line {lid}: \"{m.group(0)}\" ({why}).")
    ch = len(re.findall(r"\bchok\w*", text, re.I))
    if ch > 4: rep.add("WARN", "W1", f"'choke/choker/choking' said {ch} times; ay asked for few uses (script 8 n3).")
    shing, lsrc = league_shingles()
    if shing is None:
        rep.add("FAIL", "W1", f"League reuse check could not run: neither {PF}/lol-second-goat/draft-v26/vo-timing.json nor {PF}/lol-second-goat/SCRIPT-AS-SAID.md exists (refs delta-03 carries SCRIPT-AS-SAID.md: run kit/bootstrap.sh, or pass --root).")
    else:
        rep.add("INFO", "W1", f"League reuse check read {lsrc}.")
        for lid, t in rows:
            w = re.findall(r"[a-z']+", t.lower())
            hits = {" ".join(w[i:i + 7]) for i in range(len(w) - 6)} & shing
            if hits: rep.add("FAIL", "W1", f"Line {lid} reuses League video wording: \"{sorted(hits)[0]}\" (ay 3 Dec 00:13: never reuse lines).")
    longs = [(lid, len(s.split())) for lid, t in rows for s in sentences(t) if len(s.split()) > 45]
    if longs: rep.add("WARN", "W1", f"{len(longs)} sentences over 45 words. Read each one aloud, split it only if it runs out of breath: {', '.join(f'{a} ({b}w)' for a, b in longs[:25])}")
    dense = [(lid, len(re.findall(NUMWORD, s, re.I))) for lid, t in rows for s in sentences(t) if len(re.findall(NUMWORD, s, re.I)) >= 4]
    if dense: rep.add("WARN", "W1", f"{len(dense)} sentences carry 4+ numbers; give each number its own breath and its own moment on screen: {', '.join(f'{a} ({b})' for a, b in dense[:25])}")
    ck = f"{PF}/skills/goat-script/check.py"
    try:
        tmp = tempfile.mktemp(suffix=".txt"); open(tmp, "w").write(text)
        if not os.path.exists(ck): raise RuntimeError(f"{ck} not found (run kit/bootstrap.sh, or pass --root)")
        r = subprocess.run([sys.executable, ck, tmp], capture_output=True, text=True)
        if r.returncode != 0 or not r.stdout.strip(): raise RuntimeError(f"exit {r.returncode}: {(r.stderr or 'no output').strip()[-300:]}")
        rep.add("INFO", "W1", "Script numbers (goat-script check.py; none of them is a target):\n```\n" + r.stdout.strip() + "\n```")
    except Exception as e:
        rep.add("FAIL", "W1", f"Voice numbers check (goat-script check.py) could not run: {e}")
    return {lid: t for lid, t in rows}


def check_voice(script, why, rep):
    """goat-script voice_check.py: no draft without sourced facts, ay's own lines intact, and a reason for every part"""
    if why: rep.add("WARN", "V1", f"Voice check skipped: {why}. Say so to ay in the same message as the draft."); return
    if not script: rep.add("FAIL", "V1", "No --script, so nobody checked the facts and ay's own lines. Give --script <script.md> (or --no-voice \"why\" for a cut with no script)."); return
    repo = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
    vc = next((p for p in (f"{repo}/kit/skills/goat-script/voice_check.py", f"{PF}/skills/goat-script/voice_check.py", os.path.join(os.path.dirname(os.path.dirname(HERE)), "goat-script", "scripts", "voice_check.py")) if os.path.exists(p)), None)
    if not vc: rep.add("FAIL", "V1", f"voice_check.py not found (goat-script skill, or {PF}/skills/goat-script/: run kit/bootstrap.sh)."); return
    r = subprocess.run([sys.executable, vc, script], capture_output=True, text=True, env={**os.environ, "PROJECT_FILES": PF})
    out = (r.stdout + r.stderr).strip().splitlines(); bad = [l for l in out if l.startswith("FAIL")]
    for l in out:
        if l.startswith("WARN"): rep.add("WARN", "V1", l[5:])
    if r.returncode or bad:
        rep.add("FAIL", "V1", f"{max(len(bad), 1)} voice problems. Fix them with goat-script, references/WRITE-A-PART.md, then run: python3 {vc} {script}\n  - " + "\n  - ".join(x[5:] for x in (bad or out[-3:])[:15]))
    else: rep.add("INFO", "V1", "Voice check passes. " + " ".join(l for l in out if not l.startswith(("WARN", "READ"))))


def check_ideas(path, lines_by_id, rep):
    t = open(path, encoding="utf-8").read(); ids = set(lines_by_id)
    for row in re.findall(r"^\|\s*[A-Z]{1,2}\d+\s*\|.*\|\s*$", t, re.M):
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) < 3: continue
        iid, idea, status = cells[0], cells[1], cells[-1]; s_up = status.upper(); short = re.sub(r"\*", "", idea)[:80]
        if s_up.startswith("AY CUT") or "AY CUT" in s_up[:12]: continue
        if s_up.startswith("IN"):
            refs = [r for r in re.findall(r"\b([A-Z]{0,2}\d+[a-z]?\d?n?\d?)\b", status) if r in ids or re.match(r"^[A-Z]{1,2}\d", r)]
            missing = [r for r in refs if r not in ids]
            present = [r for r in refs if r in ids]
            if refs and not present: rep.add("FAIL", "W2", f"Idea {iid} ({short}) is marked IN at {refs}, but none of those lines is in this script copy.")
            elif missing: rep.add("WARN", "W2", f"Idea {iid} ({short}): lines {missing} named in the audit are not in this copy (present: {present}).")
        else:
            rep.add("WARN", "W2", f"Idea {iid} is open ({status[:60]}): {short}. Name it to ay with this draft; never drop it silently.")


def check_render(path, rep):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf", "blackdetect=d=0.5:pix_th=0.06", "-af", "silencedetect=n=-45dB:d=2.5,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", r):
        if float(m.group(1)) > 1: rep.add("FAIL", "R1", f"Black gap {m.group(1)}-{m.group(2)} s.")
    for m in re.finditer(r"silence_start: ([\d.]+)", r):
        rep.add("WARN", "R1", f"Silence over 2.5 s starting {float(m.group(1)):.1f} s (allowed only as a planned drop before a payoff).")
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    if m: rep.add("INFO" if abs(float(m[-1]) + 14) < 1.5 else "WARN", "R1", f"Integrated loudness {m[-1]} LUFS (target -14 for the final; drafts may be quieter).")


# ---------------- clip ends, references, glitches (ay 5 Dec 08:12 + 08:14) ----------------
def scene_cuts(path, a, b, thr=0.3):
    """times (source seconds) of shot changes between a and b"""
    a = max(0.0, a)
    cmd = ["ffmpeg", "-v", "info", "-ss", f"{a:.2f}", "-t", f"{b - a:.2f}", "-i", path, "-an", "-vf", f"select='gt(scene,{thr})',showinfo", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    return [a + float(m.group(1)) for m in re.finditer(r"pts_time:([0-9.]+)", err)]


def check_clip_ends(segs, media, rep):
    """C1: a clip may not run into the source's next shot. A shot change inside the last 1.2 s of what we show = FAIL."""
    for s in segs:
        v = s.get("visual") or {}
        if v.get("type") != "video": continue
        p = media.get(os.path.basename(v.get("src", "")))
        if not p: rep.add("FAIL", "C1", f"Line {s.get('id')} ({ts(s['from'])}): clip file not found under the media root, end not checked ({v.get('src')}). Give --media-root (edit engine: <work copy>/public)."); continue
        st0, rate = float(v.get("start") or 0), float(v.get("rate") or 1)
        end = st0 + s["dur"] / FPS * rate
        cuts = [c for c in scene_cuts(p, end - 1.2, end + 0.05) if end - 1.2 < c < end - 0.04]
        if cuts:
            c = cuts[-1]
            rep.add("FAIL", "C1", f"Line {s.get('id')} ({ts(s['from'] + s['dur'])} end): {os.path.basename(p)} runs {end - c:.2f} s into the next shot (cut at {c:.2f} s in the source). End the clip on the frame before the cut (ay 5 Dec 08:12).")


def changed_graphics(segs, prev_path, media):
    """graphics that are new vs the previous timeline (every graphic on a first draft): rendered files that are new or
    rendered after it, and drawn graphics whose segment id is new or whose data changed. Returns {key: seg}."""
    prev_segs = json.load(open(prev_path))["segs"] if prev_path else None
    pt = os.path.getmtime(prev_path) if prev_path else 0
    prev_files = {os.path.basename((x.get("visual") or {}).get("src", "") or "") for x in prev_segs or []}
    prev_drawn = {str(x.get("id")): json.dumps(x.get("visual"), sort_keys=True) for x in prev_segs or [] if is_drawn(x)}
    out = {}
    for s in segs:
        v = s.get("visual") or {}
        if not is_graphic(s): continue
        k = gkey(s)
        if prev_segs is None: out[k] = s
        elif is_drawn(s):
            if prev_drawn.get(k) != json.dumps(v, sort_keys=True): out[k] = s
        else:
            p = media.get(k)
            if k not in prev_files or (p and os.path.getmtime(p) > pt): out[k] = s
    return out


def check_refs(changed, rep):
    """G1: every new or changed graphic has a side-by-side with the reference frame it was built from (REF-REGISTRY.csv)."""
    reg = {}
    rp = os.path.join(os.path.dirname(HERE), "REF-REGISTRY.csv")
    if os.path.exists(rp):
        import csv
        for r in csv.DictReader(open(rp)): reg[r["graphic"]] = r
    for b in sorted(changed):
        comp = b.replace("-clean.mp4", "")
        r = reg.get(comp) or (reg.get(base_id(comp)) if is_drawn(changed[b]) else None)
        what = f"{comp} (drawn {changed[b]['visual'].get('type') or changed[b].get('kind')}, line {changed[b].get('id')})" if is_drawn(changed[b]) else comp
        if not r: rep.add("FAIL", "G1", f"{what}: new/changed graphic with no reference side-by-side in {rp} (ay 5 Dec: show the reference for every graphic). Add a row: graphic,sidebyside,reference,frames_opened."); continue
        sb = (r.get("sidebyside") or "").strip()
        sbp = sb if sb.startswith("/") else os.path.join(PF, sb)
        if not sb or not os.path.exists(sbp): rep.add("FAIL", "G1", f"{what}: side-by-side file missing ({sb or 'empty cell'}).")
        if not (r.get("frames_opened") or "").strip() or (r.get("frames_opened") or "").strip().startswith("0"):
            rep.add("FAIL", "G1", f"{what}: frames_opened is empty in REF-REGISTRY.csv: open the reference frames with Read and write 'n of m (paths)'.")
    if changed: rep.add("INFO", "G1", f"Reference rows checked for {len(changed)} new or changed graphics: {', '.join(sorted(changed))}.")


def check_glitches(changed, media, rep, render=None):
    """G2: frame-by-frame scan of every new/changed animated graphic for one-frame jumps/flashes (a frame unlike both
    neighbours while the neighbours match each other) and hard jumps mid-hold. Drawn graphics are scanned on --render."""
    for b in sorted(changed):
        s = changed[b]
        if is_drawn(s):
            if not render: continue  # G0 reports it
            cut = ["-ss", f"{s['from'] / FPS:.3f}", "-t", f"{s['dur'] / FPS:.3f}", "-i", render]
        else:
            p = media.get(b)
            if not p: continue
            cut = ["-i", p]
        raw = subprocess.run(["ffmpeg", "-v", "error", *cut, "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        n = len(raw) // 14400
        if n < 3: continue
        a = np.frombuffer(raw[: n * 14400], np.uint8).reshape(n, 90, 160).astype(np.int16)
        d1 = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))             # i -> i+1
        d2 = np.abs(a[2:] - a[:-2]).mean(axis=(1, 2))                  # i -> i+2
        hits = [i + 1 for i in range(n - 2) if d1[i] > 4 and d1[i + 1] > 4 and d2[i] < 0.35 * min(d1[i], d1[i + 1])]
        rep.add("INFO", "G2", f"{b}: {n} frames scanned for one-frame glitches.")
        if hits:
            rep.add("FAIL", "G2", f"{b}: one-frame glitch at {', '.join(f'{h / FPS:.2f}s' for h in hits[:6])} (frame differs from both neighbours, which match). Check those frames (ay 5 Dec: 7:07 glitch).")


def check_graphs(segs, path, script, render, rep, out):
    """G4: every graphic has its row in GRAPHS.csv, and every graph can be read without the voice (graph_check.py)."""
    path = path or next((p for p in (os.path.join(os.path.dirname(os.path.abspath(script or ".")), "GRAPHS.csv"),) if os.path.isfile(p)), None)
    need = [s for s in segs if is_graphic(s)]
    if not need: return
    if not path or not os.path.isfile(path):
        rep.add("FAIL", "G4", f"No GRAPHS.csv for {len(need)} graphics. One row for each, written before the code: what each axis is called, its first and last value, the one point, the reference picture (top of graph_check.py)."); return
    if not render: return  # G0 reports it
    try: sys.path.insert(0, HERE); import graph_check as gc
    except Exception as e: rep.add("FAIL", "G4", f"graph_check.py could not run: {e}"); return
    rows = {r["id"].strip(): r for r in gc.load(path)}; todo = []
    for s in need:
        r = rows.get(gkey(s)) or rows.get(str(s.get("id"))) or rows.get(base_id(s.get("id")))
        if not r: rep.add("FAIL", "G4", f"{gkey(s)} ({ts(s['from'])}) has no row in {path}."); continue
        todo.append({**r, "id": gkey(s), "start": s["from"] / FPS, "end": (s["from"] + s["dur"]) / FPS})
    if not todo: return
    for lv, m in gc.check(render, todo, open(script, encoding="utf-8").read() if script else "", os.path.join(out, "graphs")): rep.add(lv, "G4", m)
    rep.add("INFO", "G4", f"{len(todo)} rows checked. Open every picture in {os.path.join(out, 'graphs')} (ours beside the reference) and tick this list:\n" + gc.BY_EYE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeline"); ap.add_argument("--prev-timeline"); ap.add_argument("--allowed", default="")
    ap.add_argument("--script"); ap.add_argument("--ideas"); ap.add_argument("--render")
    ap.add_argument("--media-root", action="append"); ap.add_argument("--out", required=True)
    ap.add_argument("--graphs", help="the video's GRAPHS.csv (default: beside the script)")
    ap.add_argument("--no-ocr", action="store_true"); ap.add_argument("--no-sheets", action="store_true")
    ap.add_argument("--root", help="the project's shared folder (default $PROJECT_FILES or /mnt/project-files)")
    ap.add_argument("--short", action="store_true", help="a Short or test cut: one chapter heading is enough (automatic when the timeline is under 90 s)")
    ap.add_argument("--no-voice", metavar="WHY", help="skip V1 with a reason; it stays in the report as a WARN")
    a = ap.parse_args(); rep = Report(); os.makedirs(a.out, exist_ok=True)
    global PF
    if a.root: PF = os.path.abspath(a.root)
    short, why = a.short, "--short"
    if not short and a.timeline:
        try:
            d = json.load(open(a.timeline)); secs = (d.get("total") or sum(x["dur"] for x in d["segs"])) / FPS
            if secs < 90: short, why = True, f"timeline is {secs:.0f} s, under 90 s"
        except Exception: pass
    if short: rep.add("INFO", "W1", f"Short mode ({why}): one chapter heading is enough.")
    lines_by_id = check_script(a.script, rep, short) if a.script else {}
    if a.script or a.timeline: check_voice(a.script, a.no_voice, rep)
    if a.ideas: check_ideas(a.ideas, lines_by_id, rep)
    sheets = []
    if a.timeline:
        segs, total = load_tl(a.timeline)
        if json.load(open(a.timeline)).get("scratchVoice"):
            rep.add("WARN", "V0", "This draft uses the scratch voice (tools/scratch-vo): picture work only. Never publish it or send it as a final; ay records the real voice.")
        roots = a.media_root
        if not roots:
            td = os.path.dirname(os.path.abspath(a.timeline))
            cands = [os.path.join(os.path.dirname(td), "public"), os.path.join(td, "public"), f"{PF}/edit-engine/public",
                     os.path.join(os.path.dirname(os.path.dirname(HERE)), "edit-engine", "public"), f"{PF}/psych-video"]
            roots = [next((c for c in cands if os.path.isdir(c)), cands[-1])]
            how = "auto-detected"
        else: how = "from --media-root"
        print(f"media root ({how}): {', '.join(roots)}")
        rep.add("INFO", "M0", f"Media root ({how}): {', '.join(roots)}")
        media = index_media(roots)
        drawn = [s for s in segs if is_drawn(s)]
        if drawn and not a.render:
            rep.add("FAIL", "G0", f"{len(drawn)} drawn graphics ({', '.join(str(s.get('id')) for s in drawn[:12])}) have no file, so OCR, empty open and glitch checks need the draft: run again with --render <draft.mp4>.")
        rep.add("INFO", "G0", f"{sum(is_graphic(s) for s in segs)} graphics in the timeline ({len(drawn)} drawn in Remotion).")
        check_timeline(segs, rep, lines_by_id)
        n4 = check_empty_open(segs, media, rep, a.render)
        rep.add("INFO", "T4", f"Empty-open check measured {n4} graphics.")
        if a.prev_timeline: check_diff(segs, load_tl(a.prev_timeline)[0], set(x.strip() for x in a.allowed.split(",") if x.strip()), rep)
        check_clip_ends(segs, media, rep)
        ch = changed_graphics(segs, a.prev_timeline, media)
        check_refs(ch, rep); check_glitches(ch, media, rep, a.render)
        if not a.no_ocr: check_screen_text(segs, media, rep, a.out, a.render)
        check_graphs(segs, a.graphs, a.script, a.render, rep, a.out)
        if not a.no_sheets: sheets = shot_sheets(segs, media, lines_by_id, a.out, a.render)
    if a.render: check_render(a.render, rep)
    nf, nw = rep.count("FAIL"), rep.count("WARN")
    md = [f"# QA gate report\n\nInputs: timeline `{a.timeline}`, previous `{a.prev_timeline}`, script `{a.script}`, ideas `{a.ideas}`, render `{a.render}`.\n",
          f"**Result: {'BLOCKED' if nf else 'PASSES the automatic part'}. {nf} FAIL, {nw} WARN.** The manual half of QA-GATE.md still has to be ticked before ay sees the draft.\n"]
    for lvl in ("FAIL", "WARN", "INFO"):
        rows = [r for r in rep.rows if r[0] == lvl]
        if rows:
            md.append(f"\n## {lvl} ({len(rows)})\n")
            md += [f"- **{c}** {m}" for _, c, m in rows]
    if sheets: md.append("\n## Shot-check sheets (read every frame against its words)\n" + "\n".join(f"- `{s}`" for s in sheets))
    open(os.path.join(a.out, "QA-REPORT.md"), "w").write("\n".join(md) + "\n")
    print(f"{nf} FAIL, {nw} WARN -> {os.path.join(a.out, 'QA-REPORT.md')}")
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
