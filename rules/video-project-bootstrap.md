# video-project-bootstrap: live rules

Read at the start of any thread that loads `anthropic-skills:video-project-bootstrap`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Day one: the bar comes with the tools (ay 14 Dec)
- Bootstrap also copies `kit/quality-bar/` (RECIPE.md, LEAGUE-CODE-MAP.md, tools/bar_check.py) to the shared folder and
  stages the floor frames (the channel's last published video, one frame every 4 s, from the private recipe pack on
  ay's PC, `%USERPROFILE%\Documents\research-share\valorant-recipe\`) into `quality-bar/floor/`. The bootstrap thread then
  runs `bar_check.py --frames quality-bar/floor --fps-step 4 --out /tmp/bar-floor` (zero FAIL proves the tool and the
  floor) and writes the result into `SETUP-CHECK.md`; no video work starts until it passes.
