#!/usr/bin/env python3
"""Facts, fillers and ay's own lines: what a machine can check in a script (goat-script skill, references/WRITE-A-PART.md).

  voice_check.py SCRIPT.md --start [--ledger raw-asks.md]   write or refresh SCRIPT.voice.md: one row per part, one per line
  voice_check.py SCRIPT.md [--ledger raw-asks.md]           check it; exit 1 on any FAIL

The script's lines are read as **12.** text under ## part headings, the same form qa_gate.py reads. Two tables:
  | part | after it, the viewer thinks | how that moves the video's question | what it leaves open |
  | line | key | kind | source | words | note |
  AY   ay said it. source = F31 (AY-FREESTYLE.md) or a ledger id; words = 3+ words in a row that are in the source AND in the line
  NEW  we wrote it. source = the file or link its facts come from, "-" when it has none; words stays empty
The key is a fingerprint of the line's text: change the line and its row is blank again after --start.
The table keeps the ledger paths given with --start, so later runs (and qa_gate.py) need only the script.
A pass means the facts have a source and ay's words are still ay's. It does NOT mean the script is good: no check here can see that, so nothing
here scores sentence lengths or asks for borrowed phrases (until 1 Jan 2027 it did both, and dull scripts passed).

ay's passages are private and never in the repo: $AY_FREESTYLE, else voice-skill/AY-FREESTYLE.md or
skills-private/goat-script/references/AY-FREESTYLE.md in the shared folder ($PROJECT_FILES, default /mnt/project-files).
One script, two homes: kit/skills/goat-script/ and the goat-script skill's scripts/ hold the same file."""
import argparse, collections, hashlib, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import count_nums  # one way of counting numbers: "twenty twenty five" is one, a bare "one" is none

PF = os.environ.get("PROJECT_FILES", "/mnt/project-files")
MAX_NUM = 35                          # numbers per 1,000 words: ay 12, MOCH 21, Jxmy 27 on average
SAID = 0.45                           # share of a line's rare words found in one passage of ay's before "ay already said this"
STOP = set("""a an the and but so or if of to in on at for from with by as is are was were be been being it it's its that this these those there their they they're
he his him she her we our us you your i i'm my me not no do does did done don't didn't have has had having will would could should can can't just like really actually
kind also then than when what who which where why how all any some one two more most very because about into out up down over after before again get got go going went
say said make made know think way thing things lot even only still year years team teams game games win won world worlds best greatest player players roster""".split())


FILLER = {r"(?<!do )(?<!did )(?<!if )\byou know\b(?! (?:what|which|who|how|why|where|when|that|it|about)\b)": "ay 1 Jan 2027: no fillers",
          r"\blike,|(?:^|[.?!] )like (?=i |we |it |they )": "a loose 'like', ay 1 Jan 2027: no fillers",
          r"\bhonestly\b": "ay 3 Dec", r"\b(?:not|isn't|ain't) (?:a )?perfect\b[^.]{0,20}\b(?:model|ranking)|\b(?:model|ranking)\b[^.]{0,60}\b(?:not|isn't) perfect": "ay 1 Jan 2027: sounds unprofessional"}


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


def parts(p):
    """headings with script lines under them, in order"""
    out = []
    for b in re.split(r"^## ", open(p, encoding="utf-8").read(), flags=re.M)[1:]:
        h, _, x = b.partition("\n")
        if re.search(r"^\*\*\[?[A-Za-z0-9][\w.-]*\]?\.?\*\* ", x, re.M): out.append(h.strip().replace("|", "/"))
    return out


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


def read_parts(p):
    rows = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8").read().partition("| line | key |")[0].splitlines():
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if l.startswith("|") and len(c) == 4 and c[0] != "part" and not c[0].startswith("---"): rows[c[0]] = c
    return rows


def repeats(lines):
    """runs of 4+ words said in three or more lines, longest first, names left alone"""
    seen = collections.defaultdict(set)
    for i, t in lines:
        w = words(t)
        for n in range(4, 9):
            for j in range(len(w) - n + 1): seen[" ".join(w[j:j + n])].add(i)
    out = []
    for run, ids in sorted(seen.items(), key=lambda x: -len(x[0])):
        if len(ids) >= 3 and not any(run in r and ids <= i2 for r, i2 in out): out.append((run, ids))
    return out


def numbers(text): return 1000 * sum(count_nums(x) for x in sents(text)) / max(len(text.split()), 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script"); ap.add_argument("--start", action="store_true"); ap.add_argument("--ledger", action="append", default=[]); ap.add_argument("--table")
    a = ap.parse_args()
    fails, warns, left = [], [], []
    lines = script_lines(a.script)
    if not lines: sys.exit(f"FAIL no script lines found in {a.script} (expected **12.** text)")
    cp, ay = corpus()
    if not ay: sys.exit("FAIL AY-FREESTYLE.md not found. It is private: ask the main chat for a copy from the clutch project and save it as voice-skill/AY-FREESTYLE.md in the shared folder.")
    src = dict(ay); tp = a.table or re.sub(r"\.(md|txt)$", "", a.script) + ".voice.md"; table = read_table(tp); plan = read_parts(tp)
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
        out = [f"# Voice table for {os.path.basename(a.script)}", f"ay's words: `{cp}`. How to fill it: goat-script, references/WRITE-A-PART.md, steps 1 and 2.", "", *[f"ledger: `{p}`\n" for p in a.ledger],
               "| part | after it, the viewer thinks | how that moves the video's question | what it leaves open |", "|---|---|---|---|",
               *["| " + " | ".join(plan.get(h, [h, "", "", ""])) + " |" for h in parts(a.script)], "",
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
        heads = parts(a.script)
        for n, h in enumerate(heads):
            r = plan.get(h); need = ["what the viewer thinks after it", "how it moves the question"] + ([] if n == len(heads) - 1 else ["what it leaves open"])
            gone = need if not r else [x for x, c in zip(need, r[1:]) if len(words(c)) < 4]
            if gone: fails.append(f"part \"{h}\": {', '.join(gone)}: not written down (WRITE-A-PART.md, step 1){'' if r else '. Run --start again'}")
        for i, t in lines:
            r = table.get(i)
            if not r or r[1] != key(t): fails.append(f"line {i}: new or changed since the table was filled. Run --start again and fill its row"); continue
            kind, s, w, note = r[2].upper(), r[3], r[4].strip('" '), r[5]
            if kind not in ("AY", "NEW"): fails.append(f"line {i}: kind is empty (AY or NEW)"); continue
            if kind == "AY":
                if s not in src: fails.append(f"line {i}: source '{s}' is not in AY-FREESTYLE.md{' or the ledger' if a.ledger else ' (a ledger id needs --ledger)'}"); continue
                if len(words(w)) < 3: fails.append(f"line {i}: give at least three words in a row from {s}"); continue
                if not has(w, src[s]): fails.append(f"line {i}: \"{w}\" is not in {s}"); continue
                if not has(w, t): fails.append(f"line {i}: marked AY, but \"{w}\" is not in the line. Put ay's words back, or mark it NEW"); continue
                if not rare(w) or nearest(t, {s: src[s]}, idf)[1] < 0.25:
                    fails.append(f"line {i}: marked AY, but almost nothing in it is from {s}. Mark it NEW"); continue
                said = next((x for x in sents(src[s]) if has(w, x)), "")
                lost = [x for x in dict.fromkeys(words(said)) if x not in STOP and len(x) > 3 and stem(x) not in everything]
                if len(lost) >= 3: left.append(f"line {i} leaves out from {s}: {', '.join(lost[:9])}")
            else:
                if count_nums(t) and len(s) < 3: fails.append(f"line {i}: has a number and no source. Name the file or link it was checked in")
                elif count_nums(t) and re.fullmatch(r"[A-Z]\d+", s): warns.append(f"line {i}: has a number, and {s} is something ay said, not a source. Name the file it was checked in")
                n, share, hit = nearest(t, src, idf)
                if share >= SAID and len(hit) >= 4: warns.append(f"line {i}: ay talked about this in {n} ({', '.join(sorted(hit)[:7])}). Read it: if ay's version is there, use it")
        n_ay = sum(table[i][2].upper() == "AY" for i, _ in lines if i in table)
        print(f"{len(lines)} lines: {n_ay} in ay's words, {len(lines) - n_ay} new")

    for i, t in lines:
        for pat, why in FILLER.items():
            for m in re.finditer(pat, t, re.I): fails.append(f"line {i}: \"{m.group(0).strip()}\" ({why})")
    for run, ids in repeats(lines)[:8]: warns.append(f"\"{run}\" is in lines {', '.join(sorted(ids, key=lambda x: (len(x), x)))}: say it once")
    n = numbers(" ".join(t for _, t in lines)); print(f"numbers per 1,000 words {n:.0f} (ay 12, MOCH 21, Jxmy 27)")
    if n > MAX_NUM: warns.append(f"{n:.0f} numbers per 1,000 words: cut until each one left has something to be measured against")
    for x in left: print("READ", x, "(put the vivid ones back)")
    for x in warns: print("WARN", x)
    for x in fails: print("FAIL", x)
    print(f"{len(fails)} FAIL, {len(warns)} WARN"); sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
