"""First pass of the 26 Nov cut list: find each sheet line's latest clean read in the takes.

python automap.py sheet_ids.md A=blocks_a.json B=blocks_b.json ...  (takes in recording order)

Writes blocks_clean.json (keys A0, A1, ... like 25 Nov), automap.json (line -> keys + score) and automap.txt (report).
A read is a run of whole blocks; the line's text is matched against each run, keeping every run that scores well, and
the lines are then placed in order from the last one back, each taking its latest good run that ends before the next
line starts (so a restart loses to the read after it). Low scores are flagged for a hand check.
"""
import json, re, sys, difflib

SHEET = sys.argv[1]
TAKES = [a.split("=", 1) for a in sys.argv[2:]]

def toks(s):
    s = s.lower().replace(",", "").replace("%", " percent").replace("-", " ")
    s = re.sub(r"[^a-z0-9' ]", " ", s)
    return [w.strip("'") for w in s.split() if w.strip("'")]

lines = []
for m in re.finditer(r"^(\d+[a-z]?)\.\s+(.*)$", open(SHEET, encoding="utf-8").read(), re.M):
    lines.append(dict(id=m.group(1), text=re.sub(r"\*\(.*?\)\*", "", m.group(2)).strip()))

blocks, order = {}, []  # order: global list of keys in recording order
for L, path in TAKES:
    for i, b in enumerate(json.load(open(path, encoding="utf-8"))):
        k = f"{L}{i}"; blocks[k] = b; order.append(k)
json.dump(blocks, open("blocks_clean.json", "w"), indent=1, ensure_ascii=False)
btok = [toks(blocks[k]["text"]) for k in order]

def score(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()

cands = {}
for ln in lines:
    lt = toks(ln["text"]); n = len(lt); sl = set(lt); out = []
    for i in range(len(order)):
        if not btok[i] or not (set(btok[i]) & sl): continue
        acc = []
        for j in range(i, min(len(order), i + 40)):
            if order[j][0] != order[i][0]: break  # a read never spans two takes
            acc = acc + btok[j]
            if len(acc) > 1.35 * n + 3: break
            if len(acc) < 0.6 * n: continue
            s = score(lt, acc)
            if s >= 0.55: out.append((s, i, j))
    # keep, for each start, only its best end
    best = {}
    for s, i, j in out:
        if s > best.get(i, (0,))[0]: best[i] = (s, i, j)
    cands[ln["id"]] = sorted(best.values(), key=lambda c: c[1])

# place from the last line back
res, limit = {}, len(order)
for ln in reversed(lines):
    cs = [c for c in cands[ln["id"]] if c[2] < limit]
    if not cs: res[ln["id"]] = None; continue
    top = max(c[0] for c in cs)
    good = [c for c in cs if c[0] >= max(0.7, top - 0.08)] or [max(cs)]
    s, i, j = good[-1]  # latest good read
    res[ln["id"]] = dict(keys=order[i:j + 1], score=round(s, 3)); limit = i

# refine: inside the room between the previous and next line, toggle blocks in or out while the match improves
# (drops a restart or a cough inside a line, picks up a tail the run missed)
ids = [ln["id"] for ln in lines]; pos = {k: n for n, k in enumerate(order)}
for li, ln in enumerate(lines):
    r = res[ln["id"]]
    if not r: continue
    lt = toks(ln["text"]); i, j = pos[r["keys"][0]], pos[r["keys"][-1]]
    lo = max([pos[res[x]["keys"][-1]] + 1 for x in ids[:li] if res.get(x)] or [0])
    hi = min([pos[res[x]["keys"][0]] - 1 for x in ids[li + 1:] if res.get(x)] or [len(order) - 1])
    room = [n for n in range(max(lo, i - 3), min(hi, j + 4) + 1) if order[n][0] == order[i][0]]
    sel = set(range(i, j + 1)); cur = score(lt, sum((btok[n] for n in sorted(sel)), []))
    while True:
        best = (cur, None)
        for n in room:
            t = sel ^ {n}
            if not t: continue
            v = score(lt, sum((btok[m] for m in sorted(t)), []))
            if v > best[0] + 0.004: best = (v, n)
        if best[1] is None: break
        sel ^= {best[1]}; cur = best[0]
    r["keys"] = [order[n] for n in sorted(sel)]; r["score"] = round(cur, 3)

json.dump(res, open("automap.json", "w"), indent=1)
with open("automap.txt", "w") as f:
    for ln in lines:
        r = res[ln["id"]]
        if not r: f.write(f"{ln['id']:5} MISSING  {ln['text']}\n"); continue
        flag = "  " if r["score"] >= 0.85 else "??"
        said = " | ".join(blocks[k]["text"] for k in r["keys"])
        f.write(f"{ln['id']:5} {flag} {r['score']:.2f} {' '.join(r['keys'])}\n      SHEET {ln['text']}\n      SAID  {said}\n")
print(open("automap.txt").read())
