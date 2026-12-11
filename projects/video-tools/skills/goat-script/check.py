"""Measure a script against the reference transcripts (goat-script skill).
Usage: python3 check.py SCRIPT [--refs]   SCRIPT = a .md script or recording sheet (lines like **O1.** `0:00.0` text, **12.** text or **[16a]** ... · text) or plain .txt
Prints voice numbers, AI-tell shapes and credibility counts per 1,000 words, next to Jxmy and MachineLoLing."""
import re, sys, glob, statistics as st, os
VR = "/mnt/project-files/video-research"
JX = [f"{VR}/jxmy-graphs/transcripts/{x}.txt" for x in ["3hZ6Su5PVnI", "E-F0qcmdWRA", "Rlyp8PLqFS0", "WyYOm44eQyI", "XMaPrXzclaQ", "eHZsARuvxfg", "eatF7QHwga4"]] + [f"{VR}/transcripts/QF17UQYg65o.txt"]
ML = [f"{VR}/transcripts/{x}.txt" for x in ["j7tOMY-HAsk", "3t5dEYyLua0"]]
METHODS = r"\b(elo|plus-minus|plus minus|win shares|monte carlo|back-?test|hold-?out|confidence interval|standard deviation|sample size|regression|average|median|expected|rating|z-?score|shrink|bootstrap|benchmark|percentile|odds|chance)\b"
SAMPLE = r"\b\d[\d,.]*\s*(?:\+\s*)?(?:games|series|players|seasons|years|splits|runs|matchups|patches|points of data|best of fives)\b"
EXAMPLE = r"\b(say|take|for example|think about it like this|imagine|picture|here's|let's flip|let's look)\b"
WHY = r"\b(because|which means|that's why|so that's|the reason)\b"
LIMIT = r"\b(can't measure|doesn't show up|don't show up|isn't perfect|not perfect|keep in mind|data is thin|thin|doesn't have|no .{0,20} stats|assum\w+|can't|don't have)\b"
BASE = r"\b(if you just|than expected|than you'd expect|compared to|next to|against what)\b"
TELLS = {"same X, same Y": r"\bsame [\w']+(?: [\w']+)?, same\b",
         "it isn't X. it's Y": r"\b(?:isn't|is not|wasn't|aren't|doesn't|don't|not)\b[^.?!]{0,80}[.,;] (?:it's|it is|that's|they're|he's|but it's|it|just)\b",
         "announcing pivot": r"\b(which raises|now the surprise|a pattern appears|ties those together|that's the trap|here's the thing)\b"}

def text_of(p):
    t = open(p, encoding="utf-8").read()
    if p.endswith(".md"):
        old = " ".join(x for _, x in re.findall(r"^\*\*\[([^\]]+)\]\*\*[^·]*· (.*)$", t, re.M))
        # 11 Dec fix: current scripts are "**O1.** `0:00.0` text" or "**12.** text" lines (prose), not "**[id]** ... · text"
        new = " ".join(re.findall(r"^\*\*\[?[\w.-]+?\]?\.?\*\*\s*(?:`[^`]*`\s*)?(.+)$", t, re.M))
        t = old if len(old.split()) >= len(new.split()) else new
        t = re.sub(r"\*\([^)]*\)\*|\*\*|`[^`]*`|\((?:NEW|BACK)\)", " ", t)
        if not t.split(): sys.exit(f"check.py: no script lines found in {p} (expected **ID.** text lines)")
    t = re.sub(r"\[\d+:\d+(:\d+)?\]|\[music\]|&gt;&gt;|\*\(hold\)\*", " ", t, flags=re.I)
    return re.sub(r"\s+", " ", t)

def measure(t):
    s = [x for x in re.split(r"(?<=[.!?])\s+", t) if x.split()]; L = [len(x.split()) for x in s]; W = len(t.split())
    wl = re.findall(r"[a-z']+", t.lower()); k = 1000 / W
    c = lambda p: len(re.findall(p, t, re.I)) * k
    per = lambda ws: sum(wl.count(w) for w in ws) * k
    return {"words": W, "median sentence": st.median(L), "% under 5 words": 100 * sum(l <= 4 for l in L) / len(L),
            "% joined (but/so/and/because)": 100 * sum(bool(re.search(r"\b(but|so|and|because|which)\b", x, re.I)) for x in s) / len(s),
            "% questions": 100 * sum(x.endswith("?") for x in s) / len(s),
            "we/let's /1k": per(["we", "us", "let's", "we've", "we're"]), "I /1k": per(["i", "i'm", "i've", "i'd", "my"]),
            "named methods /1k": c(METHODS), "sample sizes /1k": c(SAMPLE), "worked examples /1k": c(EXAMPLE),
            "why it matters /1k": c(WHY), "limits stated /1k": c(LIMIT), "baselines /1k": c(BASE),
            **{f"tell: {n} /1k": c(p) for n, p in TELLS.items()}}

def avg(paths):
    ms = [measure(text_of(p)) for p in paths if os.path.exists(p)]
    return {k: st.mean(m[k] for m in ms) for k in ms[0]}

if __name__ == "__main__":
    me = measure(text_of(sys.argv[1])); jx = avg(JX); ml = avg(ML)
    print(f"{'':34s}{'script':>9s}{'Jxmy':>9s}{'MachineLoL':>12s}")
    for k in me:
        print(f"{k:34s}{me[k]:9.1f}{jx[k]:9.1f}{ml[k]:12.1f}")
