#!/usr/bin/env python3
"""Build one GPT-6.3 Astra pack for ay to drag into ChatGPT, the last resort (gpt-tandem, section 5).

    python3 make_pack.py <out folder> <prompt.txt> <file> [<file> ...] [--max-mb 50]

Copies the files into <out folder> as 01-<name>, 02-<name>, ... in the order given, copies the prompt as PROMPT.txt
(its text must list the files by their new numbered names: the script appends the list if the prompt lacks it), and
writes <out folder>-MANIFEST.txt BESIDE the pack (number, name, size, md5), so the pack folder holds only what ay
drags in. Refuses more than 20 files (ay drags them in one go) and warns on any
file over --max-mb. Build the pack in the shared folder, then copy it to ay's PC with device_commit_files into
%USERPROFILE%\\Documents\\astra-inbox\\<job>\\ .
"""
import hashlib, os, re, shutil, sys

def main(argv):
    max_mb = 50.0
    if "--max-mb" in argv:
        i = argv.index("--max-mb"); max_mb = float(argv[i + 1]); del argv[i:i + 2]
    if len(argv) < 3:
        sys.exit(__doc__)
    out, prompt, files = argv[0], argv[1], argv[2:]
    if len(files) > 20:
        sys.exit(f"make_pack: {len(files)} files; a pack holds at most 20. Split it into two jobs.")
    missing = [f for f in files if not os.path.isfile(f)]
    if missing:
        sys.exit("make_pack: missing files: " + ", ".join(missing))
    os.makedirs(out, exist_ok=True)
    if any(n != "PROMPT.txt" and not n.startswith(".") for n in os.listdir(out)):
        sys.exit(f"make_pack: {out} is not empty; use a new job folder")
    rows, names = [], []
    for k, f in enumerate(files, 1):
        base = re.sub(r"[^\w.\-]+", "-", os.path.basename(f)).strip("-")
        name = f"{k:02d}-{base}"
        dst = os.path.join(out, name)
        shutil.copyfile(f, dst)
        mb = os.path.getsize(dst) / 1e6
        md5 = hashlib.md5(open(dst, "rb").read()).hexdigest()
        rows.append(f"{k:02d}\t{name}\t{mb:.1f} MB\t{md5}")
        names.append(name)
        if mb > max_mb:
            print(f"WARNING: {name} is {mb:.1f} MB (over {max_mb} MB): ChatGPT may refuse it; cut it shorter", file=sys.stderr)
    text = open(prompt, encoding="utf-8").read().rstrip() + "\n"
    if not all(n in text for n in names):
        text += "\nFiles attached (in this order):\n" + "\n".join(f"- {n}" for n in names) + "\n"
    open(os.path.join(out, "PROMPT.txt"), "w", encoding="utf-8").write(text)
    man = os.path.normpath(out) + "-MANIFEST.txt"
    open(man, "w", encoding="utf-8").write("\n".join(rows) + "\n")
    print(f"pack ready: {out} ({len(files)} files + PROMPT.txt); manifest {man}")

if __name__ == "__main__":
    main(sys.argv[1:])
