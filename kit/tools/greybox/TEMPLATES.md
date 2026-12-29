# AI 3D shot templates (shot list, greybox brief, reference image, video prompt, pickup)

The method is Chase AI's five steps (TikTok "GPT 6.3 Astra + C++ = Disgustingly Good AI Videos", 14 Dec 2026), with
our free cloud greybox in place of his C++ renderer. Fill them in this order and change things in the cheapest place:
text first, then the greybox, then images, and the paid video model last.

## 1. Shot list (text, before any code)

Prompt to start from (his wording, our fps):

```
Turn my idea into a shot list. Start with the table and wait before coding.

Idea: [one or two sentences]
Location, time and weather: [setting]
Subjects and their real sizes: [subjects, e.g. "guard, 1.98 m; ball 0.24 m; rim 3.05 m"]
Length: [seconds] at 24 fps. Number of shots: [count]

For each shot give the start time, end time, frame count, camera position, lens in mm, camera movement, action and
what the viewer learns.
Time the cuts in whole frames. Check that the total is exact.
Put the camera somewhere a crew could put it. Give large subjects a familiar object for scale. Flag what the greybox
cannot show, such as blowing snow.
```

Table (one row per shot; frames are whole numbers and each shot starts where the last one ended):

| shot | start f | end f | frames | seconds | camera position (m) | lens mm | camera move | action | viewer learns | greybox can't show |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 72 | 72 | 3.00 | sideline, 9 m out, 1.6 m high | 35 | slow push in | ... | ... | ... |

When the motion copies a real person (a pro's footwork, a lift, a swing), add a timing table from their frames first
and build the greybox keys from it (see `examples/sga-midrange/TIMING.md`):

| phase | real time from frames (s) | frame file | what the body does | greybox key t |
|---|---|---|---|---|

`node render.mjs spec.json --check` prints the table from the spec and fails on gaps, overlaps or a wrong total.

## 2. Greybox brief (what the spec must make clear)

```
Use simple shapes for blocking. Make the camera, cut timing, scale and direction clear. Keep the silhouettes legible
at a small size. Plan the cuts in whole frames. Give the body, head, and eyes separate motion when the action calls
for it.
```

Revise with notes in plain words ("make him twice his screen height", "push the camera 2 m closer in shot 3"), and
preview one shot with `node render.mjs spec.json out.mp4 --shot 3`.

## 3. Reference images (one job each, made in ChatGPT image gen in ay's Chrome)

One image per job: the character, the outfit, the place, the light, one prop. Upload order is the @image number.

```
A single wide photograph of [place], seen from [height and lens]. [One object] occupies [part of frame].
Leave [area] empty. The light comes from [source]. Describe what falls into shadow.
[Two specific surface details]. [Weather and visibility].
```

Character sheet for sports analysis: "Create an image. Style: stylised illustration with a painterly, soft-shaded 3D
look, like a still from a hand-painted animated short. Muted warm palette, clean simple shapes, not photorealistic.
Character: a clearly recognisable cartoon version of [player] for a sports analysis video: [build, height, hair,
facial hair, expression]. Plain [colour] kit with a small number [n], no team logos or brand marks. Full body in frame,
[pose], [view]. Setting: [place and light]. Wide 16:9." Then one follow-up per key pose in the same chat (same
character, same style), e.g. the set point of the jumper. The real player is drawn as a cartoon for analysis, never
as photoreal footage; real clips stay references.

## 4. Video prompt (the paid step; HappyWan, Seedance or any model that takes a video reference)

```
[GOAL]
A [length] film about [subject, action, outcome].

[REFERENCES]
@video1 gives the cuts, framing, camera travel, distances and major beats.
Use the rough shapes as position markers. Create natural new movement.
@image1 defines [subject and materials].
@image2 defines [other subject].
@image3 defines [location, weather and light].
Treat the figures as marks for position, size and intent. Give them a fresh performance between those marks.

[AUDIO]
List the few sounds that matter and when they enter.
```

Rules: the greybox is a set of position marks, not a skin. Never ask the model to keep the mannequin's motion
frame for frame (janky blocking comes back as janky motion). One camera move per shot.

## 5. Drafts and pickups (spend the least)

1. Draft at 480p first; make two takes and compare them on a contact sheet: `python3 vidfix.py sheet take.mp4 sheet.jpg`.
2. Only the broken seconds get redone: `python3 vidfix.py ends take.mp4 6.0 9.0 pickup/` writes the first and last
   good frames; generate a pickup from those two stills in the model's first/last frame mode.
3. Splice it in without touching the rest: `python3 vidfix.py splice take.mp4 pickup.mp4 6.0 fixed.mp4` (the frame
   count is checked against the base).
4. Upscale to 1080p only once the whole cut passed its checks.
