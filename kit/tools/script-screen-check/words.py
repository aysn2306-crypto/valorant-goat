"""Word timings for the narration, on VIDEO time (seconds from the start of the render).

Backends (--words):
  sphinx      offline forced alignment of each line's VO file to its script text (PocketSphinx, model ships inside the
              pip wheel, works in the cloud). Default. Right for the scratch voice, which says the script word for word.
  elevenlabs  ElevenLabs Forced Alignment API (key in env ELEVENLABS_API_KEY, host api.elevenlabs.io must be allowed in
              the cloud environment). Never write the key to a file.
  import:F    a words file made elsewhere (e.g. WhisperX on ay's PC): JSON list of {id, word, t0, t1} with t0/t1 in
              seconds FROM THE START OF THAT LINE'S VO FILE, or {word, t0, t1, video:true} already on video time.

Each line's VO starts at the first timeline segment that carries it (seg.from, PsychDraft.tsx plays <Audio> there).
Output: list of {id, i, word, t0, t1, src} where word is the script word as written (so cue words can be looked up).
"""
import os, re, json, subprocess, tempfile, sys

FPS = 30

# ---------- text -> spoken tokens ----------
SPECIAL = {
    "gen.g": ["gen", "g"], "t1": ["t", "one"], "g2": ["g", "two"], "369": ["three", "six", "nine"], "skt": ["s", "k", "t"],
    "machineloling": ["machine", "lol", "ing"], "vel'koz": ["vel", "koz"], "goat": ["goat"], "goats": ["goats"],
    "showmaker": ["show", "maker"], "koi": ["koi"], "us": ["us"], "pov": ["p", "o", "v"], "lol": ["lol"],
    "&": ["and"], "%": ["percent"], "vs": ["versus"],
}

def _num(n):
    from num2words import num2words
    return num2words(n).replace("-", " ").replace(",", "").split()

def spoken(word):
    """script word -> list of tokens the voice says (lower case, dictionary-style)."""
    w = word.strip()
    core = re.sub(r"^[^\w%&]+|[^\w%&.']+$", "", w).rstrip(".")
    low = core.lower()
    poss = ""
    if low.endswith("'s"):
        low, poss = low[:-2], "s"
    if low in SPECIAL:
        t = list(SPECIAL[low])
        if poss: t[-1] = t[-1] + "s" if len(t[-1]) > 1 else t[-1]
        return t
    m = re.fullmatch(r"(\d+)(%?)", low)
    if m:
        n = int(m.group(1)); out = []
        if 2000 <= n <= 2009: out = ["two", "thousand"] + (_num(n - 2000) if n > 2000 else [])
        elif 2010 <= n <= 2099: out = _num(n // 100) + _num(n % 100)
        else: out = _num(n)
        return out + (["percent"] if m.group(2) else [])
    m = re.fullmatch(r"(\d+)\.(\d+)", low)
    if m: return _num(int(m.group(1))) + ["point"] + [t for d in m.group(2) for t in _num(int(d))]
    m = re.fullmatch(r"(\d+)-(\d+)", low)
    if m: return _num(int(m.group(1))) + _num(int(m.group(2)))
    if core.isupper() and 2 <= len(core) <= 4 and core.isalpha():
        return list(low) + (["s"] if poss else [])
    low = re.sub(r"[^a-z']", "", low)
    return [low + poss] if low else []

# crude letters -> ARPAbet for names the dictionary lacks (alignment is constrained, so rough is fine)
_DI = [("tch", "CH"), ("ch", "CH"), ("sh", "SH"), ("th", "TH"), ("ph", "F"), ("ng", "NG"), ("ck", "K"), ("qu", "K W"),
       ("ee", "IY"), ("oo", "UW"), ("ou", "AW"), ("ai", "EY"), ("ay", "EY"), ("oa", "OW"), ("ea", "IY"), ("ie", "IY"),
       ("ow", "OW"), ("oy", "OY"), ("er", "ER"), ("ar", "AA R"), ("or", "AO R")]
_SI = dict(a="AE", e="EH", i="IH", o="AA", u="AH", b="B", d="D", f="F", g="G", h="HH", j="JH", k="K", l="L", m="M",
           n="N", p="P", r="R", s="S", t="T", v="V", w="W", x="K S", z="Z")

def g2p(w):
    w = re.sub(r"[^a-z]", "", w.lower()); out = []; i = 0
    while i < len(w):
        for a, b in _DI:
            if w.startswith(a, i): out.append(b); i += len(a); break
        else:
            c = w[i]
            if c == "c": out.append("S" if i + 1 < len(w) and w[i + 1] in "eiy" else "K")
            elif c == "y": out.append("IY" if i == len(w) - 1 else ("Y" if i == 0 else "IH"))
            elif c == "e" and i == len(w) - 1 and len(w) > 2: pass  # silent final e
            elif c in _SI: out.append(_SI[c])
            i += 1
    ph = " ".join(out).split()
    ded = [p for k, p in enumerate(ph) if k == 0 or p != ph[k - 1]]
    return " ".join(ded) or "AH"

# ---------- audio ----------
def pcm16k(path):
    return subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                          capture_output=True, check=True).stdout

def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout.strip() or 0)

_DEC = None
def _decoder():
    global _DEC
    if _DEC is None:
        from pocketsphinx import Decoder, get_model_path
        mp = get_model_path()
        _DEC = Decoder(hmm=os.path.join(mp, "en-us/en-us"), dict=os.path.join(mp, "en-us/cmudict-en-us.dict"), loglevel="FATAL")
    return _DEC

def align_sphinx(audio_path, text):
    """-> [(script_word, t0, t1)] seconds from the start of the file, or None if alignment failed."""
    words = text.split()
    toks = [spoken(w) for w in words]
    d = _decoder()
    flat = []
    for k, ts in enumerate(toks):
        for t in ts:
            if d.lookup_word(t) is None: d.add_word(t, g2p(t), True)
            flat.append((k, t))
    if not flat: return None
    try:
        d.set_align_text(" ".join(t for _, t in flat))
        d.start_utt(); d.process_raw(pcm16k(audio_path), full_utt=True); d.end_utt()
        segs = [(s.word, s.start_frame / 100, s.end_frame / 100) for s in d.seg()]
    except Exception:
        return None
    segs = [s for s in segs if s[0] not in ("<s>", "</s>", "<sil>", "[NOISE]") and not s[0].startswith("+")]
    if len(segs) != len(flat): return None
    out = {}
    for (k, _), (_, a, b) in zip(flat, segs):
        a0, b0 = out.get(k, (a, b)); out[k] = (min(a0, a), max(b0, b))
    return [(words[k], *out[k]) for k in range(len(words)) if k in out]

def align_even(audio_path, text):
    """fallback: words spread by letter count over the voiced part of the file (rough, flagged as src=even)."""
    words = text.split(); D = dur(audio_path) or 1.0
    lens = [max(1, len(re.sub(r"\W", "", w))) for w in words]; tot = sum(lens); c = 0; out = []
    for w, n in zip(words, lens):
        out.append((w, D * c / tot, D * (c + n) / tot)); c += n
    return out

def align_elevenlabs(audio_path, text):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key: raise SystemExit("ELEVENLABS_API_KEY is not set (add it as a cloud environment secret, never in a file)")
    import urllib.request, uuid
    b = uuid.uuid4().hex; body = b""
    body += f"--{b}\r\nContent-Disposition: form-data; name=\"text\"\r\n\r\n{text}\r\n".encode()
    body += f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n".encode()
    body += open(audio_path, "rb").read() + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/forced-alignment", data=body, method="POST",
                                 headers={"xi-api-key": key, "Content-Type": f"multipart/form-data; boundary={b}"})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    ws = [w for w in r.get("words", []) if w.get("text", "").strip()]
    words = text.split()
    if len(ws) != len(words):  # API splits on whitespace too; if counts differ, map in order as far as they go
        ws = ws[:len(words)]
    return [(words[k], float(w["start"]), float(w["end"])) for k, w in enumerate(ws)]

# ---------- timeline ----------
def vo_lines(timeline, lines, vo_dir):
    """-> [(id, text, audio_path, start_s)] for every line the render voices, in order."""
    T = json.load(open(timeline)); txt = lines
    seen = set(); out = []
    for s in T["segs"]:
        if not s.get("vo") or s["id"] in seen: continue
        seen.add(s["id"])
        p = os.path.join(vo_dir, os.path.basename(s["vo"]))
        if s["id"] not in txt or not os.path.exists(p):
            print(f"  ! no text or audio for {s['id']} ({p})", file=sys.stderr); continue
        out.append((s["id"], txt[s["id"]], p, s["from"] / FPS))
    return out

def build(timeline, lines_json, vo_dir, backend="sphinx", cache=None):
    L = json.load(open(lines_json))
    txt = {x["id"]: x["text"] for x in L} if isinstance(L, list) else dict(L)
    imported = None
    if backend.startswith("import:"):
        imported = json.load(open(backend[7:]))
        if imported and imported[0].get("video"):
            return [dict(id=w.get("id", "?"), i=k, word=w["word"], t0=w["t0"], t1=w["t1"], src="import") for k, w in enumerate(imported)]
    cache_d = json.load(open(cache)) if cache and os.path.exists(cache) else {}
    rows = []
    for lid, text, path, st in vo_lines(timeline, lines_json and txt, vo_dir):
        key = f"{backend}|{lid}|{text}|{os.path.getsize(path)}"
        if key in cache_d: al, src = cache_d[key]
        else:
            al, src = None, backend
            if backend == "sphinx": al = align_sphinx(path, text)
            elif backend == "elevenlabs": al = align_elevenlabs(path, text)
            elif imported is not None:
                ws = [w for w in imported if w.get("id") == lid]
                al = [(w["word"], w["t0"], w["t1"]) for w in ws] or None
            if not al: al, src = align_even(path, text), "even"
            cache_d[key] = (al, src)
        for k, (w, a, b) in enumerate(al):
            rows.append(dict(id=lid, i=k, word=w, t0=round(st + a, 3), t1=round(st + b, 3), src=src))
    if cache: json.dump(cache_d, open(cache, "w"))
    return rows

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("timeline"); ap.add_argument("lines"); ap.add_argument("vo_dir")
    ap.add_argument("out"); ap.add_argument("--words", default="sphinx")
    a = ap.parse_args()
    rows = build(a.timeline, a.lines, a.vo_dir, a.words, cache=a.out + ".cache")
    json.dump(rows, open(a.out, "w"), indent=0)
    from collections import Counter
    print(len(rows), "words;", dict(Counter(r["src"] for r in rows)))
