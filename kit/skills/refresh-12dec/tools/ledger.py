#!/usr/bin/env python3
"""Ledger gate for ANY video (generalised from psych-video/ledger-work/build_ledger.py, 12 Dec 2026).

    python3 ledger.py init  <video folder> "<video title>"   # makes <video>/ledger-work/ with raw-asks.md + an empty status file
    python3 ledger.py build <video folder>                     # writes <video>/AY-MASTER-LEDGER.md (head + gate list + full ledger)
    python3 ledger.py gate  <video folder>                     # prints the gate list only; exit 1 if any row blocks

raw-asks.md rows: `ID | UTC time | msg id tail | where | "ay's exact words" | applies to` under `## <section>` headings.
IDs are one capital letter + 3 digits (A001, T518...). Status files: `ledger-work/status-<n>-<draft>.tsv`, lines
`ID<TAB>STATUS<TAB>proof`; later files (by name) win. STATUS is one of DONE, SUPERSEDED, AWAITING AY, PARTLY, NOT DONE,
UNVERIFIED. Only DONE (draft time + a frame you opened) and SUPERSEDED (ay's later quote) pass. A row with no status
counts as UNVERIFIED. Optional hand-written `ledger-work/mid.md` (repeated asks, conflicts) goes between head and gate.
"""
import re, glob, collections, os, sys
PASS = ("DONE", "SUPERSEDED")
ORDER = ["DONE", "SUPERSEDED", "AWAITING AY", "PARTLY", "NOT DONE", "UNVERIFIED"]

def load(W):
    st = {}
    for f in sorted(glob.glob(os.path.join(W, "status-*.tsv"))):
        for line in open(f, encoding="utf-8"):
            line = line.rstrip("\n")
            if not line or line.startswith("#"): continue
            i, s, p = (line.split("\t", 2) + ["", ""])[:3]; st[i.strip()] = (s.strip(), p)
    rows = []
    for line in open(os.path.join(W, "raw-asks.md"), encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("## "): rows.append(("SEC", line[3:])); continue
        if not re.match(r"^[A-Z]\d{3} \| ", line): continue
        parts = line.split(" | ")
        i, t, mid, where = parts[:4]; applies = parts[-1]; words = " | ".join(parts[4:-1])
        rows.append((i, t, where, words, applies))
    return st, rows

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
                               "# Format: ID | UTC time | msg id (tail) | where | ay's exact words | applies to\n\n## Project chat\n")
        open(os.path.join(W, "status-0-start.tsv"), "a").close()
        open(os.path.join(W, "TITLE"), "w").write(title + "\n")
        print("made", W); return
    st, rows = load(W)
    asks = [r for r in rows if r[0] != "SEC"]
    status = lambda i: st.get(i, ("UNVERIFIED", "no status yet"))
    cnt = collections.Counter(status(r[0])[0] for r in asks)
    gate = [r for r in asks if status(r[0])[0] not in PASS]
    G = ["## Gate list: every row that is not DONE or SUPERSEDED\n",
         "| ID | When | ay's words | Applies to | Status | Where it stands |\n|---|---|---|---|---|---|"]
    for i, t, where, words, applies in gate:
        s, p = status(i); G.append(f"| {i} | {t} | {esc(words)} | {esc(applies)} | **{s}** | {esc(p)} |")
    if cmd == "gate":
        print("\n".join(G)); print(f"\n{len(gate)} of {len(asks)} rows block the gate"); sys.exit(1 if gate else 0)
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
    print(out, dict(cnt), f"gate rows: {len(gate)}")

main()
