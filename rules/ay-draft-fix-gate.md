# ay-draft-fix-gate: live rules

Read at the start of any thread that loads `anthropic-skills:ay-draft-fix-gate`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Section 2, before you rebuild or re-voice a scene
- Overlays that run across pieces (name tags, score bugs, labels) must be carried across every piece boundary they
  span; check the line sheets at each seam of a changed piece (psych 12.12: the Deft name tag flashed off at a seam,
  19:37). After a script re-version, map old line ids to the new ones before re-clocking anything (12.12: graphics
  still waited on old ids such as E1, 38r, C2o).

## The bar check, every draft (ay 14 Dec)
- Run `quality-bar/tools/bar_check.py <render> --out <dir> --floor-frames quality-bar/floor` on every draft: zero FAIL
  (near-empty screens over 3 s, half-empty frames, no footage or photos, a blank ending, placeholder words), then open
  `bar-sheet.jpg` and write what differs from the floor. It needs no timeline, so it runs in any project.
