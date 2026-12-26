#!/usr/bin/env python3
"""Keep the private GPT library (repo gpt-library) tidy. Run from anywhere; pass the clone's path.

  gpt_library.py index <clone>             write FILES.md: every file, size, length of media, and its note
  gpt_library.py note <clone> <path> TEXT  set the one line note of a file (then run index)
  gpt_library.py job <clone> <slug>        make jobs/<date>-<slug>/ASK.md from the template
  gpt_library.py check <clone>             exit 1 on a file GPT can't use: too big, no note, or not in FILES.md
"""
import datetime, json, pathlib, subprocess, sys

MAX_MB = 20  # the biggest file proven to arrive whole is in the skill; keep parts well under this
MEDIA = {".mp4", ".mp3", ".wav", ".m4a", ".webm"}
ASK = """# {slug}
Asked {day}. Read `START-HERE.md` and `taste/AY-TASTE.md` first.

## What we need

## ay's own words about it

## Open these files (in this order)
| File | What it is | Reference or ours |
|---|---|---|

## Questions
1. What does the reference do? Times, and what makes it work.
2. Where does ours fall short of it? Time, problem, which rule or reference, the fix.

## Answer
Start with the `Opened:` line. At most 25 points, most important first. Leave out: anything ay has turned down (`taste/AY-TASTE.md`).
"""


def files(root):
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if p.is_file() and rel.parts[0] not in {".git", "notes.json", "FILES.md"}:
            yield p, rel.as_posix()


def length(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout.strip()
    sec = round(float(out)) if out else 0
    return f"{sec // 60}:{sec % 60:02d}"


def notes(root):
    f = root / "notes.json"
    return json.loads(f.read_text()) if f.exists() else {}


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd, root = sys.argv[1], pathlib.Path(sys.argv[2])
    if not root.is_dir():
        sys.exit(f"no such folder: {root}")
    n = notes(root)
    if cmd == "note":
        if not (root / sys.argv[3]).is_file():
            sys.exit(f"no such file: {sys.argv[3]}")
        n[sys.argv[3]] = " ".join(sys.argv[4:])
        (root / "notes.json").write_text(json.dumps(n, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    elif cmd == "index":
        rows = ["# Every file in the library", "Made by `gpt_library.py index`. Length is for sound and video.", "",
                "| File | MB | Length | What it is |", "|---|---|---|---|"]
        for p, rel in files(root):
            rows.append(f"| `{rel}` | {p.stat().st_size / 1e6:.2f} | {length(p) if p.suffix in MEDIA else ''} | {n.get(rel, '')} |")
        (root / "FILES.md").write_text("\n".join(rows) + "\n")
        print(len(rows) - 5, "files")
    elif cmd == "job":
        day = datetime.date.today().isoformat()
        d = root / "jobs" / f"{day}-{sys.argv[3]}"
        d.mkdir(parents=True)
        (d / "ASK.md").write_text(ASK.format(slug=sys.argv[3], day=day))
        print(d / "ASK.md")
    elif cmd == "check":
        listed = (root / "FILES.md").read_text() if (root / "FILES.md").exists() else ""
        bad = []
        for p, rel in files(root):
            if p.stat().st_size > MAX_MB * 1e6:
                bad.append(f"over {MAX_MB} MB, cut it in parts: {rel}")
            if f"`{rel}`" not in listed:
                bad.append(f"not in FILES.md, run index: {rel}")
            if p.suffix != ".md" and not n.get(rel):
                bad.append(f"no note: {rel}")
        print("\n".join(bad) or "ok")
        sys.exit(bool(bad))
    else:
        sys.exit(__doc__)


main()
