# Section 8: ay's PC, browsers and downloads

- ay games on the PC: never take focus, no windows, no Start-Process/start, no focus-stealing screenshots. Work runs
  in the background. Use only Documents and Videos (allowed once on day one, section 0.5); make no other folder request.
- Downloads: get what the job needs in the background right away and say so in one line. Don't add an ask of our own. Details below.
- YouTube, TikTok and other video tabs stay closed in ay's browsers (one played sound at ay) unless ay allowed them in that
  project; then mute the tab before it plays. Otherwise download in the background with yt-dlp + ffmpeg ("Deleting downloads" below). Claude in Chrome: one reused tab per thread, close
  every tab you opened.
- Blender only headless (`blender.exe -b -P script.py`), never ay's open Blender.
- Remotion Studio never opens a browser on ay's PC (`--no-open`, or render stills). Never upgrade Remotion or run
  `npx skills add` there.

## Downloads and fetching
- **No approval needed for a free download the job needs (ay 28 and 29 Dec):** reference videos, clips, songs, data files, helper tools (such as a
  yt-dlp update). Prefer what needs no new program on ay's PC. Paid things are asked first (`rules/ALL.md`, "Decide, don't ask").
- **A PC session may itself want a typed OK from ay before it downloads.** That is its own safety check: only ay's typing counts, a relayed yes doesn't.
  Don't go round it. Put the whole batch in one list with sizes, send ay the link and the exact words, and do the rest of the work meanwhile.
- **Claude does the fetching, never ay (ay 14 Dec 01:42-01:43: "Why am I downloading songs? ... I was never part of
  the workflow").** Songs, references and library files are downloaded by the thread itself through ay's signed-in
  Chrome in the background (never taking focus) and copied into the shared folder (Chrome
  saves to `Downloads`, which is not shared with us: a background Remote Control session on Documents moves them, as for the
  psych 21-song shortlist). Epidemic: only real coordinate clicks save a file (the track page's download icon, then
  the dialog's Download); a JS `.click()` shows in Epidemic's history but Chrome never saves it; on the first download
  press "I'll do this later" on the channel prompt. ay only drags in a GPT file that will not upload any other way and makes real
  creative picks. Before any "for ay" step reaches the main chat, the coordinator checks how the same step was done
  before and sends it back to the thread if Claude did it last time.

- Before a download, check what is already installed or saved and skip it (ay 21 Dec: "are u sure i dont
  already have some of the stuff ur downloading").

## Taking over ay's screen (ay 21 Dec)
- Background work stays the default. Moving the mouse, typing or opening windows on ay's PC happens only in a job where ay
  said to use the screen ("It's only if you get my permission"). Otherwise don't ask for it: find the background way. Say when it starts and when it is
  finished; it ends with the job. When ay says stop, stop everything and say what was left half done.

## Deleting downloads
ay, 31 Dec, on 21 GB of old study videos: "That should always be a rule in my projects, that we delete stuff after we've gathered the reference frames". Every project.
1. **Fetch only what we need.** Look first without a download (`kit/tools/yt_preview_frames.py`), then take the seconds, not the video:
   `yt-dlp --download-sections "*m:ss-m:ss" --force-keyframes-at-cuts`. The whole file only when the job needs all of it or the site won't give
   a part, and say why; then cut out the parts we use and keep only those. One batch a job, one download at a time; transcripts, frame reading and encoding run in the cloud (ay 1 Jan: go easy on the PC).
2. **Keep a list while downloading:** each file, its size and the job. Only files on such a list, or in a folder only our downloads go to, count as ours.
3. **Save, then check:** the frames, notes and clips we need are in the shared folder and open there. Being copied is not enough.
4. **Delete our download the same day,** without asking (ay 26 Dec: "please don't make me okay deletions as well"), half-finished parts and proxies too.
   A job that isn't done that day says in its HANDOFF.md what is still on the PC and when it goes.
   A PC session may want ay's own typed yes for a permanent delete, and a passed-on quote doesn't count (31 Dec). Don't go round it: it puts the files in one `_to-delete_<date>`
   folder, and ay gets one ask, with the size and the exact word to type. The best moment is the message ay types there for the download: one yes for both.
5. **Say how much space came back,** measured before and after, in one line.

Clips and originals used in one of ay's videos stay until that video ships. ay's own files (recordings, projects, finished videos, games, anything
Claude didn't download) are never part of this: they need ay's yes. Not sure whose it is: leave it and name it.

## Commands on the PC
Read `windows-commands.md` before the first command on ay's PC.
