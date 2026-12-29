# EDIT-WORKFLOW: fix one scene without re-rendering the video

Written 4 Dec 2026 (thread "Fix the video editing workflow") after ay's 08:46 message: small fixes were triggering
2-hour full re-renders of the 26-minute psych video. Every psych draft from now on is built this way. A full
render from scratch is never needed again for a draft; the 1080p final is the only time every scene is drawn new.

## The short version

| Fix | What gets rendered | Time (measured, see "Tests") |
|---|---|---|
| A picture fix in one scene (new clip, new in-point, graphic swapped, tag text) | that one scene | **20 seconds** |
| A re-recorded line that is longer or shorter | that line's scene(s) + the soundtrack | **about 5 minutes** (the soundtrack is most of it) |
| A new graphic version (clip re-rendered in clips92 etc.) | only the scenes that use that clip | about 20 s per scene |
| Drawing code changed (PsychDraft.tsx, Overlays.tsx, theme.ts) | every scene (it is a new look) | full fill, ~40 min: counts as a full render, only when the look itself has to change |
| First build of a brand-new cut | every scene once | ~40 min, resumable |
| **Any change to a draft ay has already seen** | `swap_scene.sh`: only that scene, on the delivered file | **5 to 25 s**, everything else byte-identical (see "Changing a delivered draft") |

The old way rendered all 47,700 frames every time (about 2 hours here, and it hit the 2-hour background limit).

## How human editors do it, and how this matches

- **CapCut / Premiere timeline:** the video is a row of clips. A fix replaces one clip; everything else stays as it
  is and just slides along if the length changed. Nobody re-edits the whole video.
- **Premiere "render previews" + "Use Previews" on export (smart rendering):** each section of the timeline is
  rendered once into a preview file; on export, sections that didn't change reuse their preview, and when the codec
  and settings match exactly Premiere "copies the data into the output file" instead of re-encoding
  ([Frame.io guide](https://workflow.frame.io/guide/smart-rendering),
  [Adobe FAQ](https://community.adobe.com/questions-729/faq-what-is-smart-rendering-1355162)). The catch they
  stress: preview and export settings must match, or the copy silently falls back to a full encode.
- **Our version:** each scene in `timeline.json` is rendered once into a cache file (our "preview file"). A draft =
  render the scenes that are new or changed + join every scene file with `ffmpeg -c copy` (smart render: no
  re-encode) + the soundtrack. All scene files use identical settings, so the copy always works.

## What Remotion itself offers (docs read 4 Dec)

- `--frames=A-B` (CLI) / `frameRange: [A, B]` (`renderMedia`) renders only those frames, inclusive; the file holds
  only that range ([frames option](https://www.remotion.dev/docs/options/frames),
  [renderMedia](https://www.remotion.dev/docs/renderer/render-media)).
- `muted: true` renders no audio. Audio-only renders (`codec: "wav" | "mp3" | "aac"`, `imageFormat: "none"`)
  produce just the soundtrack ([exporting audio](https://www.remotion.dev/docs/audio/exporting)); measured here, the
  whole 26-minute soundtrack takes about 4.5 minutes, and it runs alongside the scene renders.
- Remotion Lambda does exactly this split-and-join for its own renders, and keeps video and audio apart while
  joining because AAC audio can't be joined in pieces without clicks
  ([faster Lambda](https://www.remotion.dev/blog/faster-lambda)). That's why we render picture per scene and sound
  once.

## The procedure (every draft)

Run inside the Remotion project (the League video base with `src/psych/` dropped in, see
`valorant-goat/projects/psych-edit/README.md`). Tool: `scene_render.mjs` (copy in
`/mnt/project-files/psych-video/tools/`, source on branch `claude/project-thread-vb2fet`,
`projects/psych-edit/tools/`). Put it in the Remotion project root.

1. Make the change where it belongs: the cut list (`seq_draft92.py` or its successor), a graphic clip, a voice take.
2. Re-run the planner as usual. It rewrites `src/psych/timeline.json` and copies media into `public/_local`:
   `PSYCH_VO=draft-v9/vo10 PSYCH_SEQ=seq_draft92.py python3 plan_psych9.py <remotion dir>`
3. See what will render (takes a second, renders nothing):
   `node scene_render.mjs --cache /mnt/project-files/psych-video/render-cache/half --out out/draft.mp4 --dry-run`
   It prints "Cached: N. To render: M scenes" and lists each scene to render with its frames. **If M is much bigger
   than the fix, stop and find out why before rendering** (usually: the drawing code changed, or a shared clip was
   re-rendered).
4. Build the draft:
   `node scene_render.mjs --cache /mnt/project-files/psych-video/render-cache/half --out out/draft.mp4 --scale 0.5 --crf 28 --max-minutes 100`
   It renders only the listed scenes, re-renders the soundtrack only if any sound placement changed (alongside the
   scenes), joins picture and sound with `-c copy`, and checks the frame count equals the timeline ("OK"). With `--max-minutes` it stops cleanly before the 2-hour
   background limit; run the same command again and it carries on from the next scene.
5. Save the timeline beside the render (`draft-v9/render/timeline-<draft>.json`) and keep `out/draft.scenes.json`
   (written next to the output: every scene's frames, key and whether it was re-rendered this time). Then the usual
   QA gate and `qc.py --render`.

### When the length changes

Nothing extra to do. A scene's cache key is what it shows (visual, in-point, tag, subtitles, fades, its length,
the media files' fingerprints, render settings, drawing code), **not** where it starts. When line 12 is re-recorded
0.8 s longer, its scene is re-rendered at the new length, every later scene is reused unchanged and simply sits
24 frames later in the join, and the soundtrack is redone in one pass. This beats the older rule ("re-render from
that point on"), which would redraw everything after the change.

### The cache folder

`/mnt/project-files/psych-video/render-cache/<size>/` (`half` for drafts; `full` for 1080p, use `--scale 1 --crf 18`
and a separate folder):
- `v/<key>.mp4`: one silent H.264 file per scene, exact frame count. Shared by every thread and every draft.
- `a/<key>.m4a`: the soundtrack of one timeline (AAC 192k, encoded once).
- `*.part.*`: a scene that was being written when a run stopped; safe to delete, never used.

About 100 MB of scenes per half-size draft plus 39 MB per soundtrack; the 9.2 fill is 360 MB. Clearing old keys: any `v/` file not named in a recent `*.scenes.json` can go.

## Changing a delivered draft: swap one scene on the finished video (the ONLY allowed way)

Once a draft has gone to ay, that file is the **master**. Every scene ay didn't flag is locked: its frames stay byte
for byte as ay saw them. To change a flagged scene, make the new scene as its own short file (render just that
scene, or cut it from footage) and drop it onto the master, like replacing one clip on a CapCut or Premiere
timeline. Nothing else is rendered or re-encoded.

Tools (in `/mnt/project-files/psych-video/tools/`):
- `swap_scene.sh MASTER.mp4 SCENE NEW.mp4 OUT.mp4`. SCENE is the first-last frame in MASTER (inclusive), or
  `line:<id>[,<id>]` with `TIMELINE=<timeline.json>` and `OFFSET=<the master's first frame in the timeline>` (24000
  for part 2 of 9.2). NEW at the same length: the master's sound is copied byte for byte. `LENGTH=new` keeps NEW's own
  length: everything after moves, and the sound becomes master before + NEW's sound (or silence) + master after.
  `SOUND=new` uses NEW's sound at the same length. It writes `OUT.swap.json` (what was copied, what was re-encoded).
- `check_swap.py MASTER OUT FIRST-LAST [--shift N] [--offset F] --png proof.png`: the proof. It decodes both files,
  checks every frame outside the scene (same decoded bytes, or the dB of the few re-encoded ones), checks the sound
  outside the scene, and draws a before/after frame plus a strip of every second (grey = identical, amber =
  re-encoded next to the scene, teal = the new scene). Exit 1 if any frame outside the scene is under 50 dB or the
  sound outside it moved.

How it works: a compressed video can only be cut cleanly at a keyframe. The tool cuts the master at the last
keyframe before the scene and the first after it, keeps both outer pieces as they are (stream copy), and re-encodes
only the middle piece: the new scene plus the handful of untouched frames between the scene and those keyframes,
near-lossless (x264 CRF 8, measured 54 to 56 dB, which nobody can see). Then it joins the three pieces.

Measured on the delivered 9.2 part 2 (13:20-26:30, 23,703 frames). Proof images and numbers are in `swap-proof/`.

| Swap | Took (swap + proof check) | Outside the scene |
|---|---|---|
| Los Ratones (lines 35-37, 572 frames) replaced by the 9.1 graphic | 9.5 s + 78 s | all 23,131 frames identical, sound byte-identical |
| DRX: The Rise scene (448 frames) whose cuts fall between keyframes | 5.3 s + 78 s | 23,206 identical, 49 re-encoded next to it (lowest 54.4 dB), sound byte-identical |
| Line 29's scene made 2.1 s longer (236 to 300 frames, new sound) | 25 s + 74 s | 23,308 identical and moved exactly 64 frames, 159 re-encoded (lowest 56.0 dB), voice lag 0 samples after the change |
| Part 1's very first scene (311 frames) with its own sound | 24 s + 78 s | 23,500 identical, 189 re-encoded (lowest 63.4 dB); sound before the scene identical, after it re-encoded in place |
| Part 2's last scene (end card, 90 frames) | 14 s + 78 s | all 23,613 identical, sound byte-identical |

All five outputs decode with ffmpeg's strictest error checking (`-xerror -err_detect explode`). The Los Ratones swap
was a test, not a delivery: which version is the approved one is the draft thread's call.

Rules:
- A delivered draft is never re-rendered or rebuilt to change one part. Swap the scene on the master, run
  `check_swap.py`, and attach its proof image to the delivery. Any frame outside the fix list under 50 dB fails it.
- Several fixes: swap them one after another (each output is the next master), and check each one.
- Before the first delivery of a new cut, build it with `scene_render.mjs` (above). After that, swaps only.

## Rules for threads

From the tutorial study (`EDITING-LESSONS.md`, 4 Dec):
- **Story lock before polish:** a section's graphics are polished only after its script and voice are agreed;
  editors work in passes so later changes don't undo finished work.
- **Locked scenes:** once ay has seen a draft, every scene ay didn't flag is locked; change only flagged scenes with
  `swap_scene.sh` and prove it with `check_swap.py`.
- **Remotion makes scene files; the cut list + ffmpeg is the timeline.** Tune a graphic through its own data, never
  through shared drawing code (that redraws every scene).
- **Every graphic is a pure function of the frame:** no CSS animation or transition, seeded random only.
- **Review like a viewer:** the joined draft at 1.5x from contact sheets, fix the boring spots; a cut is our call, named, with the
  longer version kept (`rules/ALL.md`, "Decide, don't ask").


- Never run `npx remotion render` on the whole psych composition for a draft. Use `scene_render.mjs`. A full
  1080p final only when ay's notes on the draft are all in, and even then into `render-cache/full` with `--max-minutes`, so it resumes.
- The dry run comes first, and the delivery message says how many scenes were re-rendered and how long it took.
- Keep scenes one-shot-per-segment as the planner makes them; the tool refuses a timeline with gaps or overlaps.
- Don't change `PsychDraft.tsx`, `Overlays.tsx` or `theme.ts` for a one-scene fix: any edit there invalidates every
  scene (on purpose: the look changed). Put scene-specific drawing in the graphic clip or the segment's data.
- The planner's freeze stills (`public/_local/freeze/*.png`, the last frame of a graphic that runs out) are made
  once and never refreshed. If you re-render a graphic that gets a freeze, delete its png first.

## Tests (4 Dec)

All on the 9.2 cut (`draft-v9/render/timeline-9.2-final.json`, 145 scenes, 26:30, half size), in a cloud
container with 4 CPUs, cache on the shared folder. The 9.2 build is in `render-cache/builds/`.

| Test | Rendered | Wall time | Check |
|---|---|---|---|
| First fill of the cache (every scene + soundtrack) | 137 scenes (8 came from the 1-minute test) | 41 min | 47,703 frames, OK |
| Same, done the old way by the other thread | whole video in 4 chunks | about 2 h | |
| Picture fix: line 1b's footage starts 20 s later | 1 scene (258 frames) | **20 s** | 47,703 frames, OK |
| Length fix: line 2 re-recorded 1.5 s longer | 1 scene (618 frames) + soundtrack | **4 min 38 s** | 47,748 frames (+45), OK; at 10:00 the picture is identical to the old cut 45 frames later and the voice is exactly 1,500 ms later |
| 1-minute piece vs a normal `npx remotion render` of it | | | every frame at the same position (boundary frames checked at -1/0/+1), sound lag 0 |

Checked against the other thread's own 9.2 render of the same timeline: every 10th frame of all 26:30 compared,
mean 43 dB, no frame under 30 dB (same picture; the difference is encoder noise). The sound was **not** the same:
that render was made in 4 chunks and joined, and each join added AAC padding, so its voice runs 43 ms late at
0:30, 85 ms from 8:00, 128 ms from 13:36 and 171 ms from 20:12 to the end (its audio is 0.17 s longer than its
picture). Joining finished files with sound inside them drifts; this tool never does that. If a chunked render is
ever needed, join the pictures and lay one soundtrack over them.

Where the time goes in a fix: about 6 s to bundle the project once, then the scene itself (graphics about 25
frames a second at half size, footage similar), then 2 to 3 s to join 145 files. The soundtrack (4.5 min) runs only
when a sound placement changed. A future speed-up, not built: render the music beds with ffmpeg and only the voices
and clip sound in Remotion, per chapter.

## 9.9 (6 Dec): sound fades and switchable variants
- Music beds can carry `fadeIn`/`fadeOut` (frames). plan_psych9.py gives every bed that starts right after a clip `fadeIn = SOUND_FI` (default 45 = 1.5 s), so music comes back under the voice slowly (ay 16:17).
- That change touched PsychDraft.tsx (audio only). The picture code is frozen in `src/psych/PsychDraft.picture-v99.tsx`; build with `--code "src/psych/PsychDraft.picture-v99.tsx,src/draft/Overlays.tsx,src/theme.ts"` so the picture cache stays valid. If the picture code ever changes, change it in both files (that is a full render).
- seq_draft99.py switches: `PSYCH_VAR=all` (or black,reason,facts,cs,unit,l40) builds the recommended answers to ay's open calls. 9.9 = none, 9.9R = all. Script: scratchpad build99.sh pattern (plan, scene render, copy).
