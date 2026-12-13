# edit-engine: what was tested (13 Dec 2026)

Cloud container, 4 CPUs, Node 22.23, ffmpeg 6.1.1, Remotion 4.0.544, the pre-installed headless shell under
`/opt/pw-browsers` (found by `scene_render.mjs` on its own). The project was copied to a scratch folder (`/tmp/ee`,
node_modules linked) and run from there, so nothing depends on the repo path.

## 1. Test media and plan

```bash
bash demo/make_media.sh          # 2 voice lines (3 s tones), a 3 s test video with its own 880 Hz sound, a 20 s 220 Hz bed
python3 plan.py demo/cut.json
```
```
5 scenes (2 clip, 1 graphic, 2 talk), 286 frames = 9.53 s, 2 music bed(s), 1 duck(s)
MISSING MEDIA: none
FOOTAGE THAT WOULD FREEZE (held on its last frame): none
```
Timeline: L1 graphic 0-97 (voice L1), C1 gameplay clip 98-142, C2 talking clip 143-187, L2 talk in two shots
188-236 (test video b-roll) and 237-285 (number card). Beds: 0-97 and 143-285 (starts at 3.267 s in the track, where it
stopped, with a 1.5 s fade in after the clip). Ducks: [[143, 45]].

## 2. Dry run, then the first build (half size)

```bash
node tools/scene_render.mjs --dry-run --out out/draft.mp4
node tools/scene_render.mjs --scale 0.5 --crf 28 --out out/draft.mp4
```
```
[0.0s] 5 scenes, 9.53 s. Cached: 0. To render: 5 scenes, 286 frames (9.5 s of video). Soundtrack to render.
[0.0s]   render #0 L1 (graphic) frames 0-97 at concurrency 1 -> ea33c99d173fc3a62031
[0.0s]   render #1 C1 (clip) frames 98-142 at concurrency 2 -> b026c2e5d21cc8d71c46
[0.0s]   render #2 C2 (clip) frames 143-187 at concurrency 2 -> b1898e0eedfbd0b9cac5
[0.0s]   render #3 L2.1 (talk) frames 188-236 at concurrency 2 -> a27cf0935a2ddabb2960
[0.0s]   render #4 L2.2 (talk) frames 237-285 at concurrency 1 -> 73e30f474fbe5ae7dc3c
[12.9s] bundle ready, composition 286 frames
[16.1s] soundtrack rendered in 3.2 s
[18.9s]   done #0 L1 (98 frames) in 6.0 s
...
[34.8s] joined in 0.1 s -> out/draft.mp4: 286 frames (timeline 286) OK
[34.8s] TOTAL 0.58 min, rendered 5 scene(s), reused 0
[34.8s] removed bundle /tmp/remotion-webpack-bundle-UWKPqK
```
Frames checked by eye (frames 60, 120, 165, 210, 270): bars with the accent on the narrated bar, the name tag on the
gameplay clip, subtitles on the talking clip, b-roll, the number card. No mosaic frames reported.
Remotion prints a "Detected differing memory amounts" notice in this container; it is harmless.

Sound, RMS per band in each part (dB; 220 Hz = music bed, 880 Hz = clip sound, 440/550 Hz = the two voice lines):

| Part | music 220 | clip 880 | voice 440 | voice 550 |
|---|---|---|---|---|
| L1 graphic (1.0-2.5 s) | -45 | -53 | **-32** | -43 |
| C1 gameplay clip (3.5-4.6 s) | **-61** (no bed: floor) | **-32** | -53 | -49 |
| C2 talking clip (5.9-6.2 s) | **-55** (ducked, about -9 dB) | **-32** | -53 | -50 |
| L2 talk (7.5-9.0 s) | -45 | -50 | -43 | **-32** |

So: no music under the gameplay clip, the bed ducked under the talking clip, full under the voice.

## 3. Change one scene: only that scene renders

Changed the name tag text of C1 in `demo/cut.json`, then:
```bash
python3 plan.py demo/cut.json
node tools/scene_render.mjs --dry-run --out out/draft2.mp4
node tools/scene_render.mjs --scale 0.5 --crf 28 --out out/draft2.mp4
```
```
[0.0s] 5 scenes, 9.53 s. Cached: 4. To render: 1 scenes, 45 frames (1.5 s of video). Soundtrack cached.
[0.0s]   render #1 C1 (clip) frames 98-142 at concurrency 2 -> d32e89648c8916ea7899
[3.0s] bundle ready, composition 286 frames
[6.6s]   done #1 C1 (45 frames) in 3.6 s
[6.8s] joined in 0.1 s -> out/draft2.mp4: 286 frames (timeline 286) OK
[6.8s] TOTAL 0.11 min, rendered 1 scene(s), reused 4
```

Length change: L1's voice replaced by a 4 s take (1 s longer):
```
5 scenes (2 clip, 1 graphic, 2 talk), 316 frames = 10.53 s, 2 music bed(s), 1 duck(s)
[0.0s] 5 scenes, 10.53 s. Cached: 4. To render: 1 scenes, 128 frames (4.3 s of video). Soundtrack to render.
[6.0s] soundtrack rendered in 3.4 s
[10.1s]   done #0 L1 (128 frames) in 7.5 s
[10.2s] joined in 0.1 s -> out/draft3.mp4: 316 frames (timeline 316) OK
[10.2s] TOTAL 0.17 min, rendered 1 scene(s), reused 4
```
Every later scene was reused and simply sits 30 frames later; the soundtrack was redone in one pass.

## 4. Swap a scene on the delivered file

`out/delivered.mp4` = the first build. The new C1 scene file from the cache dropped onto it:
```bash
TIMELINE=src/timeline.json bash tools/swap_scene.sh out/delivered.mp4 line:C1 render-cache/half/v/d32e89648c8916ea7899.mp4 out/swapped.mp4
python3 tools/check_swap.py out/delivered.mp4 out/swapped.mp4 98-142 --png out/swap-proof.png --label "Demo swap: C1 tag changed"
```
```
swapped frames 98-142 (45 frames) -> 45 frames; copied untouched: 0-97 and 143-285 of the master;
re-encoded near-lossless: 98-142 (scene + 0 frames before, 0 after, to the nearest keyframes); master sound copied byte for byte
frames out 286 (expected 286); took 0.8 s -> out/swapped.mp4
{ "identical_frames": 241, "reencoded_frames": 0, "frames_under_50db": [], "sound_stream_bytes_identical": true, ... }
wrote out/swap-proof.png          (exit 0)
```
Every scene file starts on a keyframe, so on a scene_render build a swap re-encodes nothing outside the scene.

## 5. The checkers on the result

```bash
K=/mnt/project-files   # or the repo's kit/ folder
python3 $K/skills/refresh-12dec/tools/voice_gaps.py out/swapped.mp4 src/timeline.json
python3 $K/skills/refresh-12dec/tools/footage_freeze.py out/swapped.mp4 src/timeline.json
python3 $K/psych-video/overnight-9dec/tools/music_map.py src/timeline.json
```
```
voice windows: 2, median short-term loudness while talking -29.7 LUFS, flag under -35.7 for 1.5s+
0 flag(s)                                               (exit 0)
1 freezes in the render, 0 inside footage               (exit 0; the freeze is the finished bars graphic)
start  end      event     where         verdict
0:03.27 0:04.77 GAP 1.5s  under clip:C1 clip hole (ok if a hype clip)
```
All three read the engine's timeline. `voice_gaps.py` now counts `graphic` segments with a voice too (it only knew
`talk`). Limit found: on a 10 s demo with two voice lines, muting one line did not flag, because the voice level is a
median over the spoken windows and short-term loudness uses 3 s windows. It needs a real-length draft to judge.

## 6. Clean up

`scene_render.mjs` deletes its `/tmp/remotion-webpack-bundle-*` folder at the end of every run (`--keep-bundle` to
keep it); after the four runs above none were left. `npx tsc --noEmit` passes on `src/`.

## 7. Draft checkers on the drawn graphics (13 Dec, cold start round 2)

A fresh clone of main, `kit/` taken from the kit branch, `bootstrap.sh --pack` into an empty folder, then this demo in a
work copy (`npm ci` 6 s, render 33 s). `plan.py` now also writes `lines.json` from each item's `"text"`.
```
qa_gate.py --timeline src/timeline.json --media-root public --render out/draft.mp4 --script SCRIPT.md --out qa/draft-1
media root (from --media-root): public          (without the flag: "auto-detected: <work copy>/public")
G0 2 graphics in the timeline (2 drawn in Remotion)
T4 Empty-open check measured 2 graphics          G2 L1: 99 frames scanned, L2.2: 49 frames scanned
S1 Screen text read on 4 frames                  G1 FAIL for L1 and L2.2 until REF-REGISTRY.csv has their rows
3 FAIL, 3 WARN (exit 1)
```
With a REF-REGISTRY.csv row for `L1` (side-by-side file present, frames_opened filled) its G1 FAIL went away. Without
`--render`: G0 FAIL. With an empty `--media-root`: a C1 FAIL for each of the 3 clips. A script without `**L1.**` lines:
W1 FAIL "0 lines parsed".
```
bash tools/script-screen-check/run.sh out/draft.mp4 src/timeline.json lines.json public/_local/vo /tmp/ssc --words sphinx
Graphics checked: 2 in the timeline (2 drawn in Remotion); numbers said over a graphic: 2; EMPTY runs: 2
0 flags
```
The same run with "70 percent" in place of "61 percent" in `lines.json`: 1 NUMBER flag on L1, "graphic never shows it
(reads 35, 42, 61)". Before this change both tools skipped every drawn graphic. `line_sheets.py ... lines.json` made a
sheet with each line's words under its frames.

## 8. A graphic type the checkers don't name, on the Piper scratch voice (13 Dec, round 3)

Fresh clone of main plus the kit fallback, `bootstrap.sh` into an empty shared folder, a work copy of edit-engine:
```bash
pip install piper-tts
python3 $P/tools/scratch-vo/scratch_vo.py demo/script-scatter.md --out demo/media/scratch-vo
engine: piper (en_GB-alan-medium); 3 lines, 3 voiced, 0 unchanged; 10.5 s of scratch voice, 2.38 words a second
python3 plan.py demo/cut-scatter.json
5 scenes (1 clip, 2 graphic, 2 talk), 382 frames = 12.73 s ... SCRATCH VOICE ...
node tools/scene_render.mjs --scale 0.5 --crf 28 --out out/draft.mp4      # 41 s
```
The voice model downloaded from Hugging Face on the first run (about 3 s); the second run voiced 0 lines (unchanged).
`--engine espeak` also worked (9.4 s of voice). qa_gate: "3 graphics in the timeline (3 drawn in Remotion)", G1, T4,
G2 and OCR on L1 (bars), L2 (scatter) and L3.2 (number); a REF-REGISTRY row for L2 cleared its G1; V0 WARN (scratch
voice); "Short mode (timeline is 13 s, under 90 s)", and a script with no heading still FAILs W1. script-screen-check:
"3 drawn in Remotion: L1 bars, L2 scatter, L3.2 number", 0 flags. hold_check: 3 runs measured, 0 flags, exit 0.
