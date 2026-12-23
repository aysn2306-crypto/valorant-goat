#!/usr/bin/env python3
"""Check a Shorts script against the patterns of narrated Shorts with 1M+ views.

  python3 short_check.py script.txt            # one spoken line per row, nothing else in the file
  python3 short_check.py script.txt --wps 3.3  # the narrator's measured pace, words a second

FAIL is something ay has ruled out or that no 1M+ Short in the study does. LOOK is a line to read again.
A clean run does not make a script good: read it aloud too.
"""
from __future__ import annotations

import argparse
import re
import statistics
import sys
from pathlib import Path

ENDING_FAIL = [
    (r"^so,? yeah\b", "a 'so yeah' ending"),
    (r"\b(subscribe|follow (me|us|for)|let me know|comment below|full (video|episode))\b", "a request or an advert as the last line"),
    (r"^(so )?(in short|in the end|overall|to sum up|that'?s why .{1,40} is (so )?(good|great|the best))", "a summary as the last line"),
]
INTRO_FAIL = r"\b(in this video|today (we|i)|let'?s talk about|welcome (back )?to|have you ever wondered)\b"
GAME_RATING = r"\b2k(\d\d)?\b"
ONE_GAME = r"\b(against|versus|vs\.?) (the )?[A-Z][a-z]+|\b(last|on) (night|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b"
NUMBER = r"\d[\d,.'\"]*%?"


def sentences(text: str) -> list[str]:
    text = re.sub(r"\b(Dr|Mr|Mrs|St|vs)\.", r"\1", text)
    return [s.strip() for s in re.split(r"(?<=[.?!])[\"”]?\s+", text) if re.search(r"\w", s)]


def check(text: str, wps: float) -> tuple[list[str], list[str], dict[str, float]]:
    sents = sentences(" ".join(text.split()))
    if not sents:
        raise SystemExit("no sentences found")
    counts = [len(s.split()) for s in sents]
    fails: list[str] = []
    looks: list[str] = []
    last = sents[-1]
    for pattern, why in ENDING_FAIL:
        if re.search(pattern, last, re.I):
            fails.append(f"ending: {why}: {last}")
    if re.search(r"\bso,? yeah\b", " ".join(sents[-3:-1]), re.I):
        fails.append("ending: 'so yeah' in the lines before the last one")
    if counts[-1] <= 5:
        looks.append(f"ending: {counts[-1]} words, check it is a fact and not a clever closer: {last}")
    if re.search(INTRO_FAIL, " ".join(sents[:2]), re.I):
        fails.append("intro: talks about the video instead of the subject")
    if counts[0] / wps > 4:
        looks.append(f"intro: first sentence takes {counts[0] / wps:.1f} s: {sents[0]}")
    short = sum(c <= 5 for c in counts) / len(counts)
    if short > 0.15:
        looks.append(f"flow: {short:.0%} of the sentences have 5 words or fewer, so join some")
    for s, c in zip(sents, counts):
        if c > 30:
            looks.append(f"long: {c} words in one sentence: {s}")
        if len(re.findall(NUMBER, s)) > 2:
            looks.append(f"numbers: more than two in one sentence: {s}")
        if re.search(GAME_RATING, s, re.I):
            fails.append(f"evidence: a video game rating: {s}")
        if re.search(ONE_GAME, s):
            looks.append(f"evidence: is this one game used as proof? {s}")
    stats = {
        "words": sum(counts),
        "seconds": sum(counts) / wps,
        "median words a sentence": statistics.median(counts),
        "share of sentences of 5 words or fewer": short,
        "numbers": len(re.findall(NUMBER, " ".join(sents))),
    }
    return fails, looks, stats


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("script", type=Path)
    parser.add_argument("--wps", type=float, default=3.3, help="words a second of the narrator (default 3.3)")
    args = parser.parse_args()
    if args.wps <= 0:
        parser.error("--wps must be above 0")
    fails, looks, stats = check(args.script.read_text(encoding="utf-8"), args.wps)
    for name, value in stats.items():
        print(f"{name}: {value:.2f}" if isinstance(value, float) else f"{name}: {value}")
    for line in fails:
        print("FAIL", line)
    for line in looks:
        print("LOOK", line)
    print(f"{len(fails)} FAIL, {len(looks)} LOOK")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
