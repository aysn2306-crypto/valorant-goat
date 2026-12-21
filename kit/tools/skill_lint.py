#!/usr/bin/env python3
"""Check skills against the patterns of the top skill repos before they go in a batch.

Checks each SKILL.md (a folder, a zip, or a folder of zips):
  size   under 20,000 characters: after a compaction Claude Code re-attaches a skill cut at 20,000 characters,
         so anything later is lost (obra/superpowers tests/skill-size); WARN from 17,000
  lines  under 500 (anthropics skill-creator)
  front  name and description present, description under 1024 characters
  yaml   the front matter parses as YAML (an unquoted description with ": " in it does not; strict loaders and
         skill-creator's quick_validate.py reject it)
  when   the description says when to use it ("Use when", "Use for", "Load ...")
  rules  a "Live rules" pointer to rules/ (our own rule, 14 Dec)
  files  every scripts/... and references/... path the text names exists in the skill (or, for images, transcripts
         and audio, in /mnt/project-files/skills-private/<name>/, override with SKILLS_PRIVATE)
  cut    headings that start past the 20,000-character cut (they vanish after a compaction)
  evals  evals/trigger-evals.json present (skill-creator trigger evals); WARN only

Usage: skill_lint.py <skill dir | skill.zip | dir of zips> [...]   Exit 1 on any FAIL.
"""
import io, json, os, re, sys, zipfile

CUT, WARN_AT, MAX_LINES = 20000, 17000, 500


def load(path):
    """Yield (label, {relpath: text_or_None}) for each skill found."""
    if path.endswith(".zip"):
        z = zipfile.ZipFile(path)
        names = z.namelist()
        skill = [n for n in names if n.endswith("SKILL.md")]
        if not skill:
            return
        root = skill[0][: -len("SKILL.md")]
        files = {}
        for n in names:
            if n.startswith(root) and not n.endswith("/"):
                rel = n[len(root):]
                files[rel] = z.read(n).decode("utf-8", "ignore") if rel == "SKILL.md" or rel.endswith(".json") else None
        yield os.path.basename(path), files
    elif os.path.isfile(os.path.join(path, "SKILL.md")):
        files = {}
        for r, _, fs in os.walk(path):
            for f in fs:
                rel = os.path.relpath(os.path.join(r, f), path)
                files[rel] = open(os.path.join(r, f), errors="ignore").read() if rel == "SKILL.md" or rel.endswith(".json") else None
        yield os.path.basename(os.path.normpath(path)), files
    elif os.path.isdir(path):
        for n in sorted(os.listdir(path)):
            p = os.path.join(path, n)
            if n.endswith(".zip") or os.path.isdir(p):
                yield from load(p)


def check(label, files):
    out = []
    t = files.get("SKILL.md") or ""
    n = len(t)
    out.append(("FAIL" if n >= CUT else "WARN" if n >= WARN_AT else "ok", "size", f"{n} chars"))
    lines = t.count("\n") + 1
    out.append(("FAIL" if lines >= MAX_LINES else "ok", "lines", str(lines)))
    fm = re.match(r"^---\n(.*?)\n---", t, re.S)
    name = re.search(r"^name:\s*(.+)$", fm.group(1), re.M) if fm else None
    desc = re.search(r"^description:\s*(.+)$", fm.group(1), re.M) if fm else None
    d = desc.group(1).strip().strip('"') if desc else ""
    out.append(("ok" if name and d and len(d) <= 1024 else "FAIL", "front", f"description {len(d)} chars"))
    try:
        import yaml
        try:
            yaml.safe_load(fm.group(1) if fm else "")
            out.append(("ok", "yaml", "front matter parses"))
        except yaml.YAMLError as e:
            out.append(("FAIL", "yaml", "front matter is not valid YAML (quote the description): " + str(e).splitlines()[0]))
    except ImportError:
        out.append(("WARN", "yaml", "PyYAML not installed, front matter not parsed"))
    out.append(("ok" if re.search(r"\b(use (it )?(when|for|whenever|with|before|at)|load (it )?(first|at|with|when|for))\b", d, re.I) else "WARN",
                "when", "description says when to use it" if d else "no description"))
    out.append(("ok" if "rules/" in t else "WARN", "rules", "Live rules pointer" if "rules/" in t else "no pointer to rules/"))
    # "<skill>/scripts/x.py" means this skill's own folder: a missing one FAILs. A bare path may belong to another
    # skill ("ay-draft-fix-gate's references/X.md"), so a missing one only WARNs.
    own = set(re.findall(r"<skill>/((?:scripts|references)/[\w./-]+\.\w+)", t))
    other = set(re.findall(r"(?<!<skill>/)\b((?:scripts|references)/[\w./-]+\.\w+)", t)) - own
    # Images, transcripts and audio never go in the public repo: they live in the shared folder's
    # skills-private/<name>/ at the same relative paths (rules/ALL.md, 20 Dec). Found there = present.
    priv_root = os.path.join(os.environ.get("SKILLS_PRIVATE", "/mnt/project-files/skills-private"), label.replace(".zip", ""))
    in_priv = lambda p: os.path.exists(os.path.join(priv_root, p))
    is_priv = lambda p: p.startswith(("references/images/", "references/transcripts/")) or p.endswith(".mp3")
    miss_own = sorted(p for p in own if p not in files and not in_priv(p))
    miss_other = sorted(p for p in other if p not in files and not in_priv(p))
    hard = [p for p in miss_own if not is_priv(p)]
    out.append(("FAIL" if hard else "WARN" if miss_own else "ok", "files",
                "missing: " + ", ".join(miss_own) + ("" if hard else f" (private files: expected in {priv_root})") if miss_own
                else f"{len(own)} own paths, all present"))
    if miss_other:
        out.append(("WARN", "files", "not in this skill (fine if another skill's): " + ", ".join(miss_other)))
    late = [m.group(0).strip() for m in re.finditer(r"^#{1,3} .+$", t, re.M) if m.start() >= CUT]
    out.append(("FAIL" if late else "ok", "cut", "past the cut: " + "; ".join(late) if late else "nothing past the cut"))
    ev = files.get("evals/trigger-evals.json")
    if ev is None:
        out.append(("WARN", "evals", "no evals/trigger-evals.json"))
    else:
        try:
            q = json.loads(ev)
            pos = sum(1 for x in q if x.get("should_trigger"))
            out.append(("ok" if pos and len(q) - pos else "WARN", "evals", f"{pos} should, {len(q) - pos} should-not"))
        except Exception as e:
            out.append(("FAIL", "evals", f"bad JSON: {e}"))
    return out


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    bad = 0
    for p in argv:
        for label, files in load(p):
            res = check(label, files)
            worst = "FAIL" if any(r[0] == "FAIL" for r in res) else "WARN" if any(r[0] == "WARN" for r in res) else "ok"
            bad += worst == "FAIL"
            print(f"{worst:4} {label}")
            for s, k, m in res:
                if s != "ok":
                    print(f"     {s:4} {k:5} {m}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
