# ay-video-rules: pre-delivery checklist

Open this file fresh from disk before EVERY draft or script copy goes to ay (it is kept out of SKILL.md so it survives
compactions: a skill is re-attached cut at 20,000 characters, a file read at the step is not). Tick every line in
the delivery note.

## Pre-delivery checklist (every draft or script copy, before ay sees it)

Write the result of each step into the draft's report. A step you couldn't do is named, never skipped silently.

1. **Re-read** every `AY-NOTES-*.md` for this video, `RULES.md`, the video's `LOCKED-VISUALS.md` and the video
   skill. Write a past-notes audit: each note DONE (with a frame or line as proof) or SUPERSEDED (quote ay's later message).
2. **Ideas:** every IN idea in `AY-IDEAS-AUDIT.md` is in this copy; one that couldn't be built is named with the reason.
3. **Only what ay named changed:** `locked_diff.py` (and `check_swap.py` proof for every swap) shows no change outside the fix list.
4. **Automatic gate:** `quality-bar/tools/qa_gate.py` zero FAIL and a written reason beside every WARN; repo
   `uv run tools/qc.py --render <file>` (its 4 s still WARN on a held graph is fine while the voice explains it).
5. **Draft checkers**: `voice_gaps.py` and `footage_freeze.py` (ay-draft-fix-gate), and (bundled in the job skills): `music_map.py` (gaps, restarts, beds past their track),
   `handovers.py` (clip vs voice levels), `line_sheets.py` (4 frames per line with its words: look at every sheet),
   `flash_scan.py` (1-6 frame flashes, on every graphic and every cut in the timeline, not only new ones); `hold_check.py` on every graph cut (ay-draft-fix-gate).
6. **Screen = speech:** every named play has its clock proof row (game clock, event time, word time, frame). Walk the line sheets line by line; no ambient gameplay; every
   voiced number visible when said; no 20 s on one thing.
7. **Clips:** each has a frame sheet + transcript, ends ~0.5 s after the last word and before the camera cuts, never mid-sentence.
8. **Graphics:** `quality-bar/tools/graph_check.py` zero FAIL, every page it writes opened and its list ticked; every new or re-rendered one has its side-by-side in `REF-REGISTRY.csv` against a pro reference, and you
   opened each one and its ref half shows the named graph (not gameplay, a blank frame or our own video); no
   overlaps, cut-off text, empty circles or crossed text; watch each changed scene once at full speed.
9. **Script:** each part answers the three questions of goat-script `WRITE-A-PART.md` and a fresh reader has read it; the voice table (`<script>.voice.md`) filled for this version with zero FAIL; no "AI", "honestly" or reused lines; every claim backed; names checked.
10. **Voice:** last takes, no repeats, stumbles, half words, abandoned sentences or missing pieces.
11. **Complete:** no stand-ins, slates or stills where footage was asked; every download was done before the build.
12. **Council** (`video-council`) when ay asks, and side by side against the channel's last published video (the floor:
    nothing may look worse than it).
13. **Delivery message:** opens with every ledger row not DONE or SUPERSEDED, in plain words; then what changed, scenes re-rendered + time taken, anything done differently from the ask and
    why, the calls we made and how to undo each. End with the `Files opened:` proof line from `KNOW-HOW.md`.
