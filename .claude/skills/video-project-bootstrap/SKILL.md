---
name: video-project-bootstrap
description: "First day of a new ay video project (any topic): copy the handoff pack from ay's PC, run kit/bootstrap.sh from the repo so every tool lands at the shared-folder path the skills name, run setup_check.py, seed memory and report what failed. Use when a project's shared folder is empty, SETUP-CHECK.md is missing, or ay says new project, set up the project or run the bootstrap."
---

> Lives in the repo at `.claude/skills/video-project-bootstrap/`: load it as `video-project-bootstrap` (the saved `anthropic-skills:video-project-bootstrap` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/video-project-bootstrap/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# video-project-bootstrap: make an empty project work like the last one

Load `ay-project-workflow` first (its section 0 is the why; this skill is the how). One thread does
this once, on Opus 5.6 at medium effort, before any video work. ay doesn't need to prompt it: the project
instructions say to run it when `/mnt/project-files/SETUP-CHECK.md` is missing.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/video-project-bootstrap.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/video-project-bootstrap.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/video-project-bootstrap.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

Where things come from:
- **Code tools**: the repo `aysn2306-crypto/valorant-goat`, folder `kit/`. It mirrors the shared-folder layout
  (`kit/quality-bar/tools/qa_gate.py` becomes `/mnt/project-files/quality-bar/tools/qa_gate.py`, and so on), so every
  path a skill names keeps working. Threads run the shared-folder copy; a skill's bundled `scripts/` copy is the
  fallback only when the shared-folder file is missing (they are the same files).
- **The pack** (rules, starter files, memory seed, reference zips with images and study notes): on
  ay's PC at `%USERPROFILE%\Documents\new-gaming-project\`. Its `START-HERE.md` lists the files; where it
  and this skill differ on a file name, START-HERE.md wins.
- **Skills**: in this repo at `.claude/skills/`, loaded by plain name with the Skill tool. Nothing is uploaded (ay 20 Dec).

## 1. Check before copying anything (write each result down for step 7)
1. Skills: load each with the Skill tool and note any that fail: ay-project-workflow, ay-video-rules,
   ay-draft-fix-gate, ay-voiceover, stats-graph-build, stats-video-sound, goat-script, video-council,
   video-reference-study, gameplay-clip-editing, expert-video-study, ai-motion-shot-prompts, overnight-run,
   new-video-kickoff, stats-data-sources, gpt-tandem, ay-video-packaging. They are the repo copies in `.claude/skills/`
   (plain names; nothing is uploaded). One not listed means the repo isn't attached: attach it (Project settings,
   repositories) and start a fresh thread; never ask ay to upload a skill. Never load a Roblox skill or `psych-video`
   here.
2. Repo: the clone is in the session (usually `/home/user/valorant-goat`). Check `kit/bootstrap.sh` and
   `kit/setup_check.py` exist. If `kit/` is missing (main without the kit PR merged), take it from the kit branch
   without switching branch:
   ```
   git fetch origin claude/project-thread-gqvkh2 && git checkout FETCH_HEAD -- kit && git reset -q -- kit
   ```
   and tell ay the PR to merge: https://github.com/aysn2306-crypto/valorant-goat/pull/2 (START-HERE.md step 0).
3. ay's PC, day one (the only folder request this project ever makes without ay asking):
   1. No remote-devices tools in this thread (no `list_devices`, `device_stage_files`)? Call `connect_device` with
      purpose `write` once, end the turn, and post in the main chat (through the coordinator): "Please press Connect
      on the card in the setup thread, so it can copy the pack from your PC."
   2. `list_devices`: is the device reachable, and are `%USERPROFILE%\Documents` and `%USERPROFILE%\Videos`
      both approved (read and write) for this project?
   3. If not: make ONE `device_request_folder_access` (read and write, no `read_only`) with the paths of the two that
      are not approved yet (normally both: `%USERPROFILE%\Documents` and `%USERPROFILE%\Videos`), reason:
      "the handoff pack, voice takes, GPT packs and the archive". Videos covers `Videos\voiceover-takes` and
      `Videos\claude-archive`. START-HERE.md tells ay to expect this one card and allow it.
   4. After that, Documents and Videos are approved for the whole project, and no thread makes another folder request
      without ay asking (OneDrive, Downloads or anything else: QUESTIONS.md first). Declined or no answer: carry on
      with the repo-only steps (see "When it goes wrong") and name it in the first reply.
4. Shared folder: `df -h /mnt/project-files`, file count, and a write test (write a file, wait about 10 s, re-read it).

## 2. Stage the pack from ay's PC (folder tools only)
- `device_list_dir` (recursive) on `%USERPROFILE%\Documents\new-gaming-project`. Stage EVERY file in it
  with `device_stage_files`, in batches of at most 50 files and 500 MB per call (the reference zips are about 23 MB
  each, so about 20 a call). What is there: `START-HERE.md`, `PROJECT-INSTRUCTIONS.txt`, `starter.zip`, `memory/*.md`,
  `refs/REFS-MANIFEST.md` and `refs/*.zip` (an old `skills-batch/` folder is ignored). Compare the
  `refs\` listing with every zip REFS-MANIFEST.md names before telling ay setup is ready, and name any zip that is missing.
- Where the files land: `/mnt/user-data/uploads/<connected folder name>/<relative path>`, so with Documents approved:
  `.../uploads/Documents/new-gaming-project/...`. Don't assume: read the `stagedPath`
  that `device_stage_files` returns for `START-HERE.md`, and use its folder as the pack:
  `PACK=$(dirname "<stagedPath of START-HERE.md>")`.
- A file not there yet: wait a few seconds, read again once, then re-stage it. Check each zip's MD5 against
  `refs/REFS-MANIFEST.md` (bootstrap.sh does it too).
- Never start Remote Control for this (it switches the folder tools off, and nothing here needs to run on the PC).
  Never open a window or take focus on the PC (ay games on it).

## 3. Run the bootstrap from the repo
```
cd /home/user/valorant-goat
bash kit/bootstrap.sh --pack "$PACK" --dst /mnt/project-files
```
It copies `kit/` into the shared folder at the same paths, unpacks `starter.zip` and every reference zip whose md5
matches the manifest, and copies the pack's text files (START-HERE.md, PROJECT-INSTRUCTIONS.txt, memory/*.md,
refs/REFS-MANIFEST.md) to `/mnt/project-files/handoff/`; the skills' private images, transcripts and audio land in
`skills-private/<name>/` from `refs/next-refs-delta-11-skill-files.zip`. It WARNs with the name
of every zip REFS-MANIFEST.md lists that is not in the pack. It never overwrites a file that
is already there (a different kit file goes beside it as `<name>.from-kit`, and it says so). Read its whole output.
Run it again after a fix: it is safe to repeat.

## 4. Run the setup check
```
python3 kit/setup_check.py --dst /mnt/project-files
```
It writes `/mnt/project-files/SETUP-CHECK.md`. What it really does: loads nothing, but checks each of our skills is in
the repo on main (`.claude/skills/<name>/`; missing = FAIL) and in this session's clone, and that its private files
are in `skills-private/<name>/`; checks every kit tool is at its path, compiles every .py, runs
`bash -n` and `node --check`, and runs `--help` only on argparse tools with light imports (the rest only compile);
checks Python modules (with the exact pip line; `bash kit/bootstrap.sh --install-deps` installs the OCR ones), ffmpeg, ffprobe and node; key NAMES (never values); the hosts our tools need (FAIL) and the data
sites a gear or any-topic video needs (rtings, techpowerup, eloshapes, hltv, reddit: WARN with the fix); the
shared-folder write test and free space; the starter and `handoff/` files; and that every shared-folder path named in
KNOW-HOW.md exists, plus `know-how/check_router.py` and the folders every REFS-MANIFEST.md zip fills (FAIL on any
missing path); and WARNs with the list of shared-folder text files that mention the model ay banned (ay-project-workflow 8b) outside
a ban line. `--skills-root <folder>` points it at a folder of skills (the synced layout or a plain folder of unzipped skills,
`<folder>/<name>/SKILL.md`). It does NOT run check.py, ledger.py,
qa_gate.py or the renderer on real input: step 6 does. Open the file and read every FAIL. Fix what you can (a missing
Python package, a path) and run it again; what you can't fix goes in the first reply.

## 5. Memory and project files
- Write the memory seed from `/mnt/project-files/handoff/memory/` into project memory: MEMORY.md as the index (keep it
  under 6 KB; threads see only the first 16 KB) and each topic note as its own file, including the coordinator handoff
  note. No memory write tool in this thread: say so in your FIRST reply (one line: "No memory tool here: coordinator,
  please write the memory seed from /mnt/project-files/handoff/memory/"); the coordinator then writes MEMORY.md and
  every note from that folder. Until then the copies in `handoff/memory/` are the seed.
- Check the starter files are in the shared folder root: RULES.md, KNOW-HOW.md, INDEX.md, STATE.md, QUESTIONS.md,
  PC-FILES.md, BACKLOG.md, `templates/`, `quality-bar/REF-REGISTRY.csv`, VOICE-GUIDE.md. Add an INDEX.md line for
  every folder the bootstrap made (`handoff/` included).
- If ay works with GPT on this project, set up its ChatGPT Project from gpt-tandem's
  `references/GPT-PROJECT-BRIEF-TEMPLATE.md` (`gpt-tandem`).

## 6. Smoke test the skills on real files (one each, minutes not hours)
- `ay-draft-fix-gate`: `python3 /mnt/project-files/skills/refresh-12dec/tools/ledger.py init` on a scratch folder,
  add one row `T1 | <time> | <msg> | main chat | "test ask" | G1`, then `ledger.py gate` exits 1 with that row
  listed; delete the scratch folder.
- `goat-script`: `python3 /mnt/project-files/skills/goat-script/check.py <any short .txt>` (the shared-folder copy);
  the output has numbers in the Jxmy, MachineLoLing and "ay said" columns and no WARNING or INCOMPLETE line. If it
  has one, the refs step failed: rerun step 3 and read its refs lines.
- `stats-graph-build`: `refsheet.py` on one reference frame folder from the unpacked refs (pass `1` as every_n);
  open the sheet with Read.
- Edit engine (optional, about 2 minutes): copy `edit-engine/` to a work folder, `npm ci`, `bash demo/make_media.sh`,
  `python3 plan.py demo/cut.json`, `node tools/scene_render.mjs --dry-run`. A full test adds the render and
  `qa_gate.py --timeline src/timeline.json --media-root public --render out/draft.mp4` (it must list the demo's 2 drawn
  graphics; G1 FAILs until REF-REGISTRY.csv has their rows, as it should).
- Any tool that needs a download or a key that isn't set: name it, don't install paid anything.

## 7. First reply to ay (main chat, through the coordinator)
Open with what FAILED, in plain words, each with what ay can do about it (a link or the exact words to paste). Then
one short block: skills loaded (names), tools copied (count), reference files unpacked (count, MB), free space,
memory written (or handed to the coordinator), GPT project ready or not, data sites blocked (QUESTIONS.md Q6). Attach
SETUP-CHECK.md. Nothing else until ay has seen it; then `new-video-kickoff` starts the first video.

## When it goes wrong
- `kit/` missing: step 1.2's fallback command, then name the PR link to ay.
- PC not reachable, or the folder request declined: do steps 1, 3 (repo only, without `--pack`) and 4, then list what
  still needs the pack. ay can also download the pack's files from the old project's Library and drop them in the
  new main chat (every zip is under 25 MB). Name every file ay must send, from two Library folders:
  `handoffs/next-video-project/`: `starter.zip`, `START-HERE.md`, `PROJECT-INSTRUCTIONS.txt`, `memory/` (11 .md),
  `refs/REFS-MANIFEST.md`, `refs/next-refs-delta-01a.zip`, `01b`, `01c`, `02`, `03`, and `skills-batch/zips/` (19);
  `handoffs/valorant-project/refs/`: `valorant-refs-01.zip` to `valorant-refs-11.zip` (234 MB, every Jxmy graph and
  card, the 0.5 s sheets, MachineLoLing frames, chart refs, section openers). bootstrap.sh WARNs with any manifest zip
  still missing, and setup_check FAILs on the folders it would fill. The coordinator
  passes them to this thread as attachments; find them with `find /mnt/user-data/uploads -maxdepth 4 -name "*.zip"`,
  put them in one scratch folder with the pack's layout (`starter.zip`, `refs/`, `memory/`, START-HERE.md) and pass
  that folder as `--pack`.
- Pack and kit disagree on a file: the kit copy wins for tools (bootstrap writes it as `.from-kit`); name it.
- Writes refused or files vanish: the shared folder is full. Stop, report free space, never delete to make room
  without the archive step (ay-project-workflow section 7).
