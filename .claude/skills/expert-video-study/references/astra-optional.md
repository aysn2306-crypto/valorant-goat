# Optional: GPT-6.3 Astra as a first-pass watcher (verdict 12 Dec 2026: PASSED, use as below)

ay has ChatGPT Plus; GPT-6.3 Astra is in ChatGPT's **Work** mode and watches video with sound. Tested 12 Dec in ay's
clutch project on a 42 s clip with a measured answer key (that verdict file stays in that project; the numbers
below are all you need):
- picture: 15 of 15 events within 0.5-1 s, every on-screen text word for word, two 13-digit counters exact, and 9
  real details our own key had missed;
- sound: every testable sound-effect hit within 0.5 s, music changes matched our level measurements;
- one small invention in ~150 lines (a timecode it had marked unsure). Light effort took 3 min 24 s for 42 s.
- A YouTube link alone does NOT work (it can't play it); the file must be attached.

## What it is for in an expert study
1. **Reading the screen**: item tooltips, rune pages, stat panels, stats-site tables, spec sheets, price cards. Frame
   sheet tiles are too small to read these (xPetu test); Astra reads them word for word with times.
2. **Shot log of a long video**: which minutes hold the build explanation, the tier list, the test rig, so you know
   which spans to read closely and pull stills from.
3. **Sound** matters less here than in editing studies, but it can say when a creator plays a clip or test sound.
It is a pointer and a reader, never the proof: every line you keep is confirmed by our transcript (captions/Whisper)
or a frame (`frames.py at`) before it goes in a note. Its raw answer is saved as `astra/<job>-raw.md`, marked UNCHECKED.

## The batch-folder method (one manual step for ay per job)
1. On the PC (Remote Control, background), cut the spans into clips: 30-60 s each, under ~50 MB, into
   `Documents\astra-inbox\<job>\`, with PROMPT.txt beside them. `scripts/astra_clips.py` does both.
   This needs the video kept on the PC (fetch.py --video, or --sections for just those spans).
2. ay opens ChatGPT > Work > GPT-6.3 Astra (Medium or High effort for clips over ~30 s), drags ALL the clips from
   that folder into one chat, pastes PROMPT.txt, sends, and tells the thread "sent". That is ay's only step: ask for
   it once per job through the main chat, with the folder path and the thread link.
3. The thread reads the answer (ay pastes it into the thread, or Claude in Chrome reads ay's ChatGPT tab if this
   project has it: read only, close any tab it opened) and scores it: each line gets USE (confirmed by transcript line / frame / onset check, with the file and second) or reject.
4. Delete the clips from astra-inbox after scoring. Plus usage caps for Astra are not known yet: keep clips short and
   few.

Clip times are clip times: astra_clips.py writes each clip's start in the source into PROMPT.txt and clips.tsv, so
add it back before citing a YouTube second.
