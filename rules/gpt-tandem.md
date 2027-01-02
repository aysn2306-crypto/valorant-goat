# gpt-tandem: live rules

Read at the start of any thread that loads `gpt-tandem`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Use GPT wherever it makes the result better (ay 31 Dec 16:19: "don't get too stingy on GPT", "I just want the best thing possible")
Usage is no reason to hold back (this replaces a "spend little" rule that stood for a few minutes the same day). The steps below are part of the work. A thread that skips one
says so in its report, with the reason. ay is not the messenger: Claude puts the files in, sends, reads and checks (the skill, sections 1 to 4), sound too (section 2b).

- **A real reference comes before a GPT drawing** (ay 31 Dec: "it's actually something real ... there's proof that it would actually work"). Look for one first; nothing fits: GPT draws it,
  Claude builds and moves it, like the chains. **Data graphs stay with Claude,** and so does finding references.
- **At its limit** (the model menu says until when): do other work, say what GPT hasn't done yet, and go back when it resets (`send_later`). Never press Upgrade or Add credits: buying is ay's to say.
- Stuck, or a call that matters a lot? Ask GPT for a second opinion, after writing down your own.

| When | GPT's job | What it gets |
|---|---|---|
| A new reference is picked (edit, 3D shot, game animation) | Watch it and write how it moves: what appears when, easing, holds | a frame sheet with the time on every frame |
| Songs are being chosen | Listen to every candidate under the narration and rank them | candidates as files, a reference bed, ay's words on songs that failed |
| A mix is ready | Listen to all of it: drops, level against the voice, clip endings, dead air | the whole draft in parts, the sound numbers |
| An animation or scene is built (not a data graph) | Compare ours with its reference in motion and list the differences | both as frame sheets, same moments |
| A draft is ready, BEFORE ay sees it | Watch the whole thing cold and list what a viewer would notice, against ay's taste page | the whole draft as frame sheets with times, the script, ay's last notes |
| A script is ready | Read it as a fan: where it drags, what a fan would laugh at, what is unclear | script, primer, ay's words |
| An important 2D picture, icon, background or effect with no real one to use | Draw it from real reference pictures | the reference pictures |
| Blender or Roblox motion | Watch the test render or recording beside the real move | both as frame sheets, several angles |

- GPT doesn't decide the ranking, the facts, the title or anything ay has locked. A data graph as a picture can't be animated or re-timed.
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
- They are on the Project's pages, or go into the NEW chat's composer the same way (the skill, section 2). Check the thumbnails show in the composer before sending.
- REAL PEOPLE (likeness, ay 14 Dec): any image of a real person (a player's face or body for a cartoon or character,
  a thumbnail) is built from SHARP STILL PHOTOS found on Google Images (official headshots, media day, press photos),
  sent as images. Never from a written description, never from blurry frames grabbed out of game video. Before ay sees
  the result, make a side-by-side of GPT's image next to the real photo and check the likeness yourself; list the
  differences, fix with a follow-up that carries the photo again.

## GPT and music sites
- GPT can browse a music library (Epidemic) and read tags, but it can't hear previews there (13-14 Dec). An ear pick
  needs the songs as files; the thread downloads them itself (`ay-project-workflow`, section 8).

## Added 14 Dec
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

## The folder GPT works from (ay 30 Dec: "you can't really work with GPT unless it has enough to work with")
- Before GPT makes anything for a video, its ChatGPT Project holds the references, our style and the current video. How to build and fill it: the skill, section 2.
  Claude puts every picture and text in. ay pastes nothing and drags nothing for those.
- League videos: Project "League videos", originals in the private library's `league/`.
- **The folder knows what we know, every day (ay 1 Jan: "you're constantly updating that with the video path and new script and everything", "It needs as much of an understanding there as we do here").**
  The first step of every GPT job, before the chat is opened: read `NOW` in the library and compare its date, script version and scene list with the video's newest `HANDOFF.md`. Behind: bring it up to date first.
  Whoever makes one of these puts it in the same day: a new script (file 21, whole, and the numbers in 20), a draft or a finished scene (our best frames), a reference that passed, a picture ay liked or turned down with ay's words.
  Old pages come out when new ones go in. Steps and the check at the end: the skill, section 2, "Keep it true".
- **GPT opens our repos itself, private ones too (tested 1 Jan).** Files for it, video with sound included, go to `gpt-library` and the ask names the path (the skill, section 1b). ay drags and clicks nothing.
- **The cold watch comes before the draft is sent, never after.** On 1 Jan it ended minutes after ay had watched the same draft, and it held seven of ay's complaints. It doesn't replace one question
  of our own: would a stranger understand every word and axis on screen? GPT missed exactly that.
- **A data graph passed to GPT comes back correct, not better (tested 1 Jan, one scene).** Code, counts and timing were right the first time, the idea was no stronger than ours. Give it a clear idea, not a weak one to save.
- **Texts that change live only in the library** (1 Jan). The Project's Sources hold pictures, `00_READ-FIRST` and a pointer; GPT reads `league/` on main itself, so one merged PR updates everything.
- **GPT builds and runs Blender by itself (tested 1 Jan).** It installed `bpy`, wrote the scene, rendered it and sent code that ran here first time, 6 and a half minutes. The idea beat ours, the look was cheap.
  So: GPT for the idea and a first scene, Claude for cloth, light, people, letters and the final render. Hand it our models and photos in the job's `parts/`. How it went: the library's `jobs/2027-01-01-line-79-three-goes/OUR-CHECK.md`.
- **One heavy job at a time (2 Jan).** Two halves of a 38 minute draft sent together used up the day before the second was done. A half takes about 15 minutes; short jobs after it (four 10 second pieces, two
  songs of 7 minutes, two pictures) still fitted in the same window. Ask about jumps and cuts without naming your own times: an answer that finds them by itself can be trusted.
- **Keep a listening ask small (2 Jan).** "Turn up every gap, look for repeated bars" made GPT run 500 commands on 14 minutes of sound and it ran out before the answer. The same kind of
  job with "listen once, about 80 commands at most, then write with what you have" took 12 minutes and came back whole. Repeated bars, levels and old voices we measure ourselves, free.
- **There is a weekly limit too (2 Jan).** After about six heavy jobs in two days ChatGPT said "out of usage until" a date six days off, for every project on the account. So the near-final
  draft comes first, and a part that will still be rebuilt isn't sent to be heard.
- **For a hero moment GPT draws its own idea first, then sees ours and has to choose (2 Jan).** It picked ours over its own, gave three faults with a fix each, and redrew our last frame as the target for light and material.
- First job after a big change is a say-back: questions whose answers are only in the pictures. A wrong answer means nothing it draws counts yet.
- "Something specific will always beat just references here and there" (ay 30 Dec): name the exact moment and the picture codes that fit it.
- **Never a loose chat (ay 31 Dec: "are you just starting new work chats that have no information?").** Every job, above all art and UI, starts in the ChatGPT Project that holds
  the files for that kind of work. No project for it yet: make one and fill it first. Art and motion each get their own project, because 25 files is the limit of one.
- GPT's first answer names the files it opened, says one thing it sees in each that no text says, and repeats the rules in its own words. Only then does it draw.
- One sample first, compared by code, before a set of anything. List for ay what GPT saw.
- A click on Send sometimes does nothing: look, then click once more.

## A YouTube link is not enough (tested again 29 Dec)
- GPT-6.3 Astra opened a YouTube link in its own browser and stalled at 0:00: no picture, no sound. Same result as 12 Dec. Give it a frame sheet with times, or
  the file itself where sound matters, uploaded from ay's PC (the skill, section 2b; tried with mp3s, not yet with a video). No file: Claude does the breakdown.
- In every video prompt: "If you can't open or play it, say so in your first line and stop." It did, and made nothing up.
- Claude writes and saves its own breakdown before reading GPT's, or the two can't be compared.

## GPT draws an idea for a moment with no reference: the steps (first used 30 Dec, golden road)
The skill, section 5, says when. This is how it went in about 25 minutes, for a hero picture only; a graph never starts this way.
1. Write what the picture must say in one line, and **every state it must show** (all there, last piece gone, middle piece gone). An idea that breaks in one state is out.
2. Four pages: our look with the moment's line, the real objects in sharp photos with a code each, what ay turned down in ay's words, three to six frames for the feeling with "take only this".
3. Say-back first: one detail per object that the label doesn't give. Then GPT's own six ideas, one line each, and its weakest.
4. One sample, then three more ideas. A second round for the best two only, with the faults listed per picture. Wording that worked: "a clean machined slab, not rock painted gold",
   "take the cliffs out", "camera low at the big end, looking back". Left alone, GPT drifts to a fantasy poster, a flat side view and glow.
5. The states last, as edits of the finished picture, and ask for everything unchanged to match pixel for pixel. Check that with a difference of the files: small changes stay.
6. Check objects against their photos side by side, the order and count, invented writing, and the picture at 400 pixels wide.
7. One numbered sheet with our pick. The one ay likes is the reference for the build: same camera, light and layout, our own models.
Learned the same day, when ay turned the first four down as lifeless and one as making no sense:
- **Say the picture in one sentence first, with the reason each thing is there.** "Why is that holding it up?" must have an answer before anything is drawn.
- **A big moment is a place:** ground, weather, a light source, people, and something to reach. Objects in an empty dark sky look dead, however well they're drawn.
- Give the rule before the broken state ("a trophy you didn't win is a stretch of road that isn't there"), then the edit. Both broken states came out right on the first try.
