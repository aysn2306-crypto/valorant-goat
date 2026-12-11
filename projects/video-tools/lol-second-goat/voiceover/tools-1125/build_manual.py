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
GAP_LINE, GAP_SECTION, HOLD, LEAD_IN, TAIL_OUT = 0.35, 0.9, 2.0, 0.3, 0.5
SQUEEZE_DB, MAX_INNER_GAP = -38, 0.6
TAKE = dict(A="2026-11-25_16-39-57", B="2026-11-25_16-40-44", C="2026-11-25_16-42-19", D="2026-11-25_18-05-10",
            E="2026-11-25_18-17-54", F="2026-11-25_18-25-41", G="2026-11-25_18-38-42", H="2026-11-25_18-51-25", I="2026-11-25_18-55-00")

MAP = {
 "1": "C1", "1c": "C8", "3": "C10 C11", "3d": "C18 C19", "3c": "C21", "5": "C22", "6": "C23", "7": "C25",
 "9": "C30 C31", "10": "C34 C35 C36", "10b": "C38 C39 C40", "10c": "C41 C42 C43 C44 C45",
 "42p": "C46", "42": "C47 C48 C49 C50 C51 C52 C53", "43": "C54 C55 C56 C57 C58 C59",
 "11": "C60 C61 C62 C63", "11b": "C65", "13": "C66 C67", "13b": "C68", "14": "C69", "15": "C70 C73", "15x": "C74",
 "16a": "E0 E1", "16c": "E3 E5 E6 E7 E8 E10", "16": "E11 E12", "17": "E13 E14", "17a": "E15 E16",
 "18": "D8 D9", "18a": "E22 E23 E24", "18b": "E25 E26 E27 E28", "19": "E31 E32 E33 E34{0:16}",
 "20": "E35 E36 E37 E38 E39 E40", "20a": "E41 E42 E43 E44 E45 E46 E47",
 "47": "E49 E50 E51", "48": "E52 E53 E54 E55 E56", "49": "E57 E58", "49a": "E59 E60 E62",
 "16b": "E64 E65[0:8] E68 E69 E70 E71 E72",
 "22": "E73 E74", "23": "E75 E76{0:6}", "23a": "E77 E80", "24": "E81 E82 E83 E84 E85 E86",
 "24b": "F0 F1 F2 F3 F4 F6 F7", "26": "F9 F10 F11", "27": "F12 F14{0:4} F15 F17",
 "27b": "F18 F19 F20 F21{0:5} F22 F23", "51": "F24 F26 F27 F28 F29 F30", "53": "F31 F32", "55": "F33 F34 F35",
 "55b": "F38 F49 F50",
 "28": "F56 F53 F61 F62 F64 F65[0:8] F69", "29": "F70 F74 F75", "30": "F76 F77 F78 F79", "30a": "F80[0:7] F82",
 "30c": "F83 F84", "30b": "F85 F86", "31": "F87 F88 F89 F90 F91", "31a": "F92 F94", "46": "F95 F96 F98",
 "32": "F101", "33": "F102 F103 F104 F105", "34": "F106 F107 F108 F109", "34a": "F110 F111 F112 F113 F114 F115 F116",
 "35": "F118 F120", "37a": "F121 F122 F123", "37c": "F124", "37d": "F127 F128 F132", "37": "F133 F134 F135 F136 F137",
 "37e": "F138 F139", "37b": "F142 F143",
 "38a": "F144 F145 F146", "38c": "F147 F148 F149 F150{0:8}", "38e": "G0 G1 G2 G3 G4 G5", "38d": "G8 G9 G10 G11 G12 G13",
 "38f": "G14", "38": "G15", "39": "G16", "40": "G20 G21 G31 G32", "41": "G33 G34 G35", "42a": "G36", "56": "G39",
 "15b": "G44 G45 G46 G48", "15d": "G52 G53 G54", "15e": "G55 G56 G57 G58", "56b": "G59", "57": "G60", "57b": "G63 G64",
 "58": "G65 G67 G68 G69 G70", "59": "G71", "60": "G73", "61": "G74 G77", "63": "G79",
 "64": "I11 I13 I14 I7", "65": "I18 I19 I20", "66": "I22 I23 I24", "67": "I26 I27 I28 I29 I30",
 "68": "I31 I32 I33 I34 I35 I36 I37 I41 I42 I43", "68b": "I44", "69": "I45 I46", "70": "I51 I52 I53",
 "71": "I54 I55 I56 I57", "74": "I58 I59 I60 I61", "75": "I65", "76": "I67 I68", "77": "I69 I70", "78": "I71 I72 I73",
 "80": "I77 I78", "81": "I79 I81 I82", "82": "I83 I84 I85{0:2} I86 I87", "85": "I88 I89 I90 I91 I92 I93",
 "86": "I94 I95 I96 I100 I101 I102", "88": "I103 I105 I106 I108 I109", "92": "I110", "93": "I111 I112 I113 I114 I115",
 "94": "I116 I117", "101": "I118 I119 I120", "102": "I121 I122 I123 I124 I125 I126", "103": "I128 I129",
 "104": "I130 I131 I132 I133 I134 I135 I137", "105": "I158",
}
OVR = {
 "C1": "BLG just won Worlds by running the LCK gauntlet.", "C19": "that number 2 spot can very easily change hands.",
 "C36": "and it found its number 2.", "C48": "which are trophies,", "C49": "skill,", "C53": "and recognition.",
 "C58": "Faker's the 100,", "C62": "My first version somehow had", "C63": "Faker in 14th.",
 "E5": "Like how far ahead you are in gold and CS at 15 minutes,", "E27": "And where the old data is thin,",
 "E32": "which is who you play against,", "E33": "because stomping a bottom team isn't the same as beating a team like Gen.G for example.",
 "E39": "and the higher they're rated, the more you steal.", "E44": "they steal 22,", "E46": "That way a team that keeps beating good teams climbs fast,",
 "E47": "and the ratings show who was actually strong that year.",
 "E49": "So that's skill. All of that gets rolled into one rating", "E50": "for each of your seasons, and the model looks at your five best years",
 "E51": "and your single best year.", "E54": "by a hair, Chovy in 2025.", "E55": "This is about how well you play, not what you won, so that's why Chovy can top it",
 "E56": "without a Worlds.", "E57": "And putting his best years and his best season together, Chovy tops the whole skill part,",
 "E58": "with Knight just behind him.", "E59": "Chovy's ahead on CS, deaths and win rate,", "E60": "and Knight's ahead on gold and KDA,",
 "E69": "poster child for that.", "E76": "Worlds 100, MSI 56, LCK 44,",
 "F11": "and there's a stat called win shares that splits a team's wins between its players.",
 "F19": "JackeyLove and Ning.", "F22": "but he gets the smallest slice.", "F27": "how hard it was and your share of it.",
 "F29": "Canyon at 714", "F77": "40 or more big series,", "F81": "", "F84": "like Creme and JackeyLove.", "F88": "like Gumayusi and Zeka.",
 "F89": "And number 1 is Bin,", "F96": "and Bin tops the whole big games and clutch part,", "F108": "and that 13% isn't all him.",
 "F116": "that wouldn't make Chovy any worse.", "F124": "Down here under 0 are players whose teams actually did worse with them in it.",
 "F128": "around plus 5.", "F137": "and Faker's at about 21.", "F145": "Longevity is how many great years you had at the top,",
 "F148": "then Deft,", "F150": "who've been great every single year since 2018.",
 "G11": "that's the All-Pro team,", "G21": "which is called a back-test.", "G57": "14,",
 "G65": "Basically, the model rolls the dice.", "G67": "One roll, trophies count a bit more", "G68": "and skill a bit less.",
 "G69": "The next roll it's the other way round,", "G71": "If someone's only number 2 because of my exact numbers, a thousand rolls will find out.",
 "G77": "But the number 2 player came second in all 1000 too.",
 "I11": "Here's a League of Legends GOAT pyramid, which shows tiers of greatness.", "I7": "even in the bottom tiers.",
 "I20": "Perkz and Bjergsen both made the top 50.", "I22": "Tier 4 is the players who defined their era,",
 "I27": "The model has Uzi at 22 and Bengi at 43.", "I29": "and Uzi's", "I30": "in a lot of people's top 5.",
 "I33": "Bengi won 3, but his numbers rank 182nd.", "I35": "before 2018,",
 "I43": "He probably has the Intimidator badge on Hall of Fame.", "I44": "And Bengi's shotcalling and leadership don't show up either.",
 "I45": "And tier 3 is the all-time greats,", "I46": "so just some familiar names. I dunno if you guys have heard of these players.",
 "I54": "In number 3 is Chovy,", "I61": "And before Worlds, a lot of recent all-time lists didn't even have him in the top 10.",
 "I72": "then this year's Worlds final happened,", "I82": "This model is lowkey cinema.",
 "I84": "Split Faker's career down the middle,", "I85": "2013 to 2019", "I89": "ahead of Knight, ahead of everyone.",
 "I96": "Faker's alone at the top,", "I102": "to GOAT status?", "I105": "Knight beats him in skill and big games.",
 "I106": "Faker wins team impact, longevity and recognition.", "I109": "The trophies.",
 "I111": "Knight would need", "I112": "3 more Worlds, an MSI", "I116": "But one more thing. Speaking of catching Faker, I heard it was a Guma era,",
}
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
    pieces.append(seg); t += len(seg) / SR; prev_pause = ln["pause"]
pieces.append(np.zeros(int(TAIL_OUT * SR), np.float32)); t += TAIL_OUT
os.makedirs(OUT, exist_ok=True)
sf.write(os.path.join(OUT, "_assembled_raw.wav"), np.concatenate(pieces), SR, subtype="FLOAT")
json.dump(dict(sample_rate=SR, duration=round(t, 3), lines=timing), open(os.path.join(OUT, "timing.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
with open(os.path.join(OUT, "report.md"), "w", encoding="utf-8") as f:
    f.write(f"# Assembly report (hand cut list)\n\nLength {t:.1f} s, {len(timing)} of {len(lines)} sheet lines.\n\n| Line | Match | Said | Sheet |\n|---|---|---|---|\n")
    for r in report: f.write("| " + " | ".join(r) + " |\n")
print(f"{t:.1f} s, {len(timing)}/{len(lines)} lines; missing: {[r[0] for r in report if r[1] == 'MISSING']}")
