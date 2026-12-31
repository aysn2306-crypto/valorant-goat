#!/usr/bin/env python3
"""Which study notes does nothing lead to? A study that no list names is never opened again.

  python3 kit/tools/unused_studies.py --lists KNOW-HOW.md STATE.md --in video-research refs [--shared /mnt/project-files]

--lists  the files a thread opens at the start of a job (paths in the shared folder, or anywhere on disk)
--in     folders in the shared folder that hold studies; every .md in them has to be named in a list, itself or a folder it lies in (written with / at the end)
INDEX.md is no list: it names everything, and nobody reads it through. Fix a hit with one line under the job that would use it, or archive the note.
Exit 1 = notes that nothing leads to.
"""
import argparse
import os
import re
import sys

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--lists", nargs="+", required=True)
ap.add_argument("--in", dest="places", nargs="+", required=True)
ap.add_argument("--shared", default="/mnt/project-files")
ap.add_argument("--depth", type=int, default=5, help="how many folders deep to look (the shared folder is slow)")
a = ap.parse_args()

text = ""
for name in a.lists:
    path = name if os.path.exists(name) else os.path.join(a.shared, name)
    if not os.path.exists(path):
        sys.exit(f"no such list: {name}")
    text += open(path, encoding="utf-8").read() + "\n"
# lists may write the shared folder in full or as one capital letter (P/refs/...)
paths = {re.sub(r"^[A-Z]/", "", p.removeprefix(a.shared.rstrip("/") + "/")) for p in re.findall(r"[\w./-]+/[\w./-]*", text)}
# a folder with one level (refs/) is a whole place, so it leads nowhere
folders = tuple(p for p in paths if p.endswith("/") and p.count("/") > 1)

found, lost = 0, []
for place in a.places:
    root = os.path.join(a.shared, place.strip("/"))
    if not os.path.isdir(root):
        sys.exit(f"no such folder: {place}")
    for base, dirs, files in os.walk(root + "/"):
        rel = os.path.relpath(base, a.shared)
        dirs[:] = [] if rel.count("/") >= a.depth - 1 else [d for d in dirs if not re.match(r"old|archive|node_modules|frames|\.", d, re.I)]
        for f in sorted(files):
            if f.lower().endswith(".md"):
                found += 1
                note = f"{rel}/{f}"
                if note not in paths and not note.startswith(folders):
                    lost.append(note)
print(f"{found} notes, {len(lost)} that nothing leads to", *lost, sep="\n")
sys.exit(bool(lost))
