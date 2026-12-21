---
name: "ai-motion-shot-prompts"
description: "Plan and prompt a motion-graphic, documentary or Blender shot for ay's videos the Zane Hoyer way: references, look gate, beat table, build in code, self-check, save the prompt. Use for any new animated shot or style."
---

> Lives in the repo at `.claude/skills/ai-motion-shot-prompts/`: load it as `ai-motion-shot-prompts` (the saved `anthropic-skills:ai-motion-shot-prompts` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/ai-motion-shot-prompts/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# ai-motion-shot-prompts

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos; the pack carries them at the same paths (refs delta-03). Copy the method, not the content.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/ai-motion-shot-prompts.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/ai-motion-shot-prompts.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ai-motion-shot-prompts.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

Built 12 Dec 2026 from a study of Zane Hoyer's 8 newest videos (frames, transcripts and his 6 public prompt docs):
`/mnt/project-files/video-research/zane-hoyer/STUDY.md`, board `ZANE-REFERENCE-BOARD.jpg` (bundled here as
`<skill>/references/images/ZANE-REFERENCE-BOARD.jpg`; open it with Read), prompts in `prompt-docs/`. `<skill>` is this
skill's folder (the "Base directory" shown when it loads). The study folder travels in the project's reference pack.
Load with `ay-video-rules` and the video's own skill. ay's rules win where they differ (no strike-through text,
no sound effect unless ay asks for one by name and never one picked unheard, pro reference frames for every graphic, locked scenes, Opus 5.6 only).

## Who does what (Zane's split, his words)
- Claude: everything that is BUILT: motion graphics in code (Remotion for us), Blender scenes, tracking, storyboards,
  beat tables, and writing reusable prompts. Graphics, hero 3D and tracking all on Opus 5.6 high, never Fable (ay 21 Dec).
- GPT Astra: jobs that need WATCHING and LISTENING to footage (finding cuts, placing effects from a library). ay has
  GPT-6.3 Astra on Plus (Work mode). It passed our 12 Dec test (`video-research/zane-hoyer/ASTRA-VERDICT.md`) as a pointer, never as proof; packs and Chrome use as in ay-project-workflow 8b and `gpt-tandem`.

## Steps for a new shot or style
1. References: first search `video-research/` and INDEX.md for a reference we already saved that shows what ay
   describes and copy it as a whole (ay 12 Dec 18:52, "I'm actually proud of you for that one": the T584 Rift still
   reused the kounterlol0 TikTok map study `video-research/tiktok-map-anim/`; recipe
   `psych-video/draft-v9/vfinal/round-129/rift-still/RECIPE.md`). Then 3 searches per style, 20-60 minutes, saved into
   one named folder; open every frame with Read before using it. Pro references stay required; Zane's
   frames in `video-research/zane-hoyer/frames/` count as one source for documentary and tracked-graphic looks.
2. Folder the agent reads: `style-refs/`, `assets/` (real photos, real source pages), `brand-kit/`, and a
   `MOTION-STYLE.md` that Claude writes once "for its future self" from the refs.
3. Ask for the asset list first, then hand over real files (real photos, real pages, the map image) so nothing is drawn
   from memory.
4. Beat table before building: time, narration words, the ONE hero on screen, any on-screen text, the word each
   moment lands on. Ask ay only real creative questions.
5. Look gate: render a still of every beat (Remotion renderStill, or quarter-size Blender test stills) and compare it
   with the reference frames before animating. For Blender: checkpoints with test stills, never a full render unasked.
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
1. Lock one approved base portrait per character; every other image is an edit of it, with the base description pasted
   word for word and only the face/pose line changed.
2. Approve an emotion sheet (about 8 expressions) per character before the video, saved as files.
3. A beat row per dialogue line (speaker, emotion, what the face and hands do, why) is the image request; specific
   beats, never "happy".
