#!/usr/bin/env python3
"""Which recording fits the picture best? Runs in hear-video's environment (its setup.sh first).

  /tmp/hear-venv/bin/python -I rank.py "a single page of paper being turned" a.wav b.wav c.wav

Prints the best match first, what each sounds like with no hint, and whether it reads as a real recording. A hint for the
short list, not a verdict: the finished mix is still heard by GPT or a person."""
import os, sys
os.environ.setdefault("EARSHOT_HOME", "/tmp/hear-models")
try:
    from earshot import api
except ImportError:
    sys.exit("run it with /tmp/hear-venv/bin/python -I (hear-video/scripts/setup.sh builds that)")
if len(sys.argv) < 3:
    sys.exit(__doc__)
rows = []
for f in sys.argv[2:]:
    try:
        m = api.match(f, sys.argv[1])
        r = api.realness(f)
        near = [c["term"] if isinstance(c, dict) else str(c) for c in m["closest_vocab"][:3]]
        rows.append((m["z"], f, m["verdict"], near, r.get("verdict") if isinstance(r, dict) else str(r)[:40]))
    except Exception as e:
        print("could not read", f, repr(e)[:120])
for z, f, v, near, real in sorted(rows, reverse=True):
    print(f"{z:5.2f}  {os.path.basename(f):50s} {v} | sounds like: {', '.join(near)} | {real}")
