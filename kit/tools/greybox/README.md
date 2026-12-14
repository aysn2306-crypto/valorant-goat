# greybox: the AI 3D pipeline's motion guide, in the cloud

Our standard 3D pipeline (adopted 14 Dec 2026), Chase AI's five steps with a free cloud renderer in place of his C++
kit:

1. **Shot list** in text (`TEMPLATES.md` section 1), checked with `node render.mjs spec.json --check`.
2. **Greybox**: `render.mjs` turns the shot list spec into a timed block and mannequin MP4. Three.js in the
   cloud's headless Chromium, the page clock stepped one frame at a time, JPEG frames piped to ffmpeg. A 9 s guide at
   480p renders in about 7 s. Nothing is installed on anyone's PC and there's no C++ toolchain.
3. **Reference images**: one job per image (`TEMPLATES.md` section 3), made in ChatGPT image generation.
4. **Video prompt**: the greybox marks position, size and timing, and the model gives a fresh performance between the
   marks (`TEMPLATES.md` section 4). This is the only paid step.
5. **Drafts at 480p**: fix only the broken seconds with `vidfix.py ends` and `vidfix.py splice`, then upscale once.

The greybox is only the guide: it never goes in a video. The look always comes from steps 3 to 5 (ay 14 Dec: the toon
render was "horrific" next to Chase AI's result). `--look toon` stays as a quick colour check of the blocking, not a
finish. `finish.mjs` puts the broadcast overlay kit (scorebug, stat card and captions in Remotion) on top of the final
video-model take.

## Files

| File | What it does |
|---|---|
| `render.mjs` | spec to MP4. `--check` (table plus whole frame and total checks), `--shot N` (one shot), `--look toon`, `--hud` (shot, frame, lens burned in), `--stills 0,24,48 --stills-dir d` (look check without a video), `--width/--height`, `--pass depth` (control video for the open video model) |
| `engine.js` | the page side: mannequin with two-bone leg IK and planted feet, named poses, ball dribbles, pickups and shot arcs (a parabola through a given apex), NBA court in metres, cameras with moves, follow and lens, shot `src` windows for slow motion and replays. Every frame is a pure function of its number |
| `poses.js` | named poses (stand, athletic, dribble_r/l, gather, pocket, set, release, follow, land, guard, contest). Add a pose here rather than in a spec when it will be reused |
| `vidfix.py` | `sheet` (contact sheet with times), `ends` (first and last good frames around a broken span, for a first/last frame pickup), `splice` (put a pickup in at whole frames, frame count checked) |
| `sbs_rep.py` | real rep next to the greybox at the same action time: the proof sheet before anything else is made |
| `finish.mjs` + `finish/` | overlays on the final take: scorebug, stat cards and captions (Remotion 4.0.544, `npm install` in `finish/` once) |
| `TEMPLATES.md` | shot list, greybox brief, reference image and video prompt templates, the pickup method |
| `SPEC.md` | the spec format |
| `examples/` | `smoke.json` (2 s test), `midrange-pullup/` (a 9 s mid-range pull-up timed from a real NBA rep: spec, 9:16 toon spec, overlay) |

## Setup and run

```bash
cd kit/tools/greybox && npm install            # three.js only; Playwright's Chromium is already in cloud containers
node render.mjs examples/smoke.json out/smoke.mp4 --hud
node render.mjs examples/midrange-pullup/spec.json out/guide.mp4
(cd finish && npm install) && node finish.mjs examples/midrange-pullup/overlay.json take.mp4 out/finished.mp4
python3 vidfix.py sheet out/guide.mp4 out/sheet.jpg --every 0.25
```

Outside the cloud, Playwright needs `npm install playwright && npx playwright install chromium` beside the tool.

## Timing a motion from a real person

The guide is only as good as its timing. Frame-study the real rep first (`video-reference-study` skill: 10 to 20 fps
strips of the rep, the time on every tile), write the timing table (`TEMPLATES.md` section 1), put each measured
moment on a key, then check it with `sbs_rep.py` and fix what differs before any image or video model is used.
Anything the frames can't show (a ball hidden behind the body, a flight that leaves the frame) is said on the sheet.
The player is a stylised cartoon of the real person, clearly illustrated analysis and never passed off as real footage
(ay 14 Dec: "it obviously has to be SGA", cartoon so it isn't a copy of a real clip). No team logos or brand marks.
Real clips are references only and never go in the final video.

## Open video model on Modal (free credit)

`docker/modal-wan-vace/app.py` runs Wan 2.1 VACE (Apache-2.0, not gated) on Modal with the depth pass as the control
video and a reference image (the cartoon character sheet) for the look. It needs `MODAL_TOKEN_ID` and
`MODAL_TOKEN_SECRET` in the cloud environment and the hosts api.modal.com and modal.com allowed. It prints the GPU
seconds and the credit each take used. A Modal Starter account without a card has $1 of credit a month.

## Third-party media

Real clips, frames and side by sides stay in the shared folder (`video-research/<study>/`), never in this repo.
