# edit-engine

A small Remotion project and planner to start a new video's edit from. It is the psych video's editing method with
the psych content taken out: a cut list becomes a timeline, Remotion plays the timeline, and drafts are built a
scene at a time from a cache, so a fix renders only the scene that changed. Tested end to end: see `TESTED.md`.

## Files

| Path | What it is |
|---|---|
| `plan.py` | the planner: `cut.json` in, `src/timeline.json` and `lines.json` out, media copied into `public/_local/` |
| `demo/cut.json`, `demo/make_media.sh` | a 9.5 s demo cut and the ffmpeg commands that make its test media |
| `demo/script-scatter.md`, `demo/cut-scatter.json` | a second demo: bars, a scatter and a number card on the Piper scratch voice (`tools/scratch-vo`) |
| `src/Picture.tsx` | the picture of every segment (footage, images, graphics, name tags, subtitles, fades) |
| `src/Sound.tsx` | the soundtrack: voice, clip sound, music beds with fades, ducks and swells |
| `src/graphics/` | graphics drawn in Remotion (`Bars`, `Scatter`, `Chapter`, `BigNumber`, `Words`, `Outro`): add a video's own here (a component, its type in `src/types.ts`, one line in `src/Picture.tsx`); the checkers pick it up by itself |
| `src/theme.ts`, `src/types.ts` | colours and fonts; the timeline format as TypeScript types |
| `tools/scene_render.mjs` | builds a draft: renders the scenes not in the cache, the soundtrack once, joins with `-c copy` |
| `tools/swap_scene.sh`, `tools/check_swap.py` | change one scene on a delivered file, and prove nothing else moved |

## Start a new video

```bash
cp -r /mnt/project-files/edit-engine ~/work/myvideo && cd ~/work/myvideo   # or the repo's kit/edit-engine
npm install                                    # Remotion 4.0.544, same as the repo's other projects
bash demo/make_media.sh && python3 plan.py demo/cut.json   # the demo, to see it work first
node tools/scene_render.mjs --dry-run
node tools/scene_render.mjs --scale 0.5 --crf 28 --out out/draft.mp4
```
Then write the video's own `cut.json` with `roots` pointing at its folders (voice takes, footage, music) and build.

Before ay records, the voice is a scratch track: ay's voice notes, or the Piper scratch voice
(`tools/scratch-vo/README.md`). Scratch audio is never published.
```bash
pip install piper-tts
python3 /mnt/project-files/tools/scratch-vo/scratch_vo.py demo/script-scatter.md --out demo/media/scratch-vo
python3 plan.py demo/cut-scatter.json      # roots.vo and "lines" point at demo/media/scratch-vo
```
plan.py says `SCRATCH VOICE` and writes `"scratchVoice": true` into the timeline; qa_gate then adds a V0 WARN.

## The cut list

Items in order. Every media path is `<root>/<file>`, and `roots` says where each root is.

| kind | timed by | sound | music |
|---|---|---|---|
| `talk` | the voice line (plus 0.25 s of air), split over its `shots` by weight | the voice | bed on |
| `graphic` | the voice line; a graphic drawn in `src/graphics` | the voice | bed on |
| `clip` | `in` and `out` in the source | the clip's own | `talking: false` (gameplay, casters): no bed. `talking: true` (interview, stream): bed ducked to 0.35 |
| `card` | `dur` | none | the bed alone; the next chapter starts the next track. `hold: true` lifts the bed instead |

The full field list is at the top of `plan.py`. Rules built in, from the last videos: footage never runs past its
file (the planner holds the last frame and lists it, so it can be fixed); a clip's sound fades out over 0.15 s at the
cut into the voice; a bed that comes back after a clip fades in over 1.5 s; a bed that reaches the end of its track
carries on with the next track as a 1.5 s crossfade.

## The timeline format

`src/timeline.json`: `{fps, total, segs, music, ducks, swells, duckLevel}`, 30 fps. Each seg is
`{from, dur, kind, id, vo, voDur, visual, subs, tag, clipAudio, fadeIn, fadeOut}`. The names match the psych
planner's, so the shared checkers read it unchanged: `skills/refresh-12dec/tools/voice_gaps.py`,
`skills/refresh-12dec/tools/footage_freeze.py`, `psych-video/overnight-9dec/tools/music_map.py`, and `quality-bar/tools/hold_check.py src/timeline.json public
--render out/draft.mp4` (graphics drawn here have no file, so their holds are measured on the render; without
`--render` it exits 1). Segments must be a gap free row (scene_render refuses gaps or overlaps).

## Building drafts

1. Change the cut list (or a voice take, or a graphic's data), run `python3 plan.py cut.json`.
2. Dry run: `node tools/scene_render.mjs --dry-run`. It says how many scenes will render. If that is many more than
   the fix, stop and find out why first.
3. Build: `node tools/scene_render.mjs --scale 0.5 --crf 28 --out out/draft.mp4` (add `--max-minutes 100` on a long
   video; run the same command again to carry on). A final: `--scale 1 --crf 18 --cache render-cache/full`.
4. Say in the delivery how many scenes were rendered and how long it took. Then `qc.py --render`, the checkers below,
   and loudness to -14 LUFS.

## Checking a draft (shared-folder copies, from the work copy's folder)

Install the OCR packages once per container first: `pip install rapidocr-onnxruntime opencv-python-headless`.
```bash
P=/mnt/project-files
python3 $P/quality-bar/tools/qa_gate.py --timeline src/timeline.json --media-root public --render out/draft.mp4 \
    --script <video>/SCRIPT.md --out <video>/qa/draft-1          # exit 1 = BLOCKED
bash $P/tools/script-screen-check/run.sh out/draft.mp4 src/timeline.json lines.json public/_local/vo /tmp/ssc/draft-1
python3 $P/psych-video/overnight-9dec/tools/line_sheets.py out/draft.mp4 src/timeline.json lines.json <video>/qa/sheets
python3 $P/quality-bar/tools/hold_check.py src/timeline.json public --render out/draft.mp4
```
- qa_gate, script-screen-check and hold_check treat as a drawn graphic EVERY segment of kind `graphic` or `card`, and
  every shot whose visual type is not `video`, `image` or a rendered `graphic` file, whatever the type is called
  (`bars`, `number`, `scatter`, or a type this video adds): OCR of its text, the empty-graph check, "same graphic twice", G1 (a `quality-bar/REF-REGISTRY.csv` row keyed on the
  segment id, e.g. `L1` or `L2.2`) and script-screen-check's NUMBER and EMPTY flags. Drawn graphics have no file, so
  qa_gate reads them from `--render` and FAILs (G0) without it.
- `--media-root public` is where the clips are; without it qa_gate tries the timeline's sibling `public/`, then
  `edit-engine/public`, and prints the root it used. A clip it cannot find is a FAIL.
- `lines.json` (`[{id, line, text}]`, one entry per scene of a voiced line) comes from each talk or graphic item's
  `"text"` in the cut list; plan.py names any voiced item without one. The voice files are in `public/_local/vo`.
- The script copy for `--script` writes each line as `**L1.** text` under `## ` chapter headings; 0 lines parsed is a FAIL.
  Two headings are required, except for a Short or test cut: `--short`, automatic when the timeline is under 90 s.

What is in a scene's cache key: what it shows (visual, tag, subtitles, fades, length), its media files, the render
settings and the picture code (`src/Picture.tsx`, `src/theme.ts`, `src/types.ts`, `src/graphics/`, `src/Edit.tsx`).
Not its start frame, so when a line gets longer every later scene is reused. The soundtrack has its own key (every
sound placement and `src/Sound.tsx`), so a mix change never re-renders pictures. Editing the picture code re-renders
every scene: on a long video that is a full render, so ask ay first, and put one scene's look in its own data instead.

Graphics are a pure function of the frame (no CSS animation, no `Math.random`, seeded noise only). Drawn scenes
render at concurrency 1, because Chromium can paint a tiled "mosaic" frame at 2 or more; every new scene is scanned
for that and rendered again at 1 if it shows up. Each run deletes its `/tmp/remotion-webpack-bundle-*` folder (a copy
of `public/`, gigabytes on a long video).

## Changing a delivered draft

Once ay has seen a draft, that file is the master and every scene ay did not flag is locked. Change a flagged scene
by swapping it on the master, never by rebuilding:
```bash
TIMELINE=src/timeline.json bash tools/swap_scene.sh out/draft.mp4 line:C1 NEW.mp4 out/draft-fix1.mp4
python3 tools/check_swap.py out/draft.mp4 out/draft-fix1.mp4 98-142 --png proof.png
```
`NEW.mp4` is usually the scene's new file from `render-cache/half/v/` after a plan and build. `LENGTH=new` keeps a new
length (everything after moves, the sound is rebuilt around it). `check_swap.py` exits 1 if any frame outside the
scene is under 50 dB or the sound outside it moved; attach its proof image to the delivery. The full method and the
measurements from the psych video are in `psych-video/EDIT-WORKFLOW.md`.
