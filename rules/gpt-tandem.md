# gpt-tandem: live rules

Read at the start of any thread that loads `anthropic-skills:gpt-tandem`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Section 2, step 2 (the prompt)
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
- Gather them first, as files in the shared folder (`<video>/gpt/<job>-refs/`, INDEX line): at least 3, numbered,
  one line each on what to copy from it. Open every one yourself before sending (ay-video-rules: look at the pictures).
- Upload them in the NEW chat's composer from ay's Chrome: Claude in Chrome's `upload_image` on the composer's file
  input, or a `DataTransfer` of `File`s built from the image bytes and a `change` event (the same way text sources go
  in, section 3). Check the thumbnails show in the composer before sending; ay does nothing for images. Only video and
  audio files go through a pack ay drags in (section 2).
- REAL PEOPLE (likeness, ay 14 Dec): any image of a real person (a player's face or body for a cartoon or character,
  a thumbnail) is built from SHARP STILL PHOTOS found on Google Images (official headshots, media day, press photos),
  sent as images. Never from a written description, never from blurry frames grabbed out of game video. Before ay sees
  the result, make a side-by-side of GPT's image next to the real photo and check the likeness yourself; list the
  differences, fix with a follow-up that carries the photo again.

## Section 3, talking to GPT in ay's Chrome
- GPT can browse a music library (Epidemic) and read tags, but it can't hear previews there (13-14 Dec). An ear pick
  needs the songs as files in a pack (section 2); the thread downloads them itself (`rules/ALL.md`, downloads).

## Added 14 Dec
- (ay 14 Dec) Images and text sources are uploaded by Claude in ay's Chrome (section 2b above); only video and audio
  files go in a pack that ay drags in, batched once per job.
