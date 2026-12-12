# rea-video (vendored copy) and how we use it

`upstream/` is an unmodified copy of [JuneYaooo/rea-video](https://github.com/JuneYaooo/rea-video) at commit
`79840bd201216ffa040a9ac93d4eaf1a0cda0266` (10 Dec 2026), Apache License 2.0 (`upstream/LICENSE`, `upstream/NOTICE`).
Only the code, the agent skill, the setup scripts and the English docs are copied; the sample videos and translated
READMEs are left out to keep the repo small. Nothing in `upstream/` has been changed.

## What it is

A free command-line tool that breaks a video into shots and writes, for each shot, how it was probably made (filmed,
AI video, 3D, code-drawn, still with a move), its cut timing, key frames, colours, the voice/music/effects stems with
sound-effect times and music BPM, a `report.html` for people and a `VIDEO.md` folder an agent can read in layers.

## How we run it

No video model. The optional external video model is never configured here; Claude checks the uncertain shots by
looking at the frames (`review` / `apply-review`).

```bash
python3 -m venv ~/reaenv
~/reaenv/bin/pip install "projects/video-tools/rea-video/upstream[ocr,asr]"
~/reaenv/bin/rea-video prefs lang en
~/reaenv/bin/rea-video decompose clip.mp4 -o out/clip --lang en --ocr-lang en
~/reaenv/bin/rea-video review out/clip          # writes review_tasks.json + review_answers.json
# Claude opens out/clip/storyboard.jpg and shots/*.jpg, fills review_answers.json, then:
~/reaenv/bin/rea-video apply-review out/clip --by claude-vision
```

First run downloads about 450 MB of models (sound separation, speech, speaker). In the cloud sandbox the OCR and face
models are blocked by the network allowlist, so on-screen text is not read there; it works on a normal PC.

## Where it fits

Use it as a fast first pass on a reference clip (30 to 60 s): voice line timings, a first sound-effect time list, a
palette per scene and cropped key frames. Do not trust its shot cuts or its "how it was made" call on heavily
animated, one-camera pieces without a Claude look; see the test notes in the project's shared folder
(`tools-research/rea-video/`).
