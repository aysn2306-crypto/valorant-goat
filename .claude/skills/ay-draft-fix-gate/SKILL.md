---
name: "ay-draft-fix-gate"
description: "Use before any draft, rebuild, re-voice or scene fix of one of ay's videos goes to ay: log ay's notes word for word in the video's ledger, re-check every past ask for the scenes touched, run the machine checks (shot-match, bar check, locked frames), prove DONE with frames."
---

> Lives in the repo at `.claude/skills/ay-draft-fix-gate/`: load it as `ay-draft-fix-gate` (the saved `anthropic-skills:ay-draft-fix-gate` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/ay-draft-fix-gate/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# ay draft fix gate

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos; the pack carries them at the same paths (refs delta-03). Copy the method, not the content.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/ay-draft-fix-gate.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/ay-draft-fix-gate.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ay-draft-fix-gate.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

Why this exists: across the psych video's drafts, ay's fixes were dropped or came back. The 10 Dec audit
(`psych-video/fix-audit-10dec/ROOT-CAUSE.md`) found 7 causes: notes never logged as rows, rows written as summaries, DONE
ticked from the plan instead of the frame, rebuilt scenes bringing old mistakes back, and checkers not run. On 12.5
(11 Dec) two more slipped through that no checker looked for: 23 s of narration missing under a running music bed, and
footage that froze into a still for 8 s. Every step below closes one of those. It works for any video: `<video>` is
that video's folder in `/mnt/project-files/` (psych: `psych-video`).

## Files in this skill (open them: they are part of the skill)

This skill's folder is the "Base directory" shown when it loads; `<skill>` below means that folder.
Scripts are also kept in the shared folder (path given), copied there from the repo's `kit/` by the
`video-project-bootstrap` skill. Run the shared-folder copy (from kit); the skill's bundled copy in `scripts/` is
the fallback only when the shared-folder file is missing. The two copies are the same file (synced 13 Dec).

| File | What it is | Open it when |
|---|---|---|
| `<skill>/references/images/proof-sheet-example.jpg` | what DONE proof looks like: frames from the current render, each with its draft time and ask id | before marking anything DONE |
| `<skill>/scripts/ledger.py` | the ledger for any video: `init`, `build`, `gate` (live: `skills/refresh-12dec/tools/`; psych keeps its own `psych-video/ledger-work/build_ledger.py`) | step 1, and the gate in step 4 |
| `<skill>/scripts/voice_gaps.py` | narration missing where a line should play (catches a dropout under music) | step 3 |
| `<skill>/scripts/footage_freeze.py` | footage that turns into a still | step 3 |
| `<skill>/scripts/qa_gate.py, locked_diff.py, hold_check.py` | automatic gate (live: `quality-bar/tools/`). qa_gate finds media under `--media-root` (edit engine: `<work copy>/public`; without it the gate tries the timeline's sibling `public/`, then `edit-engine/public`, and prints the root it used); locked_diff exits 1 on any FAIL by design | step 3 |
| `<skill>/scripts/clip_check.py, check_swap.py` | zoom/short/repeat flags; proof that a swap changed only its scene (live: `video-research/league-clip-editing/tools/`, `psych-video/tools/`) | step 3 |
| `<skill>/scripts/flash_scan.py` | 1-6 frame flashes on a render: every cut and every graphic (live: `psych-video/overnight-9dec/tools/`) | step 3 |
| `<skill>/scripts/line_sheets.py` | 4 frames per spoken line with its words under them, to check screen = speech (live: same folder) | step 3 |
| `edit-engine/` in the shared folder (from kit: README.md, TESTED.md, `edit-engine/plan.py`, `edit-engine/tools/scene_render.mjs`, `edit-engine/tools/swap_scene.sh`) | how a NEW video builds its drafts: cut.json to timeline, render only new or changed scenes from a cache, sound in one pass | building a cut |
| `<skill>/scripts/scene_render.mjs` + `<skill>/references/EDIT-WORKFLOW.md` | the method behind the engine and the psych video's renderer: the old worked example (needs 5 path flags), not the way to start a new video (old home `psych-video/tools/`) | reading the method; psych work |
| `<skill>/scripts/swap_scene.sh` | swap one scene on a delivered draft, everything else byte for byte (pair with `check_swap.py`); a new video uses `edit-engine/tools/swap_scene.sh` | any fix to a draft ay watched |
| `<skill>/scripts/build_ledger.py` | the psych video's original ledger builder (psych only) | psych work |

## 1. Same day: log every ay message as rows, in ay's words
- New video: `python3 /mnt/project-files/skills/refresh-12dec/tools/ledger.py init <video> "<title>"` once.
- Any thread that receives an ay message about the video splits it into separate asks and appends them to
  `<video>/ledger-work/raw-asks.md`: `ID | time | msg id tail | where | "ay's exact words" | applies to`. IDs are one
  capital letter + digits (T1 or T001). Every other line is blank, a `#` comment or a `## ` heading: a line that does
  not parse is a WARN naming it, and `ledger.py gate` exits 1 until it is fixed.
- Quote ay. Never summarise. If a notes file already holds a summary, still quote the chat message and give its id.
- Praise is a row too (it locks what ay liked: "At 14:33 you got it spot on" means that clip is not touched again).
- Questions ay asks get a row and an answer in the main chat, never a silent change.
- Give each row a status in a new `ledger-work/status-<n>-<draft>.tsv`. A later file wins. Rebuild with `ledger.py build <video>`.

## 1b. ay's ideas are applied by default (ay 12 Dec 16:58)
- An idea from ay goes into the next build. If a fact makes it impossible as said, build the closest true version and
  tell ay in one line (psych 8:58: the final was 2-1, so the odds move at "two games to one"). Only a real fork
  becomes a question.
- No question lives only in a report file. Every AWAITING AY row goes to the coordinator the same round as a numbered
  item with a pick and the thread link. Unanswered after one round: apply the pick as a switch and name it.
- A long ay message is a checklist: tell ay how many items it was split into; the delivery ticks every one with draft
  time and frame. Before the round, list every open row for the scenes touched and do them in the same build ("only
  what ay named" protects liked scenes, it never skips ay's own earlier asks).
- Why: T529 (11 Dec) sat as question 5 of 13 in a WHAT-CHANGED file; 12.7 and 12.8 shipped with 15 AWAITING rows
  nobody listed.

## 2. Before you rebuild or re-voice a scene
- Search the ledger for every row that touches that scene: its time, its line id, its graph name.
- List those rows in your plan, and after the build check every one of them again on the new render, not only the new
  note. This is how "points", "pro League" and the Deft TP came back.
- A suggestion from a council, a study or another thread that breaks a standing rule (zoom on gameplay, a number on a
  joke, a still where footage was asked) never goes in: it goes to ay as a question (12.4 pushed in on gameplay from a
  council pick; ay: "why did you do that weird zoom in?").
## 3. Before delivery: machine checks on the render
Run all of these and attach the output. Each flag gets a verdict after you look at its frames. Where a command below
says `<skill>/scripts/<tool>`, run the shared-folder copy at the live path in the table above (from kit) and the bundled
one only when that file is missing; they are the same file.
- First, in every render thread (new containers lack them): `pip install rapidocr-onnxruntime opencv-python-headless`
  (or `bash kit/bootstrap.sh --install-deps`). Without them the gate FAILs its screen-text check.
- `quality-bar/tools/qa_gate.py` (exit 1 = BLOCKED: any FAIL) and `quality-bar/tools/locked_diff.py`. Edit-engine
  video: `python3 /mnt/project-files/quality-bar/tools/qa_gate.py --timeline <work>/src/timeline.json --media-root
  <work>/public --render <work>/out/draft.mp4 --script <video>/SCRIPT.md --out <video>/qa/<draft>`. It treats as a
  drawn graphic EVERY segment of kind `graphic` or `card` and every shot whose visual type is not `video`, `image` or
  a graphic file, whatever the type is called (bars, number, scatter, a type this video adds): OCR, empty open,
  glitches and G1 (a `quality-bar/REF-REGISTRY.csv` row keyed on the segment id, side-by-side file and frames_opened
  filled). script-screen-check and hold_check count the same set. Without `--render` it FAILs (G0); a missing clip is
  a FAIL; script lines must read `**L1.** text` or W1 FAILs. A Short or test cut (`--short`, automatic under 90 s)
  needs one `## ` heading, not two. A draft on the scratch voice (`tools/scratch-vo`) gets a V0 WARN: never publish it.
- **Graph holds:** `python3 quality-bar/tools/hold_check.py <timeline.json> <public dir> --render <render>`. It
  measures file graphics and, on the render, graphics drawn in Remotion (edit-engine `graphic` and `card` segments).
  Exit 1 = some graphics were not measured (an empty table on a timeline with graphics is a failure, not a pass).
- **Voice is there:** `python3 <skill>/scripts/voice_gaps.py <render> <timeline.json>` (exit 1 = a 1.5 s+ stretch inside
  a spoken line where the render sits 6 dB+ under the talking level). Tested on psych 12.5: finds 15:11.1-15:34.0.
- **Footage keeps moving:** `python3 <skill>/scripts/footage_freeze.py <render> <timeline.json>`. Tested on 12.5: finds
  17:45.7-17:54.0 (8.3 s, the 369 footage ran out) plus two 1 s holds to look at.
- **Banned words:** search the script for "pro League", "points" for a percentage, "honestly", "AI", "about" before a figure.
- **Text on graphs:** OCR every graph (script-screen-check does it). Text cut off at a frame edge, explanation lines under
  titles, numbers without their unit.
- **Empty graphs:** every graph shows axes and data within 0.5 s of appearing.
- **Zoom:** no crop zoom or push-in on gameplay (`clip_check.py` SOFT flag), whoever suggested it.
- **Clip tails:** talking clips run 0.5 s past the last word; caster clips end on their caster beat (`caster_words.py`).
- **Source cuts:** no clip end falls inside a source camera cut (scdet).
- **Clean cuts:** `python3 <skill>/scripts/flash_scan.py <render>` on every cut, plus the last 0.5 s of every clip from
  a source with camera cuts: no in-between shot, no flash frame (ay 12 Dec, 8:19: "cuts need to be clean from one to
  the next").
- **Gameplay:** only under a line that names that exact play; every named play has its clock proof row; no backing
  music under it (casters and game sound only).
- **Screen = speech:** `tools/script-screen-check/run.sh` (EMPTY, NUMBER, UNSUPPORTED, CUE flags + SHOT-LIST.md), and
  `python3 <skill>/scripts/line_sheets.py <render> <timeline.json> <lines.json> <outdir>`: open every sheet. Edit
  engine: `plan.py` writes `<work>/lines.json` from each item's `"text"`, and the voice files are in
  `<work>/public/_local/vo`: `bash /mnt/project-files/tools/script-screen-check/run.sh <work>/out/draft.mp4
  <work>/src/timeline.json <work>/lines.json <work>/public/_local/vo <out>`. Its REPORT.md line "Graphics checked: n"
  must count the drawn graphics.

## 4. Proof rule for statuses
- **DONE** needs the draft time and a frame grab from the CURRENT render, and you opened that frame with Read and it
  shows the fix. "Done in the notes file" or "in the build plan" counts as UNVERIFIED.
- **SUPERSEDED** needs a later quote from ay.
- **AWAITING AY** means something was cut or left unplaced without ay's words.
- NOT DONE, PARTLY, AWAITING AY and UNVERIFIED all block the gate (`ledger.py gate <video>` exits 1).

## 5. Delivery message
- Open the message with every ledger row that is not DONE or SUPERSEDED, in plain words, with its time, what is on
  screen now and the fix. A draft can't go out with a silent AWAITING row. Never leave it only in a file.
- Send every AWAITING AY item to the coordinator for ay's numbered approvals list (thread link on every item).
- Cuts stay AWAITING AY until ay answers. Never treat silence as approval of a cut; other open picks follow 1b (applied
  as a switch after one round, and named).
- Send the script and the reference used for each new graphic with every draft.

## Files (psych video, as the worked example)
- Ledger: `psych-video/AY-MASTER-LEDGER.md`, rows in `psych-video/ledger-work/`.
- ay's long messages, word for word: `psych-video/fix-audit-10dec/VERBATIM-MESSAGES-4-10DEC.md`.
- Rules: `/mnt/project-files/RULES.md` and every `draft-v*/AY-NOTES-*.md`.
