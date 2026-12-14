#!/usr/bin/env python3
"""setup_check.py: is this cloud thread ready to work on a video? Writes <dst>/SETUP-CHECK.md and prints it.

    python3 kit/setup_check.py [--dst /mnt/project-files] [--skills-root /root/.claude/skills/synced] [--no-net]
  --skills-root takes the synced layout (<root>/<any>/<name>/SKILL.md) or a plain folder of unzipped skills
  (<root>/<name>/SKILL.md), for example the pack's skills-batch/unzipped/.

Run it from the repo root after kit/bootstrap.sh. Every line is PASS, WARN or FAIL:
  a. account skills present (synced copies), with each one's date. Each saved SKILL.md is compared with the pack's
     copy in <dst>/handoff/skills-batch/<name>.SKILL.md (bootstrap.sh --pack writes it): identical = PASS,
     different = FAIL (an old version is saved: upload <name>.zip from the pack), not saved = FAIL. Without the
     pack's copy it falls back to WARN when the skill talks about Gemini outside a ban line
  b. every kit tool is in <dst> at its kit path; .py files compile, .sh pass bash -n, .js/.mjs pass node --check,
     and --help runs for argparse tools whose imports are installed and light
  c. Python modules the checkers need (WARN with the exact pip line; bootstrap.sh --install-deps installs them),
     ffmpeg, ffprobe, node
  d. key NAMES in the environment (values are never printed)
  e. hosts reachable through the proxy (5 s, a plain request; any HTTP answer counts as reachable). The hosts our
     tools need FAIL when refused; the data hosts a gear or any-topic video needs (rtings, techpowerup, eloshapes,
     hltv, reddit) only WARN, with the fix
  f. the shared folder: free space, files at the top level, a test file written, re-read after 10 s, deleted
  g. starter files at <dst>, including the pack's text files in <dst>/handoff/ (WARN when missing: they come from the
     private pack)
  i. paths: every shared-folder path named in <dst>/KNOW-HOW.md exists in <dst> (FAIL otherwise),
     know-how/check_router.py --root <dst> exits 0 (FAIL otherwise), every folder REFS-MANIFEST.md names for a
     reference zip exists, and every zip it lists is in handoff/refs/UNPACKED.txt with its md5 (FAIL: not unpacked)
  j. Gemini: every text file in <dst> (md, txt, csv, tsv, json) is scanned for "Gemini" outside a ban line; WARN
     with the list (ay banned Gemini: no thread may use, suggest or mention it)
  h. a summary line
What it does NOT do: it never runs check.py, ledger.py, qa_gate.py or the renderer on real input. Tools with argparse
and light imports run --help; every other .py only compiles. The bootstrap skill's smoke tests run the real thing.
k. live rules: rules/ALL.md and rules/<skill>.md readable from origin/main (or raw.githubusercontent.com), and which
   saved skills still lack their "Live rules" section.
Exit code 1 when anything FAILs.
"""
import argparse, ast, datetime, glob, importlib.util, os, py_compile, re, shutil, subprocess, sys, tempfile, time, urllib.request

KIT = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
ap.add_argument("--dst", default="/mnt/project-files")
ap.add_argument("--skills-root", default="/root/.claude/skills/synced")
ap.add_argument("--no-net", action="store_true", help="skip the host checks")
ap.add_argument("--out", default=None, help="report path (default <dst>/SETUP-CHECK.md)")
A = ap.parse_args()
DST = os.path.abspath(A.dst)

SKILLS = ("ay-project-workflow ay-video-rules ay-draft-fix-gate ay-voiceover stats-graph-build stats-video-sound goat-script "
          "video-council video-reference-study gameplay-clip-editing expert-video-study ai-motion-shot-prompts overnight-run "
          "video-project-bootstrap new-video-kickoff stats-data-sources gpt-tandem ay-video-packaging reference-video-frame-study").split()
MODULES = [("cv2", "opencv-python-headless"), ("numpy", "numpy"), ("PIL", "pillow"), ("rapidocr_onnxruntime", "rapidocr-onnxruntime")]
OCR_LINE = "pip install rapidocr-onnxruntime opencv-python-headless"
KEYS = ["ELEVENLABS_API_KEY"]
HOSTS = {"huggingface.co": "/", "api.elevenlabs.io": "/", "www.vlr.gg": "/", "lol.fandom.com": "/api.php?action=query&meta=siteinfo&format=json",
         "registry.npmjs.org": "/", "pypi.org": "/"}  # Leaguepedia: the API path the tools use (its home page answers a Cloudflare challenge)
# data sites a gear or any-topic video needs: refused by this environment's proxy on 13 Dec (WARN, not FAIL)
DATA_HOSTS = {"rtings.com": "/", "www.techpowerup.com": "/", "eloshapes.com": "/", "www.hltv.org": "/", "www.reddit.com": "/",
              "pricespy.co.uk": "/", "uk.pcpartpicker.com": "/"}  # UK prices: both refused 13 Dec (stats-data-sources)
DATA_FIX = "ask ay to allow it (Project settings > Environment, QUESTIONS.md Q6), then start a NEW session; meanwhile read the page as text through the built-in browser on ay's PC"
STARTER = ["RULES.md", "KNOW-HOW.md", "INDEX.md", "STATE.md", "QUESTIONS.md", "PC-FILES.md", "BACKLOG.md",
           "quality-bar/REF-REGISTRY.csv", "quality-bar/QA-GATE.md", "video-research/VOICE-GUIDE.md",
           "templates/HANDOFF.md", "templates/BRIEF-TEMPLATE.md", "templates/AY-IDEAS-AUDIT.md", "templates/LOCKED-VISUALS.md",
           "handoff/START-HERE.md", "handoff/PROJECT-INSTRUCTIONS.txt", "handoff/memory/MEMORY.md", "handoff/refs/REFS-MANIFEST.md",
           "handoff/skills-batch/SKILL-BATCH.md"]
REPO_PATHS = ("tools/copy_lint", "tools/qc", "tools/youtube", "tools/voiceover")  # repo paths (uv run from the repo root)
PATH_RE = re.compile(r"(?<![\w/<.])((?:video-research|lol-second-goat|psych-video|valorant-goat-research|quality-bar|tools|skills|know-how|voice-setup|edit-engine|templates|refs|briefs|archive|handoff|research-12dec|research-13dec|tools-research)/[A-Za-z0-9_.\-/]+[A-Za-z0-9_\-/])")
HEAVY = {"torch", "open_clip", "transformers", "whisper", "faster_whisper", "pocketsphinx", "scenedetect", "onnxruntime",
         "rapidocr_onnxruntime", "demucs", "librosa", "scipy", "sklearn", "pandas", "matplotlib", "pyloudnorm"}
SKIP_DIRS = ("edit-engine/node_modules/", "edit-engine/out/", "edit-engine/render-cache/", "edit-engine/public/_local/", "edit-engine/demo/media/")

rows, counts = [], {"PASS": 0, "WARN": 0, "FAIL": 0}
def line(status, section, what, note=""):
    counts[status] += 1
    rows.append((section, status, what, note))
def run(cmd, timeout=30, cwd=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)
        return p.returncode, (p.stdout + p.stderr).strip()
    except subprocess.TimeoutExpired:
        return 124, "timed out"
    except FileNotFoundError as e:
        return 127, str(e)

# ---- a. account skills
BAN = re.compile(r"never (?:use|suggest|mention)[^.\n]*gemini|gemini[^.\n]*\b(?:is )?banned|ay banned[^.\n]*gemini|\bno gemini\b|"
                 r"(?:don't|do not|stop) us(?:e|ing) gemini|gemini[^.\n]{0,60}\b(?:removed|dropped|deleted|stripped)\b|"
                 r"\b(?:removed|dropped|deleted|stripped)\b[^.\n]{0,60}gemini", re.I)  # lines that ban it or record its removal
REFCOPY = os.path.join(DST, "handoff", "skills-batch")
def norm_skill(t):
    # claude.ai re-saves the frontmatter with its values in quotes (description: "..."), so the frontmatter is
    # compared unquoted: a skill ay uploaded is the same skill (Shaco re-check, 14 Dec: 5 false "old version" FAILs)
    lines = [l.rstrip() for l in t.replace("\r\n", "\n").split("\n")]
    if lines and lines[0] == "---":
        for i in range(1, len(lines)):
            if lines[i] == "---":
                break
            m = re.match(r'^([A-Za-z][\w-]*):\s*(["\'])(.*)\2$', lines[i])
            if m:
                v = m.group(3).replace('\\"', '"') if m.group(2) == '"' else m.group(3).replace("''", "'")
                lines[i] = f"{m.group(1)}: {v}"
    return "\n".join(lines).strip()
for name in SKILLS:
    # the synced layout (<root>/<any>/<name>/SKILL.md) or a plain folder of unzipped skills (<root>/<name>/SKILL.md)
    hits = sorted(glob.glob(os.path.join(A.skills_root, "*", name, "SKILL.md"))) or sorted(glob.glob(os.path.join(A.skills_root, name, "SKILL.md")))
    if not hits:
        line("FAIL", "a. skills", name, f"not saved (no {A.skills_root}/*/{name}/SKILL.md or {A.skills_root}/{name}/SKILL.md): upload {name}.zip from the pack's skills-batch/zips/ at https://claude.ai/customize/skills (\"+\")"); continue
    p = hits[-1]
    mt = datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M")
    ref = os.path.join(REFCOPY, f"{name}.SKILL.md")
    saved = open(p, encoding="utf-8", errors="replace").read()
    if os.path.isfile(ref):
        if norm_skill(saved) == norm_skill(open(ref, encoding="utf-8", errors="replace").read()):
            line("PASS", "a. skills", name, f"{mt}; same as the pack's copy")
        else:
            line("FAIL", "a. skills", name, f"{mt}; old version saved: upload {name}.zip from the pack (Upload new version)")
        continue
    gem = [l for l in saved.splitlines() if "gemini" in l.lower() and not BAN.search(l)]
    if gem: line("WARN", "a. skills", name, f"{mt}; no pack copy to compare ({ref} missing); mentions Gemini outside a ban line ({len(gem)} line(s)): old version, upload the newest")
    else: line("WARN", "a. skills", name, f"{mt}; no pack copy to compare ({ref} missing: run bootstrap.sh --pack), so an old version cannot be told from the new one")

# ---- b. kit tools at dst
def kit_files():
    for r, ds, fs in os.walk(KIT):
        ds[:] = [d for d in ds if d != "__pycache__"]
        for f in fs:
            rel = os.path.relpath(os.path.join(r, f), KIT).replace(os.sep, "/")
            if rel in ("bootstrap.sh", "setup_check.py", "README.md") or rel.endswith(".pyc") or rel.startswith(SKIP_DIRS): continue
            yield rel
def imports_of(src):
    try: tree = ast.parse(src)
    except SyntaxError: return None
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import): mods |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level: mods.add(n.module.split(".")[0])
    return mods
std = set(getattr(sys, "stdlib_module_names", ()))
tmpc = tempfile.mkdtemp(prefix="setupcheck-")
help_ok = help_skip = 0
for rel in sorted(kit_files()):
    d = os.path.join(DST, rel)
    if not os.path.exists(d):
        line("FAIL", "b. tools", rel, "missing at dst: run kit/bootstrap.sh"); continue
    note, status = "present", "PASS"
    if rel.endswith(".py"):
        try:
            py_compile.compile(d, cfile=os.path.join(tmpc, "x.pyc"), doraise=True); note = "compiles"
        except py_compile.PyCompileError as e:
            line("FAIL", "b. tools", rel, "does not compile: " + str(e).splitlines()[-1][:120]); continue
        src = open(d, encoding="utf-8-sig", errors="replace").read()
        mods = imports_of(src) or set()
        third = {m for m in mods if m not in std}
        local = {os.path.splitext(f)[0] for f in os.listdir(os.path.dirname(d))}
        third -= local
        if "argparse" in mods and "parse_args" in src and not (third & HEAVY) and all(importlib.util.find_spec(m) for m in third):
            rc, out = run([sys.executable, "-I", d, "--help"], timeout=30, cwd=tmpc)
            if rc == 0: note += ", --help ok"; help_ok += 1
            else: status, note = "WARN", note + f", --help exit {rc}: {out.splitlines()[-1][:100] if out else ''}"
        else:
            help_skip += 1
    elif rel.endswith(".sh"):
        rc, out = run(["bash", "-n", d])
        if rc: line("FAIL", "b. tools", rel, "bash -n: " + out[:120]); continue
        note = "bash -n ok"
    elif rel.endswith((".mjs", ".js")):
        if shutil.which("node"):
            rc, out = run(["node", "--check", d])
            if rc: line("FAIL", "b. tools", rel, "node --check: " + out[:120]); continue
            note = "node --check ok"
    line(status, "b. tools", rel, note)
shutil.rmtree(tmpc, ignore_errors=True)
ee = os.path.join(DST, "edit-engine")
if os.path.isdir(ee):
    line("PASS" if os.path.isdir(os.path.join(ee, "node_modules")) else "WARN", "b. tools", "edit-engine/node_modules",
         "installed" if os.path.isdir(os.path.join(ee, "node_modules")) else "not installed: copy edit-engine to a work folder and run npm install there (keep node_modules off the shared folder)")

# ---- c. modules and programs
for mod, pip in MODULES:
    if importlib.util.find_spec(mod): line("PASS", "c. python", mod)
    else: line("WARN", "c. python", mod, f"missing: {OCR_LINE if mod in ('cv2', 'rapidocr_onnxruntime') else 'pip install ' + pip} (or bash kit/bootstrap.sh --install-deps); qa_gate and script-screen-check need it in every new container")
for prog in ("ffmpeg", "ffprobe", "node", "npm", "uv"):
    p = shutil.which(prog)
    if p:
        rc, out = run([p, "-version" if prog.startswith("ff") else "--version"], timeout=15)
        line("PASS", "c. programs", prog, (out.splitlines() or [""])[0][:80])
    else:
        line("WARN" if prog in ("uv", "npm") else "FAIL", "c. programs", prog, "not found")

# ---- d. key names (never values)
for k in KEYS:
    if os.environ.get(k): line("PASS", "d. keys", k, "set (value not shown)")
    else: line("WARN", "d. keys", k, "not set: add it as a cloud environment secret, never in a file")

# ---- e. hosts
if A.no_net:
    line("WARN", "e. hosts", "skipped", "--no-net")
else:
    ctx = None
    ca = os.path.expanduser("~/.ccr/ca-bundle.crt")
    if os.path.exists(ca):
        import ssl; ctx = ssl.create_default_context(cafile=ca)
    for h, pth in list(HOSTS.items()) + list(DATA_HOSTS.items()):
        data = h in DATA_HOSTS
        bad = "WARN" if data else "FAIL"
        fix = DATA_FIX if data else "allow the host in the cloud environment's network settings"
        sec = "e. hosts (data sites)" if data else "e. hosts"
        url = f"https://{h}{pth}"
        t = time.time()
        try:
            req = urllib.request.Request(url, method="GET", headers={"User-Agent": "setup-check/1.0"})
            with urllib.request.urlopen(req, timeout=5, context=ctx) as r: code = r.status
            line("PASS", sec, h, f"HTTP {code} in {time.time() - t:.1f} s")
        except urllib.error.HTTPError as e:
            if e.code in (403, 405, 407) and "proxy" in str(e.headers.get("Server", "") + str(e.reason)).lower():
                line(bad, sec, h, f"proxy refused (HTTP {e.code}): {fix}")
            elif e.headers.get("cf-mitigated") == "challenge":
                line("WARN", sec, h, f"reachable, but the home page answers a Cloudflare challenge (HTTP {e.code}); API paths may still work")
            else:
                line("PASS", sec, h, f"reachable (HTTP {e.code})")
        except Exception as e:
            why = "proxy refused the host (403)" if "403" in str(e) else f"not reachable ({str(e)[:80]})"
            line(bad, sec, h, f"{why}: {fix}")

# ---- f. shared folder
if os.path.isdir(DST):
    du = shutil.disk_usage(DST)
    free_gb = du.free / 1e9
    line("PASS" if free_gb > 20 else "WARN" if free_gb > 5 else "FAIL", "f. folder", "free space", f"{free_gb:.1f} GB free of {du.total / 1e9:.0f} GB")
    line("PASS", "f. folder", "top level", f"{len(os.listdir(DST))} entries in {DST}")
    probe_dir = os.path.join(DST, ".setup-check")
    try:
        os.makedirs(probe_dir, exist_ok=True)
        p = os.path.join(probe_dir, f"probe-{os.getpid()}.txt")
        body = f"setup check {time.time()}\n" * 100
        with open(p, "w") as f: f.write(body)
        time.sleep(10)
        same = open(p).read() == body
        os.remove(p)
        try: os.rmdir(probe_dir)
        except OSError: pass
        line("PASS" if same else "FAIL", "f. folder", "write, re-read after 10 s, delete", "ok" if same else "the file read back different")
    except Exception as e:
        line("FAIL", "f. folder", "write test", str(e)[:120])
else:
    line("FAIL", "f. folder", DST, "does not exist")

# ---- g. starter files
for s in STARTER:
    if os.path.exists(os.path.join(DST, s)): line("PASS", "g. starter", s)
    else: line("WARN", "g. starter", s, "missing: comes from the private pack (bootstrap.sh --pack)")

# ---- i. paths named in KNOW-HOW.md exist, and the router check passes
kh = os.path.join(DST, "KNOW-HOW.md")
if os.path.isfile(kh):
    named, missing = [], []
    for ln in open(kh, encoding="utf-8"):
        for m in PATH_RE.finditer(ln):
            p = m.group(1).rstrip(".")
            if p.startswith(REPO_PATHS) or p in named: continue
            named.append(p)
            if not os.path.exists(os.path.join(DST, p)): missing.append(p)
    for p in missing: line("FAIL", "i. paths", p, "named in KNOW-HOW.md, missing at dst: rerun bootstrap.sh --pack (refs zips), or fix the row")
    if not missing: line("PASS", "i. paths", f"KNOW-HOW.md: {len(named)} shared-folder paths", "all exist")
    cr = os.path.join(DST, "know-how", "check_router.py")
    # run the kit's own copy when it is there: bootstrap.sh never overwrites the project's copy (a newer kit lands
    # beside it as .from-kit), so an old router kept failing on a project's path shorthand (Shaco, 14 Dec)
    kcr = os.path.join(KIT, "know-how", "check_router.py")
    if os.path.isfile(kcr):
        cr = kcr
    if os.path.isfile(cr):
        rc, out = run([sys.executable, "-I", cr, "--root", DST], timeout=60)
        miss = [l.strip() for l in out.splitlines() if "MISSING" in l]
        line("PASS" if rc == 0 else "FAIL", "i. paths", "know-how/check_router.py", "all paths exist" if rc == 0 else f"exit {rc}: " + "; ".join(miss)[:300])
    else:
        line("FAIL", "i. paths", "know-how/check_router.py", "missing at dst: run kit/bootstrap.sh")
else:
    line("FAIL", "i. paths", "KNOW-HOW.md", "missing at dst: it comes from starter.zip (bootstrap.sh --pack)")
man = os.path.join(DST, "handoff", "refs", "REFS-MANIFEST.md")
if os.path.isfile(man):
    nz, gone = 0, []
    for ln in open(man, encoding="utf-8"):
        c = [x.strip().strip("`") for x in ln.split("|")]
        if len(c) < 7 or not c[1].endswith(".zip"): continue
        nz += 1
        for tok in re.sub(r"\([^)]*\)", "", c[5]).replace(":", ",").split(","):
            tok = tok.strip()
            if re.fullmatch(r"[\w.\-]+(?:/[\w.\-]+)+", tok) and not os.path.exists(os.path.join(DST, tok)) and tok not in [g[1] for g in gone]: gone.append((c[1], tok))
    for z, f in gone: line("FAIL", "i. paths", f, f"named for {z} in REFS-MANIFEST.md, missing at dst: that zip was not unpacked (get it from the pack, run bootstrap.sh --pack again)")
    if not gone: line("PASS", "i. paths", f"REFS-MANIFEST.md: {nz} zips", "every folder they fill exists")
    log = os.path.join(DST, "handoff", "refs", "UNPACKED.txt")
    done = {}
    if os.path.isfile(log):
        for l in open(log):
            if l.split(): done[l.split()[0]] = l.split()[-1]
    want = {}
    for ln in open(man, encoding="utf-8"):
        c = [x.strip().strip("`") for x in ln.split("|")]
        if len(c) >= 6 and c[1].endswith(".zip"): want[c[1]] = c[4]
    notdone = [z for z, m in want.items() if done.get(z) != m]
    for z in notdone: line("FAIL", "i. paths", z, "named in REFS-MANIFEST.md but not unpacked (not in handoff/refs/UNPACKED.txt with this md5): get it from ay's PC pack or the old project's Library, run bootstrap.sh --pack again")
    if not notdone: line("PASS", "i. paths", f"reference zips unpacked: {len(want)} of {len(want)}", "handoff/refs/UNPACKED.txt matches REFS-MANIFEST.md")
else:
    line("WARN", "i. paths", "handoff/refs/REFS-MANIFEST.md", "missing: cannot check the reference zips were unpacked")

# ---- j. Gemini in the shared folder's text files (ban lines allowed)
gem_files = []
for r, ds, fs in os.walk(DST):
    rr = os.path.relpath(r, DST).replace(os.sep, "/")
    ds[:] = [d for d in ds if d not in ("node_modules", ".git", "__pycache__", "render-cache", "out", "_local", ".venv")]
    for f in fs:
        if not f.lower().endswith((".md", ".txt", ".csv", ".tsv", ".json")) or f == "SETUP-CHECK.md": continue
        fp = os.path.join(r, f)
        try:
            if os.path.getsize(fp) > 2_000_000: continue
            n = sum(1 for l in open(fp, encoding="utf-8", errors="replace") if "gemini" in l.lower() and not BAN.search(l))
        except OSError: continue
        if n: gem_files.append((os.path.relpath(fp, DST), n))
if gem_files:
    line("WARN", "j. gemini", f"{len(gem_files)} text files mention Gemini outside a ban line",
         "; ".join(f"{p} ({n})" for p, n in sorted(gem_files))[:1500] + ". ay banned Gemini: never use, suggest or repeat these lines")
else:
    line("PASS", "j. gemini", "text files in dst", "no Gemini mention outside a ban line")

# ---- k. live rules: rules/ALL.md and one rules/<skill>.md per skill, read from main (rules/README.md)
REPO = os.path.dirname(KIT)
def rules_text(name):
    rc, out = run(["git", "-C", REPO, "show", f"origin/main:rules/{name}.md"])
    if rc == 0: return "origin/main", out
    if A.no_net: return None, ""
    try:
        url = f"https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/{name}.md"
        return "raw.githubusercontent.com", urllib.request.urlopen(url, timeout=20).read().decode("utf-8", "replace")
    except Exception as e:
        return None, str(e)
run(["git", "-C", REPO, "fetch", "-q", "origin", "main"], timeout=60)
src, txt = rules_text("ALL")
if src and txt.startswith("# ALL"):
    line("PASS", "k. live rules", "rules/ALL.md", f"read from {src}")
else:
    line("FAIL", "k. live rules", "rules/ALL.md", "not readable from origin/main or raw.githubusercontent.com: threads can't read the live rules (rules PR not merged yet, or the host is refused)")
missing = [n for n in SKILLS if not rules_text(n)[0]] if src else []
if src and not missing: line("PASS", "k. live rules", f"rules/<skill>.md for {len(SKILLS)} skills", "all on main")
elif missing: line("WARN", "k. live rules", "rules/<skill>.md missing on main", ", ".join(missing))
old = []
for name in SKILLS:
    hits = sorted(glob.glob(os.path.join(A.skills_root, "*", name, "SKILL.md"))) or sorted(glob.glob(os.path.join(A.skills_root, name, "SKILL.md")))
    if hits and "## Live rules" not in open(hits[-1], encoding="utf-8", errors="replace").read(): old.append(name)
if old:
    line("WARN", "k. live rules", f"{len(old)} saved skills without the Live rules section", ", ".join(old) + ": the repo's CLAUDE.md still sends threads to rules/, the next weekly skill batch adds the section")

# ---- report
stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
out = [f"# SETUP-CHECK ({stamp})", "", f"Destination `{DST}`, skills from `{A.skills_root}`, kit `{KIT}`.", ""]
sec = None
for s, st, what, note in rows:
    if s != sec:
        out += ["", f"## {s}", "", "| | item | note |", "|---|---|---|"]; sec = s
    out.append(f"| {st} | {what} | {note} |")
summary = f"SUMMARY: {counts['PASS']} PASS, {counts['WARN']} WARN, {counts['FAIL']} FAIL ({help_ok} tools ran --help, {help_skip} not run: no argparse or heavy imports)"
out += ["", summary, ""]
text = "\n".join(out)
dest = A.out or os.path.join(DST, "SETUP-CHECK.md")
try:
    with open(dest, "w") as f: f.write(text)
    print(text); print("wrote", dest)
except OSError as e:
    print(text); print("could not write", dest, e)
sys.exit(1 if counts["FAIL"] else 0)
