# ay-video-rules: live rules

Read at the start of any thread that loads `anthropic-skills:ay-video-rules`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Section 7, graphics
- **Hero moments (ay 14 Dec: "a balance between hero frames and regular stuff").** A hero is a one-off set piece
  built for one beat (the psych Rift map and chess board), as opposed to charts, cards, footage and interviews.
  Measured: MOCH's Chovy video has 10-12 (about 12% of its 46 min, one every ~4 min, heaviest in the cold open, one art
  set at most chapter turns, the last one calling back the first); Jxmy's Luka video has 4 showpiece data animations
  (about a third of 16 min, one every 3-4 min, footage between). Psych 12.12 had 2 full heroes, both inside 2:25-4:00.
  Plan heroes in the beat sheet: at least one per chapter, on that chapter's key reveal, never two back to back, about
  10-30% of the runtime, and the last one calls back the first. Built with `anthropic-skills:ai-motion-shot-prompts`.
  Measure it on every council (`anthropic-skills:video-council`, hero count).

## Section 8, footage and clips
- **Practice clips get the screen check too (ay 15 Dec 17:45).** A practice or test clip is checked line by line like a
  draft: every line that names an outcome or a moment ("they went on to lose this game") cuts to that moment in the
  game on that line. Missing footage goes into the one batched download ask before the build. Clip audio never stops
  dead at a picture cut: casters and crowd carry on about 1 s under the next shot and fade, with the music coming in
  under them.
- **The number one rule: every shot matches its line (ay 14 Dec 22:45: "that is the #1 rule. Match the script";
  "gameplay on screen with no context is a rule out ... I don't know how many times I have to say it").** Before any
  draft, every footage or gameplay segment is checked against the exact words said over it: the picture shows the
  thing the line names, at the moment it is named. Gameplay with no context (a player walking to lane, a random fight
  under a line about something else) never goes in, however short; use the matching interview, B-roll or a graphic
  instead. A named play is shown from its start (the line that says "teleports into the base" shows the teleport),
  never only from its last seconds. Psych 12.15 broke this twice: 6 s of a player walking to lane under a line about
  what he was trying to do, and a famous base push shown only from the final seconds while the line named the
  teleport that started it.
- **Full 1080p, every frame, and a source list for every clip (ay 19 Dec 20:58: "We want the whole video 1080p ... we
  should have at least made one 1080p draft to refer back to, or just save the clips so that you could just
  re-download them").** Psych 12.21 went out as a 1080p file where only 53% of the frames were really 1080: the rest
  were the half-size draft upscaled, because the drafts were built from 960 proxies and half-size scene renders, and
  nobody kept the path back to the full-size originals. From now on:
  1. Every clip cut for a video gets a line in `<video>/footage/SOURCES.csv` the day it is cut: clip file, source URL,
     start and end in the source, and the path of the full-size original (PC path and shared-folder path). A proxy or
     a half-size cut names the file it was made from. Nothing is deleted from the PC before the video ships.
  2. Hero graphics and Blender shots render at 1920x1080 from the start; drafts may be half size only as a downscale
     of a full-size master that is kept.
  3. Early in the build (first full draft), render one true-1080p test of the whole video and check it: every frame
     comes from a 1920 source (no upscale), with a per-frame report. Fix anything that fails before the final draft.
  4. The final draft is never an upscale, in whole or in part. If a source can't be found at full size, say so to ay
     before the build, with the shot and its time.
- A named play can carry narration over its build-up and then hand over to the casters for the payoff (ay: "we can
  talk over the clip and then switch to casters"); `gameplay-clip-editing` section 3 has the timing.

## Compactions (15 Dec)
- The saved ay-video-rules skill is longer than 20,000 characters, and after a compaction Claude Code re-attaches a
  skill cut at that length: sections 12, the pre-delivery checklist and the lookup table are gone. Until the slimmer
  version in the weekly batch is uploaded, load `anthropic-skills:ay-video-rules` again with the Skill tool before any
  delivery that comes after a compaction, and tick its pre-delivery checklist from that fresh load.
