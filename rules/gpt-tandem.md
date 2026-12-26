# gpt-tandem: live rules

Read at the start of any thread that loads `gpt-tandem`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## GPT has fixed jobs (ay 26 Dec: "GPT gets a bit more involved everywhere", "I just have its usage sitting there and wasted")
These steps are part of the work, not an extra. A thread that skips one says so in its report, with the reason. ay is never the messenger: Claude puts the
files in the private library, sends, reads and checks (the skill, sections 1 to 3).

| When | GPT's job | What it gets |
|---|---|---|
| A new reference is picked (graph, edit, 3D shot, game animation) | Watch it and write how it moves: what appears when, easing, holds, sound | the clip, not only stills |
| Songs are being chosen | Listen to every candidate under the narration and rank them | candidates as files, a reference bed, ay's words on songs that failed |
| A mix is ready | Listen to all of it: drops, level against the voice, clip endings, dead air | the whole draft in parts, the sound numbers |
| A graphic or animation is built | Compare ours with its reference in motion and list the differences | both clips |
| A draft is ready, BEFORE ay sees it | Watch the whole thing cold and list what a viewer would notice, against ay's taste page | the draft in parts, the script, ay's last notes |
| A script is ready | Read it as a fan: where it drags, what a fan would laugh at, what is unclear | script, primer, ay's words |
| Icons, backgrounds, effects, thumbnails, picture pages | Make them from real references | the reference pictures |
| Blender or Roblox motion | Watch the test render or recording beside the real move | both, several angles |

- GPT doesn't decide the ranking, the facts, the title or anything ay has locked. Data graphs stay in our own code: its pictures can't be animated or re-timed.
- Two or three questions that matter beat twenty. One job per chat.

## The prompt
- Audio: tell GPT to decode every audio file to a WAV FILE on its side first and to open with a line saying which
  files it really heard and for how many seconds. Its audio tool drops a PIPED WAV (FFmpeg writes placeholder header
  lengths); a WAV saved to a file plays (GPT's own test, 13 Dec). Its 12.12 song ranking rested on 15-40 s per track.
- Restate ay's complaint in ay's words in every follow-up prompt: GPT falls back to the old mood brief (14 Dec: asked
  to replace a cold-open song ay called "weird... like Pink Panther", it first offered sneaky jazz, the mood ay hates).

## 2b. Pictures with every image, look, location or video ask (ay 14 Dec: "words isn't enough... you're underselling it")
- NEVER send GPT (ChatGPT, Codex, any image or video model) a words-only prompt for an image, a look, a location, a
  character, a thumbnail or a video. Every such ask carries REAL reference images, uploaded by Claude in ay's Chrome:
  real photos, game screenshots (the actual court, map, arena or item), top-creator frames of the look we want. Words
  only say what to take from each image. A words-only GPT image prompt is a bug, not a draft.
- Gather them first, as files in the shared folder: at least 3, numbered,
  one line each on what to copy from it. Open every one yourself before sending (ay-video-rules: look at the pictures).
- They go in the library with the job. If that route is down, upload them in the NEW chat's composer from ay's Chrome: Claude in Chrome's `upload_image` on the composer's file
  input, or a `DataTransfer` of `File`s built from the image bytes and a `change` event. Check the thumbnails show in the composer before sending.
- REAL PEOPLE (likeness, ay 14 Dec): any image of a real person (a player's face or body for a cartoon or character,
  a thumbnail) is built from SHARP STILL PHOTOS found on Google Images (official headshots, media day, press photos),
  sent as images. Never from a written description, never from blurry frames grabbed out of game video. Before ay sees
  the result, make a side-by-side of GPT's image next to the real photo and check the likeness yourself; list the
  differences, fix with a follow-up that carries the photo again.

## GPT and music sites
- GPT can browse a music library (Epidemic) and read tags, but it can't hear previews there (13-14 Dec). An ear pick
  needs the songs as files in the library; the thread downloads them itself (`ay-project-workflow`, section 8).

## Added 14 Dec
- **No judging pack without the reference (ay 15 Dec 18:25).** Every GPT pack that asks GPT to judge or pick
  (sound, music, edits, graphics) puts the reference clip(s) next to ours: the top creator's clip or the reference the
  graphic was built from, with its timestamps and what to listen or look for. GPT first says what the reference does
  (where the sounds sit, what kind, how loud against the voice), then judges ours against it and says how to apply it.
  Candidates come from what the reference does, never from a library search by name (the 15 Dec Epidemic SFX pack broke
  this and was dropped). Same method as the Jxmy and MOCH sound studies. If the reference file was deleted after a frame
  study, put its re-download in the one batched download ask before building the pack.

## One whole-file pass before the last recording session (21 Dec)
- Send the complete draft with picture and sound and a fixed question list: slow starts, badly timed subtitles, repeated
  points, music against picture. Ask for times. Check every claim on the file before acting on it, since some will be wrong.
  Music alone is not enough to judge music.

## Files GPT keeps (replaces the "standing set" of 23 Dec and the packs ay dragged in)
- The library repo holds them. The say-back test from 23 Dec stays: after a big change to the library, the first job asks a few questions whose answers are only in the
  pictures or the sound, and a wrong answer means nothing else counts yet.
- Projects that still have a ChatGPT Project with numbered picture pages in its Sources can keep using it until those pages move to the library.
- Picture jobs: say "give those files to the image tool as image references and tell me if it really got them". Compare the result with the real thing
  side by side before ay sees it, and list for ay what GPT saw.
- A click on Send sometimes does nothing: look, then click once more.
