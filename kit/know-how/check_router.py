#!/usr/bin/env python3
"""Check KNOW-HOW.md and a thread's proof line.

  python3 -I /mnt/project-files/know-how/check_router.py
      -> every path on KNOW-HOW.md that no longer exists (keep the router true)
  python3 -I /mnt/project-files/know-how/check_router.py --row script --proof "Files opened: a (12 B, full) ; b ..."
      -> which of the row's Must-open files are missing from the proof line, and byte counts that don't match
  python3 -I /mnt/project-files/know-how/check_router.py --row graph --list
      -> the row's Must-open files with their current sizes
  --root <folder>: the shared folder to check (default: the folder above this script when it holds KNOW-HOW.md,
      else /mnt/project-files). SETUP-CHECK.md is not required (setup_check.py writes it after this check).
"""
import argparse, os, re, sys

_here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = _here if os.path.isfile(os.path.join(_here, "KNOW-HOW.md")) else "/mnt/project-files"
if "--root" in sys.argv:
    ROOT = os.path.abspath(sys.argv[sys.argv.index("--root") + 1])
ROUTER = os.path.join(ROOT, "KNOW-HOW.md")
OPTIONAL = {"SETUP-CHECK.md"}
SKIP_PREFIX = ("python", "uv ", "stat ", "Row:", "Files opened", "projects/", "tools/")


def paths_in(text):
    out = []
    for m in re.findall(r"`([^`]+)`", text):
        m = m.strip()
        if "<" in m or m.startswith(SKIP_PREFIX):
            continue
        if "/" in m or m.endswith(".md"):
            out.append(m)
    return out


def load():
    text = open(ROUTER, encoding="utf-8").read()
    rows, cur, notes, script = {}, None, [], []
    # a bullet that wraps onto indented lines is one item: join the continuation lines onto it
    joined = []
    for line in text.splitlines():
        if joined and line.startswith("  ") and not line.lstrip().startswith(("-", "#")) and joined[-1].startswith("- "):
            joined[-1] += " " + line.strip()
        else:
            joined.append(line)
    for line in joined:
        h = re.match(r"### (\S+)", line)
        if h:
            cur = h.group(1)
            rows[cur] = {"must": [], "notes": False, "script": False}
            continue
        if line.startswith("- ay's notes"):
            notes = paths_in(line)
        if line.startswith("- Plan:"):
            script = [p for p in paths_in(line) if p.endswith("SCRIPT-DRAFT9.md")]
        if cur and line.startswith("- Must open:"):
            rows[cur]["must"] = paths_in(line)
            rows[cur]["notes"] = "ay-notes" in line
            rows[cur]["script"] = "current script" in line
    for r in rows.values():
        if r["notes"]:
            r["must"] += notes
        if r["script"]:
            r["must"] += script
    return text, rows


def size(p):
    full = os.path.join(ROOT, p)
    return os.path.getsize(full) if os.path.isfile(full) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--row")
    ap.add_argument("--proof")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--root", help="shared folder to check (see the top of this file)")
    a = ap.parse_args()
    text, rows = load()

    if not a.row:
        missing = [p for p in dict.fromkeys(paths_in(text)) if p not in OPTIONAL and not os.path.exists(os.path.join(ROOT, p))]
        print(f"KNOW-HOW.md ({ROUTER}): {len(text.encode())} bytes, {len(rows)} rows")
        print("missing paths:" if missing else "all paths exist")
        for p in missing:
            print("  MISSING", p)
        return 1 if missing else 0

    if a.row not in rows:
        print("no such row; rows:", ", ".join(rows))
        return 2
    must = list(dict.fromkeys(rows[a.row]["must"]))
    if a.list or not a.proof:
        for p in must:
            s = size(p)
            print(f"{s if s is not None else 'dir/missing':>12}  {p}")
        return 0

    proof = a.proof.split("Files opened:", 1)[-1].split("|", 1)[0]
    items = {}
    for part in proof.split(";"):
        part = part.strip()
        if not part:
            continue
        m = re.match(r"(.+?)\s*\((\d[\d,]*)\s*B", part)
        path = (m.group(1) if m else part.split(" (")[0]).strip().strip("`")
        path = path.replace(ROOT + "/", "")
        items[path] = int(m.group(2).replace(",", "")) if m else None
    bad = 0
    for p in must:
        if p.endswith("/"):
            hit = any(k.startswith(p) for k in items)
        else:
            hit = p in items
        if not hit:
            print("NOT OPENED", p); bad += 1
    for p, b in items.items():
        s = size(p)
        if s is None and not os.path.isdir(os.path.join(ROOT, p)):
            print("NO SUCH FILE", p); bad += 1
        elif b is not None and s is not None and b != s:
            print(f"BYTES DIFFER {p}: proof {b}, now {s} (changed since, or not really opened)")
    print("PASS" if not bad else f"FAIL ({bad})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
