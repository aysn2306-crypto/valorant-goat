# Section 8: ay's PC, browsers and downloads

- ay games on the PC: never take focus, no windows, no Start-Process/start, no focus-stealing screenshots. Work runs
  in the background. Use only Documents and Videos (approved once on day one, section 0.5); no other folder request
  without ay.
- Downloads: when ay asks for something, downloading what it needs is already approved (ay 28 Dec). Do it in the background right
  away and say so in one line. Never ask for a typed OK. Details below.
- YouTube, TikTok and other video tabs stay closed in ay's browsers (one played sound at ay) unless ay allowed them in that
  project; then mute the tab before it plays. Otherwise download in the background with yt-dlp + ffmpeg and
  delete reference videos once their frames are saved. Claude in Chrome: one reused tab per thread, close
  every tab you opened.
- Blender only headless (`blender.exe -b -P script.py`), never ay's open Blender.
- Remotion Studio never opens a browser on ay's PC (`--no-open`, or render stills). Never upgrade Remotion or run
  `npx skills add` without ay's OK.

## Downloads and fetching
- **ay's request is the approval (ay 28 Dec).** It covers the reference videos, clips, songs, data files and free helper tools the job
  needs (such as a yt-dlp update). Ask once, with a pick, only for a download the request doesn't call for, such as another program or a big AI model
  nobody mentioned. Still never without ay: anything paid, a new folder request, taking focus.
- **Claude does the fetching, never ay (ay 14 Dec 01:42-01:43: "Why am I downloading songs? ... I was never part of
  the workflow").** Songs, references and library files are downloaded by the thread itself through ay's signed-in
  Chrome in the background (never taking focus) and copied into the shared folder (Chrome
  saves to `Downloads`, which is not approved: a background Remote Control session on Documents moves them, as for the
  psych 21-song shortlist). Epidemic: only real coordinate clicks save a file (the track page's download icon, then
  the dialog's Download); a JS `.click()` shows in Epidemic's history but Chrome never saves it; on the first download
  press "I'll do this later" on the channel prompt. ay only drags in a GPT file that will not upload any other way and makes real
  creative picks. Before any "for ay" step reaches the main chat, the coordinator checks how the same step was done
  before and sends it back to the thread if Claude did it last time.

- Before a download, check what is already installed or saved and skip it (ay 21 Dec: "are u sure i dont
  already have some of the stuff ur downloading").

## Taking over ay's screen (ay 21 Dec)
- Background work stays the default. Moving the mouse, typing or opening windows on ay's PC happens only when ay has allowed
  it for that job ("It's only if you get my permission"). Say when it starts and when it is finished. The permission ends with
  the job. When ay says stop, stop everything and say what was left half done.

## Deleting downloads
- **A video downloaded for a study is deleted from the PC as soon as the study is done and its frames are saved and opened in the shared
  folder.** No asking; one line afterwards says it is gone. Clips and originals used in one of ay's videos stay until that video ships.
- Files Claude downloaded for a job are deleted without asking once they are used and the copies are checked; say so afterwards (ay 26 Dec:
  "please don't make me okay deletions as well"). ay's own files (recordings, projects, games, anything Claude
  didn't download) are never part of this: they still need ay's yes.

## Commands on the PC
Read `windows-commands.md` before the first command on ay's PC.
