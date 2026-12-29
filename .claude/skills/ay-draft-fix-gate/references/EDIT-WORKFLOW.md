# EDIT-WORKFLOW: build a cut once, then fix one scene at a time

**A new video builds its drafts with `edit-engine/` in the shared folder (from the repo's kit: read its README.md and
TESTED.md).** It is this method packaged with a planner (`plan.py`, cut.json to timeline), its own `scene_render.mjs`
with the right defaults, `swap_scene.sh` and `check_swap.py`, tested end to end on 13 Dec. This page is the method
behind it, and the psych `scene_render.mjs` path below is the old worked example.

Generic version of `psych-video/EDIT-WORKFLOW.md` (4 Dec 2026, thread "Fix the video editing workflow"), written so any
video in any project can use it. Tools are in this skill's `scripts/`: `scene_render.mjs`, `swap_scene.sh`,
`check_swap.py`, `locked_diff.py`. Why it exists: small fixes on the 26-minute psych video were triggering 2-hour full
re-renders, and joined chunks with sound inside them drifted 0.17 s by the end.

## The short version

| Fix | What gets rendered | Time measured on psych 9.2 |
|---|---|---|
| A picture fix in one scene (new clip, new in-point, graphic swapped, tag text) | that one scene | about 20 s |
| A re-recorded line that is longer or shorter | that line's scene(s) plus the soundtrack | about 5 min |
| Shared drawing code changed (the main composition, overlays, theme) | every scene (a new look) | full fill: only when the look itself has to change |
| First build of a brand-new cut | every scene once | about 40 min for 26 min of video, resumable |
| **Any change to a draft ay has already seen** | `swap_scene.sh`: only that scene, on the delivered file | 5 to 25 s, everything else byte-identical |

## How it works (the editor idea)
- Like a CapCut or Premiere timeline with render previews: each segment in the video's `timeline.json` is rendered once
  into a cache file keyed by what it SHOWS (visual, tag, subtitles, fades, length, media fingerprints, render settings,
  drawing code), not by where it starts. A draft = render the new or changed scenes + join every scene file with
  `ffmpeg -c copy` + one soundtrack.
- Picture and sound are kept apart because AAC can't be joined in pieces without clicks (Remotion Lambda splits them
  for the same reason). The soundtrack is rendered once for the whole timeline, audio only.
- Remotion options behind it: `frameRange` renders only those frames; `muted: true` renders no audio; an audio-only
  render (`codec: "wav"`, `imageFormat: "none"`) makes just the soundtrack.

## First build of a cut
Run inside the video's Remotion project. Put `scene_render.mjs` in the project root (it needs `@remotion/bundler` and
`@remotion/renderer`). Its defaults are the psych video's paths, so always pass the video's own:

1. Make the change where it belongs (the cut list or planner that writes `timeline.json`, a graphic clip, a voice take),
   then re-run the planner. The timeline needs one segment per shot with no gaps or overlaps (the tool refuses them).
2. Dry run (renders nothing, prints "Cached: N. To render: M scenes"):
   `node scene_render.mjs --entry src/<video>/index.ts --comp <Composition> --timeline src/<video>/timeline.json --code "<files whose change redraws every scene>" --cache /mnt/project-files/<video>/render-cache/half --out out/draft.mp4 --dry-run`
   If M is much bigger than the fix, stop and find out why (usually shared drawing code changed or a shared clip was
   re-rendered).
3. Build: same command without `--dry-run`, plus `--scale 0.5 --crf 28 --max-minutes 100`. It renders only the listed
   scenes, redoes the soundtrack only if a sound placement changed, joins with `-c copy` and checks the frame count
   ("OK"). With `--max-minutes` it stops cleanly before the background limit; run it again and it carries on.
4. Save the timeline beside the render (`<video>/render/timeline-<draft>.json`), keep `out/draft.scenes.json`, then
   the QA gate and `uv run tools/qc.py --render <file>`.

When a line gets longer, nothing extra is needed: that scene is re-rendered at its new length, later scenes are
reused and simply sit later in the join, and the soundtrack is redone in one pass.

Cache folder `/mnt/project-files/<video>/render-cache/<size>/` (`half` for drafts, `full` for 1080p with `--scale 1
--crf 18`): `v/<key>.mp4` one silent H.264 file per scene, `a/<key>.m4a` one soundtrack per timeline, `*.part.*`
half-written files (safe to delete). About 100 MB of scenes per half-size draft. Archive before clearing old keys
(ay-project-workflow section 7).

## Changing a delivered draft: swap one scene (the ONLY allowed way)
Once a draft has gone to ay, that file is the master and every scene ay didn't flag is locked: its frames stay byte for
byte as ay saw them.

- `swap_scene.sh MASTER.mp4 SCENE NEW.mp4 OUT.mp4`. SCENE is `first-last` frame in MASTER (inclusive), or
  `line:<id>[,<id>]` with `TIMELINE=<timeline.json>` (and `OFFSET=<master's first frame in the timeline>` for a part
  file). NEW at the same length keeps the master's sound byte for byte. `LENGTH=new` keeps NEW's own length (everything
  after moves; sound = master before + NEW's sound or silence + master after). `SOUND=new` uses NEW's sound at the same
  length. Writes `OUT.swap.json`.
- `check_swap.py MASTER OUT FIRST-LAST [--shift N] [--offset F] --png proof.png`: decodes both files, checks every frame
  and the sound outside the scene, draws a before/after frame and a strip (grey identical, amber re-encoded next to the
  scene, teal the new scene). Exit 1 if any frame outside the scene is under 50 dB or the sound outside it moved.
- How: the master is cut at the last keyframe before the scene and the first after it; both outer pieces are stream
  copied; only the middle piece is re-encoded near-lossless (x264 CRF 8, measured 54 to 56 dB).
- Several fixes: swap one after another (each output is the next master), check each one, then
  `locked_diff.py --allowed <fix ids>` on the result. Attach the proof image to the delivery.

## Rules for threads
- Never run `npx remotion render` on the whole composition for a draft. A full 1080p final only when ay's notes on the draft are all in, and even
  then into `render-cache/full` with `--max-minutes` so it resumes.
- The dry run comes first; the delivery message says how many scenes were re-rendered and how long it took.
- Story lock before polish: a section's graphics are polished only after its script and voice are agreed.
- Tune a graphic through its own data, never through shared drawing code (that redraws every scene and counts as a
  full render).
- Every graphic is a pure function of the frame: no CSS animation or transition, seeded random only.
- Freeze stills made by a planner (the last frame of a graphic that runs out) are not refreshed on their own: delete
  the old still when its graphic is re-rendered.
- Never join rendered chunks that carry sound. If a chunked render is ever needed, join the pictures and lay one
  soundtrack over them.
