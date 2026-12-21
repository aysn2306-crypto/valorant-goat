#!/usr/bin/env python3
"""Will Remotion play two different files as one? Run on a timeline before the render.

    python3 src_collisions.py timeline.json [--base http://localhost:3000/public/]

Remotion names each downloaded asset by a 32-bit hash of its URL. Two files whose URLs hash the same are played from ONE
download, so a line plays another line's audio with no error. Short ids next to each other are the risk: "BRn.mp3" and
"C3n.mp3" collide, because "BR" and "C3" hash the same (this put the wrong voice under a line in three drafts).
Fix: rename one of the files (a longer, different name). Then prove the render with voice_present.py.
Exit 1 on a collision. Checked against Remotion 4.0.x; standard library only."""
import argparse, collections, json, sys
from urllib.parse import quote, urlparse
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('timeline'); ap.add_argument('--base', default='http://localhost:3000/public/')
a = ap.parse_args(); T = json.load(open(a.timeline))
def h(s):
    x = 0
    for c in s: x = (x * 31 + ord(c)) & 0xFFFFFFFF
    return x
srcs = set()
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('src', 'vo') and isinstance(v, str) and '.' in v: srcs.add(v)
            else: walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(T)
by_url = collections.defaultdict(set); by_src = collections.defaultdict(set)
for s in srcs:
    u = a.base + quote(s); p = urlparse(u)
    by_url[h(u + p.path + (('?' + p.query) if p.query else ''))].add(s); by_src[h(u)].add(s)
bad = {tuple(sorted(v)) for v in list(by_url.values()) + list(by_src.values()) if len(v) > 1}
for v in sorted(bad): print('COLLISION:', ', '.join(v))
print(f'{len(srcs)} files checked, {len(bad)} collisions'); sys.exit(1 if bad else 0)
