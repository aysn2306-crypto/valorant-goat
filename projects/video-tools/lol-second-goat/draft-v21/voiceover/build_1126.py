"""Hand cut list for the 25 Nov re-record: every sheet line -> the blocks that make its latest clean read.

python build_manual.py <takes wav dir (out/)> <sheet_ids.md> <out dir>

Keys are take letter + block index from blocks_clean.json (A=16-39-57 ... I=18-55-00, see blocks_idx.txt).
  "E65[0:8]"  cut the AUDIO to words 0..7 of that block (drops a restart or a stumble at the end)
  "E34{0:16}" keep the whole audio but only those words in the timing (whisper hallucinated the rest)
OVR replaces whisper's words for a block with what ay actually says (checked with a second recogniser where
whisper gave up); the times are reused when the counts match, else spread over the block.
"""
import json, os, re, sys, difflib
import numpy as np, soundfile as sf
sys.argv += [] ; TAK, SHEET, OUT = sys.argv[1:4]
SR = 48000
GAP_LINE, GAP_SECTION, HOLD, LEAD_IN, TAIL_OUT = 0.35, 0.9, 2.0, 0.7, 0.5  # LEAD_IN: BLG about 0.8 s in, clear of the caster (LOCKED 22 Nov)
SQUEEZE_DB, MAX_INNER_GAP = -38, 0.6
TAKE = dict(A="2026-11-26_17-04-18", B="2026-11-26_17-17-35")
MAP = json.load(open("map_1126.json"))  # line -> "B12 B13[0:5] ..." (automap first pass, then checked by hand)
OVR = json.load(open("ovr_1126.json")) if os.path.exists("ovr_1126.json") else {}
# pauses after a line that the graphics need: tier reveals, the Knight reveal (71), the cinema meme after 81 (LOCKED
# 21 Nov), the trophies gap, the Guma minion panel after 94. 27c, 46a and 37f are recorded now, so no stand-in holds.
PAUSE = {"55b": 1.6, "68b": 1.7, "71": 1.72, "81": 2.2, "85": 1.73, "88": 1.81, "94": 4.36}
D = json.load(open("blocks_clean.json"))

def parse_sheet(path):
    out = []
    for m in re.finditer(r"^(\d+[a-z]?)\.\s+(.*)$", open(path, encoding="utf-8").read(), re.M):
        lid, text = m.groups()
        out.append(dict(id=lid, text=re.sub(r"\*\(.*?\)\*", "", text).strip(), pause=HOLD if "*(hold)*" in text else 0.0))
    return out

def frames_db(x, hop):
    n = len(x) // hop
    return 20 * np.log10(np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-12)

def squeeze(seg):
    hop = int(0.01 * SR); quiet = frames_db(seg, hop) < SQUEEZE_DB
    keep = np.ones(len(seg), bool); run = 0; maxq = int(MAX_INNER_GAP / 0.01)
    for i, q in enumerate(quiet):
        run = run + 1 if q else 0
        if run > maxq: keep[i * hop:(i + 1) * hop] = False
    cum = np.cumsum(keep)
    return seg[keep], lambda t: float(cum[int(np.clip(t * SR, 0, len(seg) - 1))]) / SR

def words_of(key):
    b = D[key]; ws = [dict(w=w["w"], s=w["s"], e=w["e"]) for w in b["words"]]
    if key in OVR:
        new = OVR[key].split()
        if len(new) == len(ws): ws = [dict(w=n, s=w["s"], e=w["e"]) for n, w in zip(new, ws)]
        elif new:
            s0 = ws[0]["s"] if ws else b["b0"]; e0 = ws[-1]["e"] if ws else b["b1"]
            s0 = min(s0, b["b0"] + 0.05); e0 = max(e0, b["b1"] - 0.05)
            tot = sum(len(n) + 1 for n in new); c = 0; ws = []
            for n in new:
                a = s0 + (e0 - s0) * c / tot; c += len(n) + 1
                ws.append(dict(w=n, s=a, e=s0 + (e0 - s0) * c / tot))
        else: ws = []
    return ws

audio = {}
def take_audio(L):
    if L not in audio: audio[L] = sf.read(os.path.join(TAK, "_" + TAKE[L] + ".wav"), dtype="float32")[0]
    return audio[L]

lines = parse_sheet(SHEET)
sections = set(json.load(open(SHEET.replace("sheet_ids.md", "sections.json"))))
pieces = [np.zeros(int(LEAD_IN * SR), np.float32)]; t = LEAD_IN; timing = []; report = []; prev_pause = 0.0; used = set()
for li, ln in enumerate(lines):
    spec = MAP.get(ln["id"])
    if spec: spec = re.sub(r"\s+", " ", spec).strip()
    if not spec:
        report.append((ln["id"], "MISSING", "", ln["text"])); continue
    la = []; words = []; cur = 0.0; prev = None
    for tokn in spec.split():
        m = re.match(r"^([A-I]\d+)(?:\[(\d+):(\d+)\])?(?:\{(\d+):(\d+)\})?$", tokn); key = m.group(1); used.add(key)
        b = D[key]; ws = words_of(key); st, en = b["b0"] - 0.12, b["b1"] + 0.15
        if m.group(2):
            a, z = int(m.group(2)), int(m.group(3)); raw = D[key]["words"]
            st = max(st, raw[a]["s"] - 0.1) if a > 0 else st
            en = min(en, raw[z - 1]["e"] + 0.12); ws = ws[a:z]
        if m.group(4): ws = ws[int(m.group(4)):int(m.group(5))]
        st = max(0.0, st); A = take_audio(key[0])
        seg, remap = squeeze(A[int(st * SR):int(en * SR)].copy()); f = int(0.01 * SR)
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        if la:
            same_take = prev[0] == key[0] and int(key[1:]) == int(prev[1:]) + 1
            real = D[key]["b0"] - D[prev]["b1"] - 0.27 if same_take else 0.12
            g = max(0.05, min(0.35, real)); la.append(np.zeros(int(g * SR), np.float32)); cur += g
        for w in ws: words.append(dict(w=w["w"], s=cur + remap(w["s"] - st), e=cur + remap(w["e"] - st)))
        la.append(seg); cur += len(seg) / SR; prev = key
    seg = np.concatenate(la)
    gap = 0 if not timing else max(GAP_SECTION if ln["id"] in sections else GAP_LINE, prev_pause)
    pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
    said = " ".join(w["w"] for w in words)
    timing.append(dict(line=ln["id"], start=round(t, 3), end=round(t + len(seg) / SR, 3), text=ln["text"], said=said, takes=spec.split(),
                       pause_after=ln["pause"], words=[dict(w=w["w"], start=round(t + w["s"], 3), end=round(t + w["e"], 3)) for w in words]))
    sim = difflib.SequenceMatcher(None, ln["text"].lower().split(), said.lower().split(), autojunk=False).ratio()
    report.append((ln["id"], f"{sim:.2f}", said, ln["text"]))
    pieces.append(seg); t += len(seg) / SR; prev_pause = max(ln["pause"], PAUSE.get(ln["id"], 0.0))
pieces.append(np.zeros(int(TAIL_OUT * SR), np.float32)); t += TAIL_OUT
os.makedirs(OUT, exist_ok=True)
sf.write(os.path.join(OUT, "_assembled_raw.wav"), np.concatenate(pieces), SR, subtype="FLOAT")
json.dump(dict(sample_rate=SR, duration=round(t, 3), lines=timing), open(os.path.join(OUT, "timing.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
with open(os.path.join(OUT, "report.md"), "w", encoding="utf-8") as f:
    f.write(f"# Assembly report, 26 Nov takes\n\nLength {t:.1f} s, {len(timing)} of {len(lines)} sheet lines.\n\n| Line | Match | Said | Sheet |\n|---|---|---|---|\n")
    for r in report: f.write("| " + " | ".join(r) + " |\n")
print(f"{t:.1f} s, {len(timing)}/{len(lines)} lines; missing: {[r[0] for r in report if r[1] == 'MISSING']}")
