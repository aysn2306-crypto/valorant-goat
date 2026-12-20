# video-project-bootstrap: live rules

Read at the start of any thread that loads `video-project-bootstrap`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Day one: the bar comes with the tools (ay 14 Dec)
- Bootstrap also copies `kit/quality-bar/` (RECIPE.md, LEAGUE-CODE-MAP.md, tools/bar_check.py) to the shared folder and
  stages the floor frames (the channel's last published video, one frame every 4 s, from the private recipe pack on
  ay's PC, `%USERPROFILE%\Documents\research-share\valorant-recipe\`) into `quality-bar/floor/`. The bootstrap thread then
  runs `bar_check.py --frames quality-bar/floor --fps-step 4 --out /tmp/bar-floor` (zero FAIL proves the tool and the
  floor) and writes the result into `SETUP-CHECK.md`; no video work starts until it passes.

## The pack moved (20 Dec)
- The pack for a new gaming-video project is now `%USERPROFILE%\Documents\new-gaming-project\` (it replaces
  `next-video-project-handoff`). Stage EVERY file in it, including `refs/` (27 zips, checked by md5 in
  `refs/REFS-MANIFEST.md`; `next-refs-delta-11-skill-files.zip` fills `skills-private/` with the skills' images,
  transcripts and audio), then run `bash kit/bootstrap.sh --pack
  <staged folder> --dst /mnt/project-files --install-deps`. The floor frames come with it (`refs/next-refs-delta-07-floors.zip`
  fills `quality-bar/floor/` with the League final and `quality-bar/floor-psych/` with the psych final), so the
  research-share recipe folder is no longer needed. Run `bar_check.py` on the floor as the day-one test.
- The memory seed (`handoff/memory/`, 14 notes) goes into project memory as is; `SETUP-MAP.md` lists every setting
  (connectors, keys by name, hosts, PC folders) to check, and `LEFT-OUT.md` what stayed in the old project.

- (20 Dec) No skill uploads, ever: the skills are in the repo (`.claude/skills/`, plain names), and the pack has no
  `skills-batch/`. setup_check's "a. skills" PASSes on the repo skills; older saved `anthropic-skills:` copies are
  only counted. Never ask ay to upload or save a skill.
