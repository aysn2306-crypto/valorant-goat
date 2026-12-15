# ay-draft-fix-gate: live rules

Read at the start of any thread that loads `anthropic-skills:ay-draft-fix-gate`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Section 2, before you rebuild or re-voice a scene
- Overlays that run across pieces (name tags, score bugs, labels) must be carried across every piece boundary they
  span; check the line sheets at each seam of a changed piece (psych 12.12: the Deft name tag flashed off at a seam,
  19:37). After a script re-version, map old line ids to the new ones before re-clocking anything (12.12: graphics
  still waited on old ids such as E1, 38r, C2o).

## Section 3, before delivery: machine checks on the render
- **Shot-match table, a hard gate (ay 14 Dec 22:45, the number one rule).** Write `<draft>/SHOT-MATCH.md` with one row
  per footage or gameplay segment: time, the words said over it, what its frames show (from the line sheet you opened,
  in your own words), the thing the line names, and a verdict: MATCH, or NO CONTEXT / WRONG PLAY / STARTS LATE. Any row
  that is not MATCH, or a footage segment with no row, blocks the draft like a qa_gate FAIL. Re-check every row when
  a line is re-voiced or a clip moves. A GPT whole-video pass with picture (`gpt-tandem`) may be added as a second
  eye; its flags count only after you see them on the frames.
