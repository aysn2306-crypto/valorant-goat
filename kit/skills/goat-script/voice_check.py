#!/usr/bin/env python3
"""Does this script sound like ay? Line by line, against words ay really made up (goat-script skill, references/AY-VOICE.md).

  voice_check.py SCRIPT.md --start [--ledger raw-asks.md]   write or refresh SCRIPT.voice.md, one row per line
  voice_check.py SCRIPT.md [--ledger raw-asks.md]           check it; exit 1 on any FAIL

The script's lines are read as **12.** text, the same form qa_gate.py reads. Each row of the table:
  | line | key | kind | source | words | note |
  AY   ay said it. source = F31 (AY-FREESTYLE.md) or a ledger id; words = 3+ words in a row that are in the source AND in the line
  NEW  we wrote it. source = the F passage it follows; words = 3+ words in a row from that passage; note = what it takes from it
The key is a fingerprint of the line's text: change the line and its row is blank again after --start.
A NEW line about something ay already said fails, unless the note says "not ay's because ...". So does the same model on six lines.
The table keeps the ledger paths given with --start, so later runs (and qa_gate.py) need only the script.

ay's passages are private and never in the repo: $AY_FREESTYLE, else voice-skill/AY-FREESTYLE.md or
skills-private/goat-script/references/AY-FREESTYLE.md in the shared folder ($PROJECT_FILES, default /mnt/project-files).
One script, two homes: kit/skills/goat-script/ and the goat-script skill's scripts/ hold the same file."""
import argparse, collections, hashlib, math, os, re, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import count_nums  # one way of counting numbers: "twenty twenty five" is one, a bare "one" is none

PF = os.environ.get("PROJECT_FILES", "/mnt/project-files")
MIN_SPREAD, MIN_LONG = 8.0, 12.0      # ten Jxmy and MachineLoLing videos: 8.5 to 11.4 and 14% to 33%; ay 11.6 and 22%; our scripts 15 to 17: 5.3 to 6.0 and 4% to 5%
MAX_NUM = 35                          # numbers per 1,000 words: ay 12, Jxmy 17 to 41 (27 on average), script 17 39
ENOUGH = 100                          # sentences needed before the whole-script numbers can FAIL. In 40-sentence pieces 14 of 72 human ones miss them
SAID = 0.45                           # share of a line's rare words found in one passage of ay's before "ay already said this"
STOP = set("""a an the and but so or if of to in on at for from with by as is are was were be been being it it's its that this these those there their they they're
he his him she her we our us you your i i'm my me not no do does did done don't didn't have has had having will would could should can can't just like really actually
kind also then than when what who which where why how all any some one two more most very because about into out up down over after before again get got go going went
say said make made know think way thing things lot even only still year years team teams game games win won world worlds best greatest player players roster""".split())


def words(t): return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", t.lower().replace("\u2019", "'"))
def sents(t): return [s for s in re.split(r"(?<=[.!?])\s+", t) if s.split()]
def key(t): return hashlib.sha1(" ".join(words(t)).encode()).hexdigest()[:8]
def stem(w): return re.sub(r"(ing|ed|es|s|'s)$", "", w) if len(w) > 4 else w
def rare(t): return {stem(w) for w in words(t) if w not in STOP and len(w) > 2}
def has(run, t): return f" {' '.join(words(run))} " in f" {' '.join(words(t))} "


def script_lines(p):
    rows = []
    for m in re.finditer(r"^\*\*\[?([A-Za-z0-9][\w.-]*?)\]?\.?\*\*\s*(?:\*\([^)]*\)\*\s*)?(?:`[^`]*`\s*)?(.+)$", open(p, encoding="utf-8").read(), re.M):
        t = re.sub(r"\*\*(NEW|CHANGED)\*\*|\[(changed|new|moved)[^\]]*\]", "", m.group(2), flags=re.I).strip()
        if re.match(r"(clip|new)\b,", m.group(1) + ",", re.I): continue
        rows.append((m.group(1).rstrip("."), t))
    return rows


def corpus():
    for p in (os.environ.get("AY_FREESTYLE"), f"{PF}/voice-skill/AY-FREESTYLE.md", f"{PF}/skills-private/goat-script/references/AY-FREESTYLE.md"):
        if p and os.path.exists(p):
            out = {}
            for b in open(p, encoding="utf-8").read().split("\n## ")[1:]:
                h, _, x = b.partition("\n")
                out[h.split("|")[0].strip()] = re.sub(r"\s+", " ", x).strip()
            return p, out
    return None, {}


def ledger(p):
    out = {}
    if p and os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            c = [x.strip() for x in l.split("|")]
            if len(c) >= 5 and re.fullmatch(r"[A-Z]\d+", c[0]):
                q = re.findall(r'"([^"]{12,})"', l)
                if q: out[c[0]] = " ".join(q)
    return out


def nearest(line, passages, idf):
    """the passage holding the largest share of this line's rare words: (id, share, words shared)"""
    r = rare(line); total = sum(idf.get(w, 1) for w in r)
    best = (None, 0.0, set())
    for i, t in passages.items():
        hit = r & rare(t); share = sum(idf.get(w, 1) for w in hit) / total if total else 0
        if share > best[1]: best = (i, share, hit)
    return best


def read_table(p):
    rows = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) >= 6 and re.fullmatch(r"[0-9a-f]{8}", c[1]): rows[c[0]] = c[:6]
    return rows


def shape(text):
    s = sents(text); L = [len(x.split()) for x in s]; W = len(text.split())
    nums = sum(count_nums(x) for x in s)
    flat, run = [], [0] if L else []
    for i in range(1, len(L)):
        if max(L[j] for j in run + [i]) - min(L[j] for j in run + [i]) <= 5: run.append(i)
        else:
            if len(run) >= 5: flat.append(run)
            run = [i]
    if len(run) >= 5: flat.append(run)
    return {"sentences": len(L), "spread": st.pstdev(L) if L else 0, "long": 100 * sum(l >= 25 for l in L) / max(len(L), 1),
            "numbers": 1000 * nums / max(W, 1), "joined": 100 * sum(bool(re.match(r"(and|but|so|because)\b", x, re.I)) for x in s) / max(len(s), 1),
            "flat": [(len(r), s[r[0]]) for r in flat]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script"); ap.add_argument("--start", action="store_true"); ap.add_argument("--ledger", action="append", default=[]); ap.add_argument("--table")
    a = ap.parse_args()
    fails, warns, left, models = [], [], [], collections.defaultdict(list)
    lines = script_lines(a.script)
    if not lines: sys.exit(f"FAIL no script lines found in {a.script} (expected **12.** text)")
    cp, ay = corpus()
    if not ay: sys.exit("FAIL AY-FREESTYLE.md not found. It is private: ask the main chat for a copy from the clutch project and save it as voice-skill/AY-FREESTYLE.md in the shared folder.")
    src = dict(ay); tp = a.table or re.sub(r"\.(md|txt)$", "", a.script) + ".voice.md"; table = read_table(tp)
    if os.path.exists(tp):
        for p in re.findall(r"^ledger: `([^`]+)`", open(tp, encoding="utf-8").read(), re.M):
            if p not in a.ledger: a.ledger.append(p)
    a.ledger = [p if os.path.isabs(p) or not os.path.exists(p) else os.path.abspath(p) for p in a.ledger]
    for p in a.ledger:
        if not os.path.exists(p): sys.exit(f"FAIL ledger not found: {p}")
        src.update({k: v for k, v in ledger(p).items() if k not in src})
    everything = rare(" ".join(t for _, t in lines))
    df = collections.Counter(w for t in src.values() for w in rare(t)); idf = {w: math.log((1 + len(src)) / n) for w, n in df.items()}

    if a.start:
        out = [f"# Voice table for {os.path.basename(a.script)}", f"ay's words: `{cp}`. How to fill it: goat-script, references/AY-VOICE.md, \"The check\".", "", *[f"ledger: `{p}`\n" for p in a.ledger],
               "| line | key | kind | source | words | note |", "|---|---|---|---|---|---|"]
        blank = 0
        for i, t in lines:
            old = table.get(i)
            if old and old[1] == key(t) and old[2]: out.append("| " + " | ".join(old) + " |"); continue
            n, share, hit = nearest(t, src, idf); blank += 1
            hint = f"closest: {n}, {share:.0%} ({', '.join(sorted(hit)[:5])})" if n else "nothing close"
            out.append(f"| {i} | {key(t)} |  |  |  | {hint} |")
        open(tp, "w", encoding="utf-8").write("\n".join(out) + "\n")
        print(f"{tp}: {len(lines)} lines, {blank} to fill"); return

    if not table: fails.append(f"no voice table ({tp}): run --start, then fill it")
    else:
        for i, t in lines:
            r = table.get(i)
            if not r or r[1] != key(t): fails.append(f"line {i}: new or changed since the table was filled. Run --start again and fill its row"); continue
            kind, s, w, note = r[2].upper(), r[3], r[4].strip('" '), r[5]
            if kind not in ("AY", "NEW"): fails.append(f"line {i}: kind is empty (AY or NEW)"); continue
            if s not in src: fails.append(f"line {i}: source '{s}' is not in AY-FREESTYLE.md{' or the ledger' if a.ledger else ' (a ledger id needs --ledger)'}"); continue
            if len(words(w)) < 3: fails.append(f"line {i}: give at least three words in a row from {s}"); continue
            if not has(w, src[s]): fails.append(f"line {i}: \"{w}\" is not in {s}"); continue
            if kind == "AY":
                if not has(w, t): fails.append(f"line {i}: marked AY, but \"{w}\" is not in the line. Put ay's words back, or mark it NEW"); continue
                if not rare(w) or nearest(t, {s: src[s]}, idf)[1] < 0.25:
                    fails.append(f"line {i}: marked AY, but almost nothing in it is from {s}. Mark it NEW"); continue
                said = next((x for x in sents(src[s]) if has(w, x)), "")
                lost = [x for x in dict.fromkeys(words(said)) if x not in STOP and len(x) > 3 and stem(x) not in everything]
                if len(lost) >= 3: left.append(f"line {i} leaves out from {s}: {', '.join(lost[:9])}")
            else:
                if s not in ay: fails.append(f"line {i}: a NEW line follows an F passage, {s} is a ledger row")
                if len(words(note)) < 4 or note.lower().startswith("closest:"): fails.append(f"line {i}: say in the note what it takes from {s} (\"opens on the fact, adds with and, flat ending\")")
                models[(s, " ".join(words(w)))].append(i)
                n, share, hit = nearest(t, src, idf)
                if share >= SAID and len(hit) >= 4 and "not ay's because" not in note.lower().replace("\u2019", "'"):
                    (fails if n in ay else warns).append(f"line {i}: ay already talked about this in {n} ({', '.join(sorted(hit)[:7])}). Use ay's words, or note \"not ay's because ...\"")
        for (s, w), ids in models.items():
            if len(ids) > 5: fails.append(f"lines {', '.join(ids)}: all follow the same words of {s} (\"{w}\"). Find the passage that really fits each one")
        n_ay = sum(table[i][2].upper() == "AY" for i, _ in lines if i in table)
        print(f"{len(lines)} lines: {n_ay} in ay's words, {len(lines) - n_ay} new")

    m = shape(" ".join(t for _, t in lines)); big = m["sentences"] >= ENOUGH; put = fails if big else warns
    print(f"spread {m['spread']:.1f} (ay 11.6, Jxmy 10.6)   25+ words {m['long']:.0f}% (ay 22%)   numbers per 1,000 {m['numbers']:.0f} (ay 12, Jxmy 27)   open with and/but/so/because {m['joined']:.0f}% (ay 39%)")
    if m["spread"] < MIN_SPREAD: put.append(f"sentences are too even: spread {m['spread']:.1f}, needs {MIN_SPREAD:.0f}. Let one thought run on, then drop to a few words")
    if m["long"] < MIN_LONG: put.append(f"only {m['long']:.0f}% of sentences run to 25 words, needs {MIN_LONG:.0f}%")
    if m["numbers"] > MAX_NUM: warns.append(f"{m['numbers']:.0f} numbers per 1,000 words: cut or move to the screen until each one left has something to be measured against")
    if m["joined"] < 25: warns.append(f"only {m['joined']:.0f}% of sentences join on with and, but, so or because")
    for n, first in m["flat"]: warns.append(f"flat stretch, {n} sentences of about the same length, from: \"{first[:70]}\"")
    if not big: warns.append(f"{m['sentences']} sentences is too few for the whole-script numbers to fail it: read them as a hint")
    for x in left: print("READ", x, "(put the vivid ones back)")
    for x in warns: print("WARN", x)
    for x in fails: print("FAIL", x)
    print(f"{len(fails)} FAIL, {len(warns)} WARN"); sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
