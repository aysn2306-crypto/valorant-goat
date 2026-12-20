#!/usr/bin/env python3
"""Pull the expert's SPECIFIC claims out of a transcript, so nothing concrete gets summarised away.

  python mine.py <video folder with transcript.json> [--vocab "Shen, Sundered Sky, PAW3950"] [--top 80]

Scores every sentence for what makes expert knowledge worth having, and writes claims-candidates.md (ranked, each with
its [m:ss] link and tags):
  NUM   numbers, units, prices, patch numbers, win rates, grams, Hz, DPI, gold, seconds
  CMP   comparisons and verdicts: better/worse than, instead of, over, overrated, beats, falls off
  CONTRA  against the common take: most people, everyone thinks, actually, the truth is, mistake, trap, don't
  COND  conditions: if you're a..., unless, against, into, only when, depends on
  WHY   reasoning: because, the reason, which means, so that
  REC   an action: build, buy, rush, skip, pick, ban, max, start, go for
  TERM  one of your --vocab names (champions, items, sensors, models)
This is a pointer, not the study: read the full transcript too, and every claim you keep gets its second checked.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import label

ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--vocab", default=""); ap.add_argument("--top", type=int, default=80)
a = ap.parse_args()
d = a.src if os.path.isdir(a.src) else os.path.dirname(a.src)
j = json.load(open(os.path.join(d, "transcript.json"), encoding="utf-8"))
words, url = j["words"], j.get("url", "")

# sentences: punctuation if present, else ~25-word windows broken at pauses > 0.7 s
sents, cur, t0, prev = [], [], None, None
has_punct = sum(1 for _, w in words if re.search(r"[.!?]$", w)) > len(words) / 60
for t, w in words:
    if t0 is None: t0 = t
    gap = (t - prev) if prev is not None else 0
    if cur and ((has_punct and re.search(r"[.!?]$", cur[-1])) or (not has_punct and (gap > 0.7 and len(cur) > 8 or len(cur) >= 28))):
        sents.append((t0, " ".join(cur))); cur, t0 = [], t
    cur.append(w); prev = t
if cur: sents.append((t0, " ".join(cur)))

P = {
    "NUM": r"\d|\b(two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|fifty|hundred|thousand|half|double|percent|grams?|hertz|dpi|ms|gold|seconds?|minutes?|patch|pounds?|quid|dollars?)\b",
    "CMP": r"\b(better|worse|best|worst|than|instead|rather|over(rated)?|underrated|beats?|outscales?|falls? off|stronger|weaker|lighter|heavier|cheaper|faster|slower|same as|equivalent|versus|vs)\b",
    "CONTRA": r"\b(most people|everyone|people think|actually|the truth|myth|mistake|trap|misconception|wrong|don'?t|never|stop|nobody|underrated|overrated|secret|people sleep)\b",
    "COND": r"\b(if you|if you'?re|unless|against|into|only when|only if|depends|when you'?re|as long as|in case)\b",
    "WHY": r"\b(because|the reason|which means|so that|that'?s why|since|due to|the point is)\b",
    "REC": r"\b(build|buy|rush|skip|pick|ban|max|start|go for|take|get|recommend|use|swap|sell|first item|core)\b",
}
vocab = [v.strip() for v in a.vocab.split(",") if v.strip()]
rows = []
for t, s in sents:
    tags = [k for k, p in P.items() if re.search(p, s, re.I)]
    terms = [v for v in vocab if re.search(r"\b" + re.escape(v) + r"\b", s, re.I)]
    if terms: tags.append("TERM")
    w = {"NUM": 2, "CMP": 2, "CONTRA": 2, "COND": 1.5, "WHY": 1.5, "REC": 1, "TERM": 2}
    score = sum(w[x] for x in tags) + 0.5 * len(terms)
    if score >= 3: rows.append((score, t, s, tags, terms))
rows.sort(key=lambda r: (-r[0], r[1]))
keep = sorted(rows[:a.top], key=lambda r: r[1])


def link(t):
    if not url: return label(t)
    return f"[{label(t)}]({url}{'&' if '?' in url else '?'}t={int(t)}s)"


with open(os.path.join(d, "claims-candidates.md"), "w", encoding="utf-8") as f:
    f.write(f"# Claim candidates ({len(keep)} of {len(sents)} sentences; words from: {j.get('source')})\n\n")
    f.write("Pointers only. Read the transcript around each one; keep a claim only with its reason and its condition.\n\n")
    for sc, t, s, tags, terms in keep:
        f.write(f"- {link(t)} `{' '.join(tags)}`{(' ' + ', '.join(terms)) if terms else ''}: {s}\n")
print(f"{len(sents)} sentences, {len(rows)} scored >= 3, wrote top {len(keep)} -> {os.path.join(d, 'claims-candidates.md')}")
