"""Measure a script against the reference transcripts (goat-script skill).
Usage: python3 check.py SCRIPT [--refs]   SCRIPT = a .md script or recording sheet (lines like **O1.** `0:00.0` text, **12.** text or **[16a]** ... · text) or plain .txt
Prints voice numbers, AI-tell shapes and credibility counts per 1,000 words, next to Jxmy, MachineLoLing, ay unscripted
("ay free": AY-FREESTYLE.md, what ay made up) and ay reading our lines ("ay reads": League take, 21 Nov; never a target).
Nothing it prints is a target (1 Jan 2027: dull scripts passed every number). Facts and ay's own lines: voice_check.py. 12 Dec: spelled-out numbers count as numbers ("a hundred and ten games"), plus number
density per sentence, long sentences, "actually", "So" openers and the humanizer tells (blader/humanizer, MIT, based on
Wikipedia's "Signs of AI writing"). --lines prints every sentence that breaks a cap, so you can fix it.
13 Dec: reference transcripts are bundled in the skill (references/transcripts/) and read from there first, then from
the shared folder. A missing transcript prints a WARNING to stderr and in the output; a column with no transcript at all
prints "n/a" and the verdict is marked INCOMPLETE (it never drops a column silently)."""
import re, sys, glob, statistics as st, os
VR = "/mnt/project-files/video-research"
BUNDLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "transcripts")
# One script, two homes: the kit copy (shared folder skills/goat-script/check.py) and the goat-script skill's
# scripts/check.py are the same file. The transcripts are never in the public kit: a bootstrapped project has them at the
# shared-folder paths below (private pack, refs delta-03); the skill bundles them in references/transcripts.
# GOAT_REFS can point at any other folder with the same layout (jxmy/, machineloling/, ay/).
BUNDLES = [b for b in (os.environ.get("GOAT_REFS"), BUNDLE, os.path.join(os.path.dirname(os.path.abspath(__file__)), "references", "transcripts")) if b]
def pick(bundled, *live):  # bundled copy first, then the shared-folder copies
    for p in tuple(os.path.join(b, bundled) for b in BUNDLES) + live:
        if os.path.exists(p): return p
    return os.path.join(BUNDLE, bundled)
JX = [pick(f"jxmy/{x}.txt", f"{VR}/jxmy-graphs/transcripts/{x}.txt") for x in ["3hZ6Su5PVnI", "E-F0qcmdWRA", "Rlyp8PLqFS0", "WyYOm44eQyI", "XMaPrXzclaQ", "eHZsARuvxfg", "eatF7QHwga4"]] + [pick("jxmy/QF17UQYg65o.txt", f"{VR}/transcripts/QF17UQYg65o.txt")]
ML = [pick(f"machineloling/{x}.txt", f"{VR}/transcripts/{x}.txt") for x in ["j7tOMY-HAsk", "3t5dEYyLua0"]]
AY = [pick("ay/vo-1121c-transcript.txt", "/mnt/project-files/lol-second-goat/voiceover/assembled/vo-1121c-transcript.txt")]  # ay reading our script, League take
FREE = [p for p in (os.environ.get("AY_FREESTYLE"), "/mnt/project-files/voice-skill/AY-FREESTYLE.md", "/mnt/project-files/skills-private/goat-script/references/AY-FREESTYLE.md") if p and os.path.exists(p)][:1] or ["voice-skill/AY-FREESTYLE.md"]
WARN = []
NUMW = r"(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|half)"
NUM = rf"(?:\d[\d,.]*%?|{NUMW}(?:[ -](?:and |a |point )?{NUMW})*)"
MAX_NUMS, MAX_WORDS, CAP = 2, 30, 45   # 30+ words is counted, not capped (30 Dec: ay unscripted and Jxmy both run on); --lines lists 45+ words and 3+ numbers
METHODS = r"\b(elo|plus-minus|plus minus|win shares|monte carlo|back-?test|hold-?out|confidence interval|standard deviation|sample size|regression|average|median|expected|rating|z-?score|shrink|bootstrap|benchmark|percentile|odds|chance)\b"
SAMPLE = rf"\b{NUM}\s*(?:\+\s*)?(?:more |big |pro |of (?:them|those|their) )?(?:games|series|players|seasons|years|splits|runs|matchups|patches|points of data|best of fives|comebacks|teams)\b"
EXAMPLE = r"\b(say|take|for example|think about it like this|imagine|picture|here's|let's flip|let's look|so if|went in at|went from|going from)\b"
WHY = r"\b(because|which means|that's why|so that's|the reason)\b"
LIMIT = r"\b(can't measure|doesn't show up|don't show up|isn't perfect|not perfect|keep in mind|data is thin|thin|doesn't have|no .{0,20} stats|assum\w+|can't|don't have|only (?:\w+ ){0,2}(?:series|games)|a hint|not proof|aren't proof|call it proof|too confident|small sample|never really got tested|only learns|correct for that)\b"
BASE = r"\b(if you just|than expected|than you'd expect|compared to|next to|against what|normally|a normal team|as often as|than elo (?:expects|expected|said))\b"
TELLS = {"same X, same Y": r"\bsame [\w']+(?: [\w']+)?, same\b",
         "it isn't X. it's Y": r"\b(?:isn't|is not|wasn't|aren't|doesn't|don't|not)\b[^.?!]{0,80}[.,;] (?:it's|it is|that's|they're|he's|but it's|it|just)\b",
         "announcing pivot": r"\b(which raises|now the surprise|a pattern appears|ties those together|that's the trap|here's the thing)\b",
         # humanizer (blader/humanizer SKILL.md sections 2-4, 12, 13, 17), 12 Dec
         "staged run-up / saying": r"\b(honestly\?|let's dive|let's break (?:this|it) down|here's what you need|the real question|at its core|what really matters|the heart of|let that sink in|read that again|the part that matters)",
         "AI words (humanizer 12)": r"\b(additionally|crucial|delve|enduring|enhance|garner|interplay|intricate|key (?:moment|factor|role)|landscape|meticulous\w*|pivotal|robust|showcas\w+|tapestry|testament|underscor\w+|vibrant|game-?changer)\b",
         "unnamed authority": r"\b(a lot of people (?:call|say)|experts (?:say|argue|believe)|many (?:say|believe)|some say)\b",
         "honestly (ay: never)": r"\bhonestly\b", "the word AI": r"\bAI\b", "dashes": r"\s[\u2013\u2014]\s|\s--\s"}

def text_of(p):
    t = open(p, encoding="utf-8").read()
    if os.path.basename(p) == "AY-FREESTYLE.md": return re.sub(r"\s+", " ", " ".join(b.partition("\n")[2] for b in t.split("\n## ")[1:]))
    if p.endswith(".md"):
        old = " ".join(x for _, x in re.findall(r"^\*\*\[([^\]]+)\]\*\*[^·]*· (.*)$", t, re.M))
        # 11 Dec fix: current scripts are "**O1.** `0:00.0` text" or "**12.** text" lines (prose), not "**[id]** ... · text"
        new = " ".join(re.findall(r"^\*\*\[?[\w.-]+?\]?\.?\*\*\s*(?:`[^`]*`\s*)?(.+)$", t, re.M))
        t = old if len(old.split()) >= len(new.split()) else new
        t = re.sub(r"\*\([^)]*\)\*|\*\*|`[^`]*`|\((?:NEW|BACK)\)", " ", t)
        if not t.split(): sys.exit(f"check.py: no script lines found in {p} (expected **ID.** text lines)")
    if "/voiceover/assembled/" in p or os.path.basename(p).startswith("vo-"):  # ay's take transcript: "00:00.30   1  words | words"
        t = "\n".join(re.sub(r"^\s*[\d:.]+\s+\S+\s+", "", l).replace(" | ", ". ").replace("(re-recorded)", "")
                      for l in t.splitlines()[2:])
    t = re.sub(r"\[\d+:\d+(:\d+)?\]|\[music\]|&gt;&gt;|\*\(hold\)\*", " ", t, flags=re.I)
    return re.sub(r"\s+", " ", t)

def count_nums(x):  # stats said in a sentence; a bare "one" ("one game", "one fight") is not a stat
    return sum(1 for m in re.findall(rf"\b{NUM}\b", x, re.I) if m.lower() not in ("one", "half"))

def measure(t):
    s = [x for x in re.split(r"(?<=[.!?])\s+", t) if x.split()]; L = [len(x.split()) for x in s]; W = len(t.split())
    wl = re.findall(r"[a-z']+", t.lower()); k = 1000 / W
    c = lambda p: len(re.findall(p, t, re.I)) * k
    per = lambda ws: sum(wl.count(w) for w in ws) * k
    nums = [count_nums(x) for x in s]
    return {"words": W, "median sentence": st.median(L), "spread of sentence length": st.pstdev(L), "numbers /1k": sum(nums) * k, "% under 5 words": 100 * sum(l <= 4 for l in L) / len(L),
            f"% sentences {MAX_WORDS}+ words": 100 * sum(l >= MAX_WORDS for l in L) / len(L),
            f"% sentences with {MAX_NUMS + 1}+ numbers": 100 * sum(n > MAX_NUMS for n in nums) / len(s),
            "'actually' /1k": wl.count("actually") * k,
            "% sentences opening 'So'": 100 * sum(bool(re.match(r"so\b", x.strip(), re.I)) for x in s) / len(s),
            "% joined (but/so/and/because)": 100 * sum(bool(re.search(r"\b(but|so|and|because|which)\b", x, re.I)) for x in s) / len(s),
            "% questions": 100 * sum(x.endswith("?") for x in s) / len(s),
            "we/let's /1k": per(["we", "us", "let's", "we've", "we're"]), "I /1k": per(["i", "i'm", "i've", "i'd", "my"]),
            "named methods /1k": c(METHODS), "sample sizes /1k": c(SAMPLE), "worked examples /1k": c(EXAMPLE),
            "why it matters /1k": c(WHY), "limits stated /1k": c(LIMIT), "baselines /1k": c(BASE),
            **{f"tell: {n} /1k": c(p) for n, p in TELLS.items()}}

def avg(paths, name):
    missing = [p for p in paths if not os.path.exists(p)]
    for p in missing:
        WARN.append(f"WARNING: {name} transcript missing: {p}")
        print(WARN[-1], file=sys.stderr)
    ms = [measure(text_of(p)) for p in paths if os.path.exists(p)]
    if not ms:
        WARN.append(f"WARNING: no {name} transcripts found: the {name} column is n/a and this verdict is INCOMPLETE")
        print(WARN[-1], file=sys.stderr)
        return None
    return {k: st.mean(m[k] for m in ms) for k in ms[0]}

if __name__ == "__main__":
    me = measure(text_of(sys.argv[1])); jx = avg(JX, "Jxmy"); ml = avg(ML, "MachineLoLing"); ay = avg(AY, "ay reading"); free = avg(FREE, "ay unscripted")
    cell = lambda col, k, w: f"{col[k]:{w}.1f}" if col else f"{'n/a':>{w}s}"
    print(f"{'':34s}{'script':>9s}{'Jxmy':>9s}{'MachineLoL':>12s}{'ay free':>9s}{'ay reads':>10s}")
    for k in me:
        print(f"{k:34s}{me[k]:9.1f}{cell(jx, k, 9)}{cell(ml, k, 12)}{cell(free, k, 9)}{cell(ay, k, 10)}")
    for w in WARN: print(w)
    if WARN: print("INCOMPLETE: copy the missing transcripts in (goat-script references/transcripts/) before trusting this verdict.")
    if "--lines" in sys.argv:  # every sentence over a cap, to fix by hand
        for x in re.split(r"(?<=[.!?])\s+", text_of(sys.argv[1])):
            n, w = count_nums(x), len(x.split())
            if n > MAX_NUMS or w >= CAP: print(f"[{w} words, {n} numbers] {x}")
