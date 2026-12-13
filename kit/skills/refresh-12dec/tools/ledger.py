#!/usr/bin/env python3
"""Ledger gate for ANY video (generalised from psych-video/ledger-work/build_ledger.py, 12 Dec 2026).

    python3 ledger.py init  <video folder> "<video title>"   # makes <video>/ledger-work/ with raw-asks.md + an empty status file
    python3 ledger.py build <video folder>                     # writes <video>/AY-MASTER-LEDGER.md (head + gate list + full ledger)
    python3 ledger.py gate  <video folder>                     # prints the gate list only; exit 1 if any row blocks

raw-asks.md rows: `ID | UTC time | msg id tail | where | "ay's exact words" | applies to` under `## <section>` headings.
IDs are one capital letter + digits (T1, T001, A518; T1 and T001 are the same row for status lookups). Every
other line must be blank, a `#` comment or a `## ` heading: a line that does not parse is a WARN naming it, and `gate`
exits 1 while any line does not parse (so an ask in the wrong format can never pass the gate silently). Status files: `ledger-work/status-<n>-<draft>.tsv`, lines
`ID<TAB>STATUS<TAB>proof`; later files (by name) win. STATUS is one of DONE, SUPERSEDED, AWAITING AY, PARTLY, NOT DONE,
UNVERIFIED. Only DONE (draft time + a frame you opened) and SUPERSEDED (ay's later quote) pass. A row with no status
counts as UNVERIFIED. Optional hand-written `ledger-work/mid.md` (repeated asks, conflicts) goes between head and gate.
"""
import re, glob, collections, os, sys
PASS = ("DONE", "SUPERSEDED")
ORDER = ["DONE", "SUPERSEDED", "AWAITING AY", "PARTLY", "NOT DONE", "UNVERIFIED"]

ID = re.compile(r"^([A-Z])(\d+)$")

def key(i):
    """T1, T01 and T001 -> T1"""
    m = ID.match(i.strip()); return f"{m.group(1)}{int(m.group(2))}" if m else i.strip()

def load(W):
    st = {}; bad = []
    for f in sorted(glob.glob(os.path.join(W, "status-*.tsv"))):
        for line in open(f, encoding="utf-8"):
            line = line.rstrip("\n")
            if not line or line.startswith("#"): continue
            i, s, p = (line.split("\t", 2) + ["", ""])[:3]; st[key(i)] = (s.strip(), p)
    rows = []
    for n, line in enumerate(open(os.path.join(W, "raw-asks.md"), encoding="utf-8"), 1):
        line = line.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#") and not line.startswith("## "): continue
        if line.startswith("## "): rows.append(("SEC", line[3:])); continue
        parts = [x.strip() for x in re.split(r"\s*\|\s*", line.strip().strip("|"))] if "|" in line else []
        if len(parts) < 6 or not ID.match(parts[0]):
            why = "the id is not one capital letter + digits (T1, T001)" if parts and not ID.match(parts[0]) else "fewer than 6 columns"
            bad.append((n, line, why)); continue
        i, t, mid, where = parts[:4]; applies = parts[-1]; words = " | ".join(parts[4:-1])
        rows.append((i, t, where, words, applies))
    for n, line, why in bad:
        print(f"WARN raw-asks.md line {n} does not parse ({why}): {line[:120]}")
    return st, rows, bad

esc = lambda s: s.replace("|", "\\|")

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    cmd, V = sys.argv[1], sys.argv[2].rstrip("/"); W = os.path.join(V, "ledger-work")
    if cmd == "init":
        title = sys.argv[3] if len(sys.argv) > 3 else os.path.basename(V)
        os.makedirs(W, exist_ok=True)
        p = os.path.join(W, "raw-asks.md")
        if not os.path.exists(p):
            open(p, "w").write(f"# Raw atomic asks for {title} (working file for AY-MASTER-LEDGER.md). Source: project chat + threads, author ay.\n"
                               "# Format: ID | UTC time | msg id (tail) | where | ay's exact words | applies to\n"
                               "# IDs: one capital letter + digits, e.g. T1 or T001. One row per line; every other line is blank, a # comment\n"
                               "# or a ## heading. A line that does not parse blocks `ledger.py gate`.\n"
                               "# Example: T001 | 13 Dec 09:12 | a1b2 | main chat | \"make the mouse bars gold\" | G1\n\n## Project chat\n")
        open(os.path.join(W, "status-0-start.tsv"), "a").close()
        open(os.path.join(W, "TITLE"), "w").write(title + "\n")
        print("made", W); return
    st, rows, bad = load(W)
    asks = [r for r in rows if r[0] != "SEC"]
    status = lambda i: st.get(key(i), ("UNVERIFIED", "no status yet"))
    cnt = collections.Counter(status(r[0])[0] for r in asks)
    gate = [r for r in asks if status(r[0])[0] not in PASS]
    G = ["## Gate list: every row that is not DONE or SUPERSEDED\n",
         "| ID | When | ay's words | Applies to | Status | Where it stands |\n|---|---|---|---|---|---|"]
    for i, t, where, words, applies in gate:
        s, p = status(i); G.append(f"| {i} | {t} | {esc(words)} | {esc(applies)} | **{s}** | {esc(p)} |")
    if cmd == "gate":
        print("\n".join(G)); print(f"\n{len(gate)} of {len(asks)} rows block the gate")
        if bad: print(f"{len(bad)} lines of raw-asks.md do not parse (WARN lines above): the gate is BLOCKED until each is fixed or made a # comment")
        sys.exit(1 if gate or bad else 0)
    title = open(os.path.join(W, "TITLE")).read().strip() if os.path.exists(os.path.join(W, "TITLE")) else os.path.basename(V)
    H = [f"# ay master ledger: every ask about {title}\n",
         "**This ledger is the gate.** No draft goes to ay unless every row is DONE (draft time + a frame from the current render, opened) "
         "or SUPERSEDED (ay's later words quoted). New ay messages get rows the same day, in ay's exact words. Built by `ledger.py build`.\n",
         "## Counts\n", "| Status | Rows |\n|---|---|"] + [f"| {k} | {cnt[k]} |" for k in ORDER] + [f"| **Total asks** | **{len(asks)}** |\n"]
    F = ["## Full ledger (every ask, in the order ay sent them)\n"]
    for r in rows:
        if r[0] == "SEC":
            F += [f"\n### {r[1]}\n", "| ID | When | Where | ay's words | Applies to | Status | Proof / what superseded it |\n|---|---|---|---|---|---|---|"]; continue
        i, t, where, words, applies = r; s, p = status(i)
        F.append(f"| {i} | {t} | {esc(where)} | {esc(words)} | {esc(applies)} | {s} | {esc(p)} |")
    mid = open(os.path.join(W, "mid.md")).read() if os.path.exists(os.path.join(W, "mid.md")) else ""
    out = os.path.join(V, "AY-MASTER-LEDGER.md")
    open(out, "w").write("\n".join(H) + "\n" + mid + "\n".join(G) + "\n\n" + "\n".join(F) + "\n")
    print(out, dict(cnt), f"gate rows: {len(gate)}" + (f", unparsed lines: {len(bad)} (see WARN)" if bad else ""))

main()
