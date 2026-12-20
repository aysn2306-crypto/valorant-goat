#!/usr/bin/env python3
"""Check a knowledge note (references/note-template.md format) before anyone relies on it.

  python note_check.py <note.md> [more notes...]

FAIL (exit 1): a claim with no timestamped source, no status, no reason or no "when it applies"; missing
domain-version / updated lines. WARN: claims that read generic (no number, no named thing, no comparison), more than
half the claims resting on one creator, a note older than --max-age days (default 30: League patches every 2 weeks,
prices and firmware move too).
"""
import argparse, datetime as dt, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("notes", nargs="+"); ap.add_argument("--max-age", type=int, default=30)
a = ap.parse_args()
OK = {"CONFIRMED", "SINGLE", "DISPUTED", "OUTDATED", "CHECK"}
bad = 0
for path in a.notes:
    s = open(path, encoding="utf-8").read()
    fails, warns = [], []
    for key in ("topic:", "domain-version:", "updated:"):
        if key not in s: fails.append(f"front matter has no '{key}'")
    m = re.search(r"updated:\s*(\d{4}-\d\d-\d\d)", s)
    if m and (dt.date.today() - dt.date.fromisoformat(m.group(1))).days > a.max_age:
        warns.append(f"updated {m.group(1)}: older than {a.max_age} days, re-check the patch/prices before using")
    sec = re.search(r"^## Claims\s*\n(.*?)(?=^## |\Z)", s, re.S | re.M)
    if not sec: fails.append("no '## Claims' table"); rows = []
    else:
        rows = [r for r in sec.group(1).splitlines() if r.strip().startswith("|") and not re.match(r"^\|\s*-", r.strip())]
        rows = rows[1:]  # header
    statuses, creators = {}, {}
    for r in rows:
        c = [x.strip() for x in r.strip().strip("|").split("|")]
        if len(c) < 8: fails.append(f"row has {len(c)} cells, need 8: {r[:80]}"); continue
        cid, claim, why, when, src, others, checked, status = c[:8]
        if not re.search(r"\d+:\d\d|[?&]t=\d+", src): fails.append(f"{cid}: source has no timestamp ({src[:60]})")
        st = status.split()[0].upper() if status else ""
        if st not in OK: fails.append(f"{cid}: status '{status}' not one of {sorted(OK)}")
        if not why: fails.append(f"{cid}: no reason/evidence")
        if not when: fails.append(f"{cid}: no 'when it applies' (write 'always' if it really is)")
        if not (re.search(r"\d", claim) or re.search(r"\b[A-Z][\w'-]+", claim[1:]) or
                re.search(r"\b(than|instead|over|rather|beats|before|after)\b", claim, re.I)):
            warns.append(f"{cid}: reads generic (no number, name or comparison): {claim[:70]}")
        if st == "CONFIRMED" and not (others or checked) : fails.append(f"{cid}: CONFIRMED but no second source or check")
        statuses[st] = statuses.get(st, 0) + 1
        who = re.split(r"[,(\[]", src)[0].strip().lower(); creators[who] = creators.get(who, 0) + 1
    if rows and creators and max(creators.values()) > len(rows) / 2 and len(creators) < 3:
        warns.append(f"more than half the claims rest on one creator ({max(creators, key=creators.get)}): cross-check with 2-3 creators")
    if rows and statuses.get("SINGLE", 0) > len(rows) / 2:
        warns.append(f"{statuses['SINGLE']} of {len(rows)} claims are SINGLE-source")
    print(f"== {path}: {len(rows)} claims {statuses}")
    for x in fails: print("  FAIL", x)
    for x in warns: print("  WARN", x)
    if not fails: print("  PASS")
    bad += bool(fails)
sys.exit(1 if bad else 0)
