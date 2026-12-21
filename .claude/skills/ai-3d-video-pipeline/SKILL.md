---
name: ai-3d-video-pipeline
description: "ay's standard 3D video pipeline (Chase AI method, cloud greybox): shot list, timed greybox from real frames, side-by-side, reference images, video prompt, 480p drafts and pickups. The greybox is a guide only, never the finished look. Use for any 3D shot, sports motion, Hoops Short, Shaco or League 3D insert."
---

> Lives in the repo at `.claude/skills/ai-3d-video-pipeline/`: load it as `ai-3d-video-pipeline` (the saved `anthropic-skills:ai-3d-video-pipeline` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/ai-3d-video-pipeline/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# ai-3d-video-pipeline

ay 14 Dec 2026: "it's not a test ... something that we should 100% implement ... it could even replace our Blender plan".
This is the standard for 3D in every project. Load with ay-project-workflow (and ay-video-rules for a video).
Tool: the repo's `kit/tools/greybox/` (shared folder `tools/greybox/` after bootstrap). Read its README.md, SPEC.md and
TEMPLATES.md before the first spec. Worked example: `video-research/sga-midrange/` (SGA pull-up, 14 Dec).

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/ai-3d-video-pipeline.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/ai-3d-video-pipeline.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ai-3d-video-pipeline.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

## Steps
1. Shot list first, in text (TEMPLATES.md 1): whole frames, exact total, camera where a crew could stand, what the
   greybox can't show. `node render.mjs spec.json --check`. Change things here first: it's the cheapest place.
2. Real motion? Frame-study it before keying (video-reference-study): one clean rep, 10-20 fps strips with a time on
   every tile, a timing table (pickup, feet off, set point, release, landing...). Downloads to ay's PC need ay's typed
   OK in the thread (one batched ask); clips land in `Documents\claude-downloads\<job>\`, get copied to the shared
   folder, and are deleted from the PC after the study.
3. Greybox: write the spec (mannequin keys from the timing table, ball keys, shots with src windows for slow motion).
   Render in the cloud (`render.mjs`, ~7 s for 9 s at 480p). Never on ay's PC, no C++.
4. Proof before anything else: `sbs_rep.py` real rep | greybox at matched action times, open it, list the measured
   differences honestly (lean, contest, hidden ball, flight worked out from heights). Show ay the sheet + MP4.
5. Finish (the greybox and `--look toon` are guides only, never shown as the finished look: ay 14 Dec called the toon
   render "horrific" next to Chase AI's result). Overlays on the final take: `finish.mjs overlay.json` (scorebug, stat
   card, captions in Remotion); every stat on a card has a real source line; copy-lint every caption. Routes:
   - FREE OPEN MODEL: `render.mjs --pass depth` + the cartoon character sheet into Wan 2.1 VACE on Modal
     (repo `docker/modal-wan-vace/app.py`; MODAL_TOKEN_ID/SECRET in the environment; Starter without a card = $1/month).
   - PAID "Chase finish": reference images in ChatGPT image gen via ay's Chrome (one job per image,
     TEMPLATES.md 3; a recognisable stylised CARTOON of the real player for analysis, never photoreal, no team logos or brand marks; ay 14 Dec), then the video prompt
     (TEMPLATES.md 4: @video1 = the greybox as position marks, "fresh performance between those marks"). Drafts at
     480p, two takes, `vidfix.py sheet` to find broken seconds, `vidfix.py ends` + a first/last-frame pickup,
     `vidfix.py splice` (frame count checked), upscale once. Any paid credits need ay's explicit OK in the main chat
     first; check free routes first (14 Dec: ElevenLabs free has no video; Kling free = 66 credits a month,
     watermark, no commercial use; Modal Starter is only $1 a month until a card is added).
6. Save what worked: the spec, overlay and prompts beside the study, an INDEX line, and the recipe in memory.

## Blender's place now
Greybox + finish replaces Blender for sports and motion shots (seconds to render, cloud only, timed from frames).
Blender (headless only) stays for hero product/device shots, logo idents and rigged character acting where exact
geometry matters, on Opus 5.6 high like all our work (never Fable, ay 21 Dec).
