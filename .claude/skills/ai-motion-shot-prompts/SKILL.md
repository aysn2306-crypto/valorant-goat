---
name: "ai-motion-shot-prompts"
description: "Plan and prompt a motion-graphic, documentary or Blender shot for ay's videos the Zane Hoyer way: references, look gate, beat table, build in code, self-check, save the prompt. Use for any new animated shot or style."
---

> Lives in the repo at `.claude/skills/ai-motion-shot-prompts/`: load it as `ai-motion-shot-prompts` (the saved `anthropic-skills:ai-motion-shot-prompts` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/ai-motion-shot-prompts/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# ai-motion-shot-prompts

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos; the pack carries them at the same paths (refs delta-03). Copy the method, not the content.

## Live rules
What is newer than this file is in `rules/ai-motion-shot-prompts.md` of this repo and wins over it. Read it with the skill, from `main`:
`git -C <clone> show origin/main:rules/ai-motion-shot-prompts.md` (no clone: the same path on raw.githubusercontent.com, repo
`aysn2306-crypto/valorant-goat`). If it can't be read, say so in the first reply. New rules go there, not here.

Built 12 Dec 2026 from a study of Zane Hoyer's 8 newest videos (frames, transcripts and his 6 public prompt docs):
`/mnt/project-files/video-research/zane-hoyer/STUDY.md`, board `ZANE-REFERENCE-BOARD.jpg` (bundled here as
`<skill>/references/images/ZANE-REFERENCE-BOARD.jpg`; open it with Read), prompts in `prompt-docs/`. `<skill>` is this
skill's folder (the "Base directory" shown when it loads). The study folder travels in the project's reference pack.
Load with `ay-video-rules` and the video's own skill. ay's rules win where they differ (no strike-through text,
no sound effect unless ay asks for one by name and never one picked unheard, pro reference frames for every graphic, locked scenes, Opus 5.6 only).

## Who does what (Zane's split, his words)
- Claude: everything that is BUILT: motion graphics in code (Remotion for us), Blender scenes, tracking, storyboards,
  beat tables, and writing reusable prompts. Graphics, hero 3D and tracking all on Opus 5.6 high, never Fable (ay 21 Dec).
- GPT Astra: a 2D picture with no real reference, and a listen when the sound is the point; little else, its usage is small (31 Dec). ay has
  GPT-6.3 Astra on Plus (Work mode). It passed our 12 Dec test (`video-research/zane-hoyer/ASTRA-VERDICT.md`) as a pointer, never as proof; packs and Chrome use as in ay-project-workflow 8b and `gpt-tandem`.

## Steps for a new shot or style
1. References: what does the line mean, and what picture acts it out? Only then search, `video-research/` and INDEX.md first. A reference goes in when it does
   that job where it was used, by the words said over it (`video-reference-study`, section 1: the card and the four checks), not because it looks good or is lying there.
   One that passes is copied as a whole (the Rift still, "I'm actually proud of you for that one": recipe `psych-video/draft-v9/vfinal/round-129/rift-still/RECIPE.md`).
   Nothing passes: 3 searches, 20-60 minutes, then "nothing yet". Zane's frames in `video-research/zane-hoyer/frames/` are one source.
2. Folder the agent reads: `style-refs/`, `assets/` (real photos, real source pages), `brand-kit/`, and a
   `MOTION-STYLE.md` that Claude writes once "for its future self" from the refs.
3. Write the asset list first, then gather real files (real photos, real pages, the map image) so nothing is drawn
   from memory.
4. Beat table before building: time, narration words, the ONE hero on screen, any on-screen text, the word each
   moment lands on. Creative choices are ours (`rules/ALL.md`, "Decide, don't ask").
5. Look gate: render a still of every beat (Remotion renderStill, or quarter-size Blender test stills) and compare it
   with the reference frames before animating. For Blender: checkpoints with test stills, never a full render before those pass.
6. Build in code, a pure function of the frame. Motion numbers from his prompt: heavy objects spring 0.9-1.2 Hz damping
   0.55-0.8; UI pops 2.0-2.6 Hz damping 0.38-0.5; text rises 0.4-0.6 em and un-blurs 8-22 px over ~0.9 s ease-out-expo,
   stagger 30-90 ms; the camera never stops dead, it drifts on in the direction it will go; transitions are designed
   match cuts, not crossfades between unrelated shots.
7. Self-check: stills of every beat and frame runs of every camera move; 2 rounds of "top 5 things that look fake,
   cluttered, unreadable or jerky", fix, re-render only what changed. Then our side-by-side vs the pro reference.
8. Save the winning chat as a prompt: ask Claude to write one reusable prompt from the whole conversation, store it
   next to the video's refs, and add a line to INDEX.md.

## Screen rules from his documentary prompt (they fit ours)
- One idea per narration line, one hero on screen, everything else dims.
- Every phrase appears once: shown on a real document or typed, never both, never repeated.
- Body text on documents is soft grey lines that read as paper, not words people try to read.
- If it can't be read on a phone in one second, it's too small or too much.
- Moments land on the spoken word: a red circle draws round the quoted words as they're said; a stamp lands on the beat.

## Shot ideas that fit a stats channel (frames on the board)
Source page with the quote circled; stamp on the beat; year card over a dark map with one pin and a name tag; photos
flowing into a diagram; dots forming the curve; typed quote on black when no clip exists; B&W freeze with a small
caption; a tag or ring tracked onto the player being named; Blender data shots from his cinema prompts (glass bar chart
with one gold bar, "1 in 10" crowd, timeline rail, versus split, map route trace).

## Character art (e.g. the Shaco dialogue video)
1. Lock one base portrait per character (our pick, beside its reference); every other image is an edit of it, with the base description pasted
   word for word and only the face/pose line changed.
2. Make and check an emotion sheet (about 8 expressions) per character before the video, saved as files.
3. A beat row per dialogue line (speaker, emotion, what the face and hands do, why) is the image request; specific
   beats, never "happy".
