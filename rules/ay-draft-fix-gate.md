# ay-draft-fix-gate: live rules

Read at the start of any thread that loads `ay-draft-fix-gate`, after `ALL.md`. Where this file and the skill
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
- Then `quality-bar/tools/cheap_look.py <render> --out <dir> --past quality-bar/titles/*.json`, also zero FAIL (ay 23 Dec: Valorant draft 2
  passed the bar check and still looked "so cheaply made"). Play every LISTEN line, and tick its by-eye list.

- Then `quality-bar/tools/graph_check.py <render> --graphs <video>/GRAPHS.csv --script <script.md> --out <dir>`, zero FAIL, every page it writes opened (ay 1 Jan 2027:
  "no X and Y axes showing the percentages of what's going on"). `qa_gate.py` runs it too (G4). Why it got through before: nothing looked at axes,
  and the reference was opened after the render instead of before the code.

## Section 3, before delivery: machine checks on the render
- **Shot-match table, a hard gate (ay 14 Dec 22:45, the number one rule).** Write `<draft>/SHOT-MATCH.md` with one row
  per footage or gameplay segment: time, the words said over it, what its frames show (from the line sheet you opened,
  in your own words), the thing the line names, and a verdict: MATCH, or NO CONTEXT / WRONG PLAY / STARTS LATE. Any row
  that is not MATCH, or a footage segment with no row, blocks the draft like a qa_gate FAIL. Re-check every row when
  a line is re-voiced or a clip moves. GPT also goes through the whole draft before ay does, as frame sheets with times (`gpt-tandem`, a fixed step
  since 26 Dec); its flags count only after you see them on the frames.

## Late notes on a finished draft (21 Dec, from the last week of the December video)
- **Patch only the named ranges.** For a few late notes, render just those frames and sound spans and put them into the
  delivered master. End each range before the first frame of the next shot, then compare the frames outside the ranges with
  the old master: they must match.
- **Known ffmpeg patch traps.** `-ss 0.001` skips frame 0. A fractional seek can land one frame late, so cut by frame number.
  A full range (`yuvj420p`) overlay washes out blacks, so convert it first. Patching again and again at high quality grows the
  file, so encode a separate watch copy. Prove each join with frames from both sides of it.
- **Show "now, then new" for a taste choice (ay 20 Dec).** One short clip: the current version, then the proposed one, same
  moment and same sound, numbered. Only for something ay's notes touch ("don't go and start re-rendering stuff I never
  asked you to change"): put our pick in the new draft, keep the old master, and ay can call one back by number.
- After a render, `kit/quality-bar/tools/voice_present.py` proves every voice line plays its own file, and before one
  `src_collisions.py` finds two files Remotion would confuse.
- **No stray frame at a cut (26 Dec).** `kit/quality-bar/tools/stray_frames.py <render> --timeline <timeline.json> --sheet out.jpg` finds a
  picture that shows for 1 to 7 frames between two cuts, such as the old graph after a clip. `flash_scan.py` misses those: it only finds a
  picture that comes back. Look at every FAIL on the sheet. When a clip sits over drawn scenes, run it until the next scene's first
  frame, never by its own length, and draw each scene's picture from its first frame.
