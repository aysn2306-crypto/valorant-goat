# gpt-tandem: live rules

Read at the start of any thread that loads `gpt-tandem`, after `ALL.md`. Where this file and the skill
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
  needs the songs as files in a pack (section 2); the thread downloads them itself (`ay-project-workflow`, section 8).

## Added 14 Dec
- (ay 14 Dec) Images and text sources are uploaded by Claude in ay's Chrome (section 2b above); only video and audio
  files go in a pack that ay drags in, batched once per job.
- **No judging pack without the reference (ay 15 Dec 18:25).** Every GPT pack that asks GPT to judge or pick
  (sound, music, edits, graphics) puts the reference clip(s) next to ours: the top creator's clip or the reference the
  graphic was built from, with its timestamps and what to listen or look for. GPT first says what the reference does
  (where the sounds sit, what kind, how loud against the voice), then judges ours against it and says how to apply it.
  Candidates come from what the reference does, never from a library search by name (the 15 Dec Epidemic SFX pack broke
  this and was dropped). Same method as the Jxmy and MOCH sound studies. If the reference file was deleted after a frame
  study, download it again before building the pack.

## One whole-file pass before the last recording session (21 Dec)
- Send the complete draft with picture and sound and a fixed question list: slow starts, badly timed subtitles, repeated
  points, music against picture. Ask for times. Check every claim on the file before acting on it, since some will be wrong.
  Music alone is not enough to judge music.

## Who hands over the files (ay 21 Dec 18:25)
- Try to hand GPT and Claude Design the files ourselves from ay's Chrome first. ay drags files in only where that fails. This wins over every
  older line that starts with ay dragging a pack in.

## A standing set in the ChatGPT Project's Sources (ay 23 Dec: "you don't need to attach any images because they're already going to be in the sources, and you can refer to the sources")
- This is the first choice for any project that asks GPT more than once, pictures included. It replaces "upload images in the composer"
  (2b) and the drag-in pack (section 2) for everything that stays the same between jobs. Real references stay a must (2b).
- Claude builds the set, ay pastes it into Sources once and again when it changes. After that Claude sends ONLY a prompt in a new chat of that
  Project, naming the source files to open. Tested 23 Dec: 8 of 8 questions about the pictures right, and GPT's image tool got the five
  named pages as picture references (its own word, and the drawn ball matched ours on a side by side).
- The set: numbered picture pages with labels on them, one text page with the date in its name, the facts and a file list. Plus holds 25 files a
  Project, so join pictures into pages. Give ay the folder path in a code block and the count, nothing else to do.
- A new set gets new names with date and time. Old files of ours come out without asking, once our own copies are checked: on the Sources tab a file's menu has "Select files", tick by
  name, check the list, "Delete selected". Keep our own copies.
- First job after a new set is a say-back test: questions whose answers are only in the pictures, "did you see it or read it?", compared with
  the truth. Wrong answer = no drawing.
- Picture jobs: say "give those pages to the image tool as image references and tell me if it really got them". Then compare the result with the
  real thing side by side before ay sees it, and list for ay what GPT saw.
- Files Claude can't put in Sources itself (23 Dec): Claude in Chrome opens no file:// page and no claude.ai page, and has no upload by file
  path. Text files go in by DataTransfer (section 3). A click on Send sometimes does nothing: look, then click once more.

## A YouTube link is not enough (tested again 29 Dec)
- GPT-6.3 Astra opened a YouTube link in its own browser and stalled at 0:00: no picture, no sound. Same result as 12 Dec. Give it the video as a
  file; the browser tools can't put a video in, so dragging that file into the chat is the one step ay does. No file: Claude does the breakdown.
- In every video prompt: "If you can't open or play it, say so in your first line and stop." It did, and made nothing up.
- Claude writes and saves its own breakdown before reading GPT's, or the two can't be compared.
