"""Edit-ready voiceover assembler for the League #2 video.

Usage:  python assemble.py            (rebuild everything from config.json)
Reads every take listed in config.json from ay's Videos folder (read-only),
transcribes each once with faster-whisper word timestamps (cached in cache/),
finds the best take of every script line, cuts it with breath room, joins the
lines in script order with the script's pauses, normalises to -16 LUFS / -1 dBTP,
and writes out/voiceover.wav + out/timing.json + out/timing.csv + out/report.md.
"""
import json, re, os, sys, csv, subprocess, difflib
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
CFG["videos_dir"] = os.path.expandvars(os.path.expanduser(CFG.get("videos_dir", "")))  # %USERPROFILE% / ~ allowed (config.example.json)
CACHE = os.path.join(HERE, "cache"); OUT = os.path.join(HERE, "out")
os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
SR = 48000

NUMWORDS = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand percent fourteenth".split())

def norm_words(text):
    t = text.lower().replace("gen.g", "geng").replace("-", " ")
    toks = re.findall(r"[a-z0-9']+", t)
    return [w for w in toks if not w.isdigit() and w not in NUMWORDS]

def parse_script(path):
    lines, section = [], ""
    for raw in open(path, encoding="utf-8"):
        raw = raw.rstrip("\n")
        if raw.startswith("## "):
            section = raw[3:].strip(); continue
        m = re.match(r"^(\d+b?)\.\s+(.*)$", raw)
        if not m: continue
        num, text = m.group(1), m.group(2)
        if text.startswith("*(") and text.endswith(")*") or text.startswith("*(Knight") or text.startswith("*(merged"):
            continue  # dropped / merged lines
        redo = "[redo" in text
        pause = 0.0
        if "*(pause)*" in text: pause = CFG["pause_long"]
        elif "*(short pause)*" in text: pause = CFG["pause_short"]
        clean = re.sub(r"\*\*\[.*?\]\*\*\s*", "", text)
        clean = re.sub(r"\*\(.*?\)\*", "", clean).replace("**", "").strip()
        lines.append(dict(num=num, section=section, text=clean, redo=redo, pause_after=pause))
    return lines

def load_take(name):
    src = os.path.join(CFG["videos_dir"], name + ".mkv")
    wav = os.path.join(CACHE, name + ".wav"); js = os.path.join(CACHE, name + ".words.json")
    if not os.path.exists(wav):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", wav], check=True)
    if not os.path.exists(js):
        from faster_whisper import WhisperModel
        model = load_take.model = getattr(load_take, "model", None) or WhisperModel("medium.en", device="cpu", compute_type="int8")
        segs, _ = model.transcribe(wav, language="en", word_timestamps=True)
        words = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for s in segs for w in s.words]
        json.dump(words, open(js, "w", encoding="utf-8"))
    audio, _ = sf.read(wav, dtype="float32")
    words = json.load(open(js, encoding="utf-8"))
    for w in words: w["n"] = norm_words(w["w"])
    return audio, words

def line_key(num):
    return float(num[:-1]) + 0.5 if num.endswith("b") else float(num)

def in_ranges(num, ranges):
    k = line_key(num)
    for r in ranges:
        r = str(r)
        if r.endswith("b"):  # a single 'b' line, e.g. "37b"
            if k == line_key(r): return True
            continue
        a, _, b = r.partition("-")
        if float(a) <= k <= float(b or a) + 0.5: return True
    return False

def best_match(line, takes):
    """ay's rule (19 Nov): the LAST complete take of a line wins.
    Candidates = windows whose match is within 0.12 of the best and >= 0.75;
    of those, the latest one (recording order, then time) is used."""
    target = norm_words(line["text"])
    if not target: return None
    cands = []
    for ti, (name, ranges, audio, words) in enumerate(takes):
        if not in_ranges(line["num"], ranges): continue
        flat = [(i, t) for i, w in enumerate(words) for t in w["n"]]
        toks = [t for _, t in flat]; N = len(target)
        for L in range(max(1, N - 3), N + 5):
            for st in range(0, max(1, len(toks) - L + 1)):
                cand = toks[st:st + L]
                if cand[0] != target[0] and cand[-1] != target[-1]:
                    continue
                r = difflib.SequenceMatcher(None, target, cand, autojunk=False).ratio()
                cands.append(dict(ratio=r, take=ti, w0=flat[st][0], w1=flat[st + L - 1][0]))
    if not cands: return None
    top = max(c["ratio"] for c in cands)
    ok = [c for c in cands if c["ratio"] >= max(0.75, top - 0.12)] or [max(cands, key=lambda c: c["ratio"])]
    last_take = max(c["take"] for c in ok)
    ok = [c for c in ok if c["take"] == last_take]
    last_start = max(c["w0"] for c in ok)
    # among windows that start at the latest take of the line, keep the best-fitting one
    near = [c for c in ok if c["w0"] >= last_start - 3]
    return max(near, key=lambda c: c["ratio"])

def expand(words, w0, w1, guard_prev, guard_next):
    """Whisper mishears names and drops numbers from the match, so grow the window
    to the phrase edges: up to 3 words each way, while the gap is under 0.3 s and
    the word does not belong to the neighbouring script line."""
    END = (".", "?", "!", "...")
    for _ in range(6):
        if w0 > 0 and words[w0]["w"].startswith("."):  # "Gen" ".G" is one word
            w0 -= 1; continue
        if w0 == 0 or words[w0]["s"] - words[w0 - 1]["e"] >= 0.3: break
        if words[w0 - 1]["w"].endswith(END): break
        if any(t in guard_prev for t in words[w0 - 1]["n"]): break
        w0 -= 1
    for _ in range(3):
        if w1 + 1 >= len(words) or words[w1 + 1]["s"] - words[w1]["e"] >= 0.3: break
        if words[w1]["w"].endswith(END): break
        if any(t in guard_next for t in words[w1 + 1]["n"]): break
        w1 += 1
    return w0, w1

def frames_db(x, hop):
    n = len(x) // hop
    return 20 * np.log10(np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-12)

def cut(audio, words, w0, w1):
    s = max(0.0, words[w0]["s"] - 0.35)
    if w0 > 0: s = max(s, (words[w0 - 1]["e"] + words[w0]["s"]) / 2)
    e = words[w1]["e"] + 0.6
    if w1 + 1 < len(words): e = min(e, (words[w1]["e"] + words[w1 + 1]["s"]) / 2 + 0.05)
    a, b = int(s * SR), min(len(audio), int(e * SR))
    seg = audio[a:b].copy()
    # trim to the voice itself (Whisper word edges drift), keeping breath room
    hop = int(0.01 * SR); db = frames_db(seg, hop); loud = np.where(db > CFG["voice_db"])[0]
    if len(loud):
        i0 = max(0, loud[0] * hop - int(CFG["head_pad"] * SR)); i1 = min(len(seg), (loud[-1] + 1) * hop + int(CFG["tail_pad"] * SR))
        s += i0 / SR; seg = seg[i0:i1]; e = s + len(seg) / SR
    # squeeze long silences inside a line (restarts, thinking gaps) down to max_inner_gap
    db = frames_db(seg, hop); quiet = db < CFG["squeeze_db"]; keep = np.ones(len(seg), bool); run = 0
    maxq = int(CFG["max_inner_gap"] / 0.01)
    for i, q in enumerate(quiet):
        run = run + 1 if q else 0
        if run > maxq: keep[i * hop:(i + 1) * hop] = False
    seg = seg[keep]
    cum = np.concatenate([[0], np.cumsum(keep)])
    def remap(tt):  # time in the take -> seconds into the cut line
        i = int(round((tt - s) * SR)); i = min(max(i, 0), len(keep))
        return cum[i] / SR
    f = int(0.008 * SR)  # 8 ms fades, no clicks
    if len(seg) > 2 * f:
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    return s, e, seg, remap

def squeeze(seg):
    """Shorten any silence inside a piece to max_inner_gap (thinking gaps, breaths left by ay)."""
    hop = int(0.01 * SR); db = frames_db(seg, hop); quiet = db < CFG["squeeze_db"]
    keep = np.ones(len(seg), bool); run = 0; maxq = int(CFG["max_inner_gap"] / 0.01)
    for i, q in enumerate(quiet):
        run = run + 1 if q else 0
        if run > maxq: keep[i * hop:(i + 1) * hop] = False
    return seg[keep]

_WM = None
def words_of(seg):
    global _WM
    if _WM is None:
        from faster_whisper import WhisperModel
        _WM = WhisperModel("medium.en", device="cpu", compute_type="int8")
    p = os.path.join(CACHE, "_manual_line.wav"); sf.write(p, seg, SR)
    s, _ = _WM.transcribe(p, language="en", word_timestamps=True, condition_on_previous_text=False)
    return [(w.word.strip(), w.start, w.end) for x in s for w in x.words]

def main():
    script = parse_script(os.path.join(HERE, CFG["script"]))
    takes = [(t["name"], t["lines"]) + load_take(t["name"]) for t in CFG["takes"]]
    pieces, timing, report = [], [], []
    t = CFG["lead_in"]; pieces.append(np.zeros(int(t * SR), np.float32)); prev_sec = None
    def guards(k, side):
        rng = range(k - 2, k) if side == "prev" else range(k + 1, k + 3)
        g = set()
        for j in rng:
            if 0 <= j < len(script):
                toks = norm_words(script[j]["text"]); g |= set(toks[-3:] if side == "prev" else toks[:3])
        return g - set(norm_words(script[k]["text"]))

    for k, ln in enumerate(script):
        # match sentence by sentence, so a re-said sentence inside a line uses its last take
        sents = [x.strip() for x in re.split(r"(?<=[.?!])\s+", ln["text"]) if x.strip()]
        merged = []
        for x in sents:
            if merged and (len(norm_words(x)) < 5 or len(norm_words(merged[-1])) < 5): merged[-1] += " " + x
            else: merged.append(x)
        parts, ok = [], True
        if ln["num"] in CFG.get("manual", {}):
            # hand-picked splice: list of [take, in, out] in seconds, joined back to back
            if prev_sec is not None:
                gap = max(CFG["gap_section"] if ln["section"] != prev_sec else CFG["gap_line"], timing[-1]["pause_after"])
                pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
            start = t; wl = []; used = []; line_audio = []
            for item in CFG["manual"][ln["num"]]:
                if item[0] == "silence":  # a silent beat, e.g. a number shown on screen only
                    line_audio.append(np.zeros(int(item[1] * SR), np.float32)); used.append(f"silence {item[1]}s"); continue
                name, a_in, a_out = item
                _, _, audio, words = next(x for x in takes if x[0] == name)
                seg = squeeze(audio[int(a_in * SR):int(a_out * SR)].copy()); f = int(0.008 * SR)
                seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
                used.append(f"{name} {a_in:.1f}-{a_out:.1f}s")
                line_audio.append(seg)
            la = np.concatenate(line_audio)
            # word times: transcribe the finished line itself (whole-take word times drift and skip repeats)
            wl = [dict(w=w, start=round(t + s0, 3), end=round(t + s1, 3)) for w, s0, s1 in words_of(la)]
            pieces.append(la); t += len(la) / SR
            timing.append(dict(line=ln["num"], section=ln["section"], start=round(start, 3), end=round(t, 3), text=ln["text"],
                               said=" ".join(w["w"] for w in wl), takes=used, match=1.0, pause_after=ln["pause_after"], words=wl))
            prev_sec = ln["section"]
            report.append(f"| {ln['num']} | manual splice | {'; '.join(used)} | {' '.join(w['w'] for w in wl)[:110]} |")
            continue
        for x in merged:
            m = best_match(dict(ln, text=x), takes)
            if not m or m["ratio"] < CFG["min_ratio"]: ok = False; break
            name, _, audio, words = takes[m["take"]]
            m["w0"], m["w1"] = expand(words, m["w0"], m["w1"], guards(k, "prev"), guards(k, "next"))
            # sentences said back to back in the same take stay one continuous cut
            if parts and parts[-1][1] == name and m["w0"] >= parts[-1][0]["w0"] and m["w0"] - parts[-1][0]["w1"] <= 2:
                parts[-1][0]["w1"] = max(m["w1"], parts[-1][0]["w1"]); parts[-1][0]["ratio"] = min(parts[-1][0]["ratio"], m["ratio"])
            else:
                parts.append((m, name, words, audio))
        if not ok or not parts:
            report.append(f"| {ln['num']} | MISSING | | {ln['text'][:60]} |"); continue
        parts = [(m, name, words) + cut(audio, words, m["w0"], m["w1"]) for m, name, words, audio in parts]
        if prev_sec is not None:
            gap = CFG["gap_section"] if ln["section"] != prev_sec else CFG["gap_line"]
            gap = max(gap, timing[-1]["pause_after"])
            pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
        start = t; wl = []; saids = []; takes_used = []; ratios = []
        for i, (m, name, words, s, e, seg, remap) in enumerate(parts):
            if i:
                pieces.append(np.zeros(int(CFG["gap_sentence"] * SR), np.float32)); t += CFG["gap_sentence"]
            wl += [dict(w=w["w"], start=round(t + remap(w["s"]), 3), end=round(t + remap(w["e"]), 3)) for w in words[m["w0"]:m["w1"] + 1]]
            saids.append(" ".join(w["w"] for w in words[m["w0"]:m["w1"] + 1]))
            takes_used.append(f"{name} {s:.1f}-{e:.1f}s"); ratios.append(m["ratio"])
            pieces.append(seg); t += len(seg) / SR
        said = " ".join(saids)
        timing.append(dict(line=ln["num"], section=ln["section"], start=round(start, 3), end=round(t, 3),
                           text=ln["text"], said=said, takes=takes_used, match=round(min(ratios), 2),
                           pause_after=ln["pause_after"], words=wl))
        prev_sec = ln["section"]
        flag = "CHECK" if min(ratios) < 0.8 else "ok"
        report.append(f"| {ln['num']} | {flag} | {'; '.join(takes_used)} ({min(ratios):.2f}) | {said[:110]} |")
    pieces.append(np.zeros(int(CFG["tail_out"] * SR), np.float32))
    raw = os.path.join(CACHE, "assembled_raw.wav"); sf.write(raw, np.concatenate(pieces), SR, subtype="FLOAT")
    # two-pass loudnorm to -16 LUFS, -1 dBTP
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    st = json.loads(p.stderr[p.stderr.rfind("{"):p.stderr.rfind("}") + 1])
    af = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={st['input_i']}:measured_TP={st['input_tp']}:measured_LRA={st['input_lra']}"
          f":measured_thresh={st['input_thresh']}:offset={st['target_offset']}:linear=true,aresample=48000")
    out = os.path.join(OUT, "voiceover.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", "-c:a", "pcm_s16le", out], check=True)
    # lossless master for the shared folder (20 MB limit): one FLAC, or parts split in a gap between lines
    for f_ in os.listdir(OUT):
        if f_.startswith("voiceover") and f_.endswith(".flac"): os.remove(os.path.join(OUT, f_))
    flac = os.path.join(OUT, "voiceover.flac")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:a", "flac", "-compression_level", "12", flac], check=True)
    flac_parts = [("voiceover.flac", 0.0)]
    if os.path.getsize(flac) > 19 * 2**20:
        os.remove(flac)
        nparts = int(np.ceil(os.path.getsize(out) / (19 * 2**20 * 2.6))) + 1
        total = t + CFG["tail_out"]; cuts = [0.0]
        for k_ in range(1, nparts):
            target = total * k_ / nparts
            prevs = [x for x in timing if x["start"] > cuts[-1] + 30]
            best = min(prevs, key=lambda x: abs(x["start"] - target))
            cuts.append(round(best["start"] - 0.1, 3))
        cuts.append(total); flac_parts = []
        for k_ in range(nparts):
            name_ = f"voiceover.part{k_ + 1}.flac"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-ss", str(cuts[k_]), "-to", str(cuts[k_ + 1]),
                            "-c:a", "flac", "-compression_level", "12", os.path.join(OUT, name_)], check=True)
            flac_parts.append((name_, cuts[k_]))
    json.dump(dict(sample_rate=48000, master_flac=[dict(file=a_, starts_at=b_) for a_, b_ in flac_parts], duration=round(t + CFG["tail_out"], 3), lines=timing), open(os.path.join(OUT, "timing.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(os.path.join(OUT, "timing.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f); wr.writerow(["line", "start", "end", "text", "takes"])
        for x in timing: wr.writerow([x["line"], x["start"], x["end"], x["text"], " | ".join(x["takes"])])
    m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1]; TP = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", m)[-1]
    with open(os.path.join(OUT, "report.md"), "w", encoding="utf-8") as f:
        f.write(f"# Voiceover assembly\n\nLength {t + CFG['tail_out']:.1f} s, {len(timing)} lines placed, loudness {I} LUFS, true peak {TP} dBFS.\n\n")
        f.write("| Line | Status | Take (in-out, match) | What was said |\n|---|---|---|---|\n" + "\n".join(report) + "\n")
    print(open(os.path.join(OUT, "report.md"), encoding="utf-8").read())

if __name__ == "__main__":
    main()
