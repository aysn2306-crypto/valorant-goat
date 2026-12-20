# The PC part: download on ay's PC without bothering ay

YouTube is blocked from Claude's cloud containers (proxy 403), so listing and downloading run on ay's Windows PC.
That is ALL the PC does: list, download audio + page info (+ picture if asked), zip. Transcription, mining, claims and
the note run in the cloud (SKILL.md, step 5). Never install or run faster-whisper on the PC unless ay asks in words.

ay games on that PC: never open a browser, window or tab, never take focus. The scripts set BelowNormal priority
themselves and pass CREATE_NO_WINDOW to every child process. Never open YouTube in ay's Chrome or the built-in
browser pane (a tab once played sound at ay).

## Which route you have
| You are | Run commands with | Move files with |
|---|---|---|
| A cloud thread with ay's PC linked (Claude projects) | `start_remote_control` (folder: ay's Documents, exactly as `list_devices` lists it) with the instructions below | folder tools: `device_commit_files` (cloud -> PC), `device_stage_files` (PC -> cloud) |
| Claude Code running on the PC itself | your own shell, in the background | it's all local; transcription still goes to a cloud thread unless ay says otherwise |
| No PC at all | nothing: YouTube can't be reached | say so in the first reply; fall back to written sources (articles, transcripts ay pastes, official pages) and label the answer "not from videos" |

ay's Documents folder today is `%USERPROFILE%\Documents`. That is ay's PC, not a project setting: it is the same in
every project, but each project must have it APPROVED before folder tools or Remote Control can use it.

## First run in a NEW project (do this before the first batch; nothing here needs a project's history)
1. `list_devices`: is ay's Documents folder approved for this project? It should be: the setup thread's day-one
   request covers Documents and Videos (read and write). Never fire another folder request from this skill. If
   Documents is not approved, stop and tell the coordinator (main chat, with the thread link): the approval is ay's
   call, asked once through the coordinator.
2. Scripts on the PC: `device_list_dir` on `<Documents>\expert-video-study\scripts` and read its VERSION.txt
   (`device_stage_files`). If missing or older than this skill's `scripts/VERSION.txt`: copy the skill's `scripts/`
   folder into `/mnt/project-files/tools/expert-video-study-scripts/` (device_commit_files only takes files from the
   project's files folder), then `device_commit_files` each file to `<Documents>\expert-video-study\scripts\`
   (keep the `optional\` subfolder out; it is cloud-only).
3. Do steps 1-2 BEFORE Remote Control: starting Remote Control turns this thread's folder tools off, and they can stay
   off for the rest of the thread (12 Dec xPetu test).
4. Cloud side: run the Setup block in SKILL.md, then `cloud_whisper_check.py`. It must print PASS (route huggingface
   or pc-copy) before the first download batch. Hugging Face blocked = stage the PC model copy into the cloud (SKILL.md
   Setup, route 2), never Whisper on the PC.

## ay's OK (needed for every download batch)
Downloads onto the PC need ay's TYPED OK in the thread each time (a card tap doesn't count). ONE ask per batch,
through the project's main chat (the coordinator), with the thread link and the exact words. Example:

```
OK download 6 videos for the objection-handling study
```
Say in the ask: how many videos, which creators, audio only or with picture, about how many MB (audio ~0.25 MB a
minute after fetch.py shrinks it; 720p video ~5-10 MB a minute), that it runs in the background and deletes the
videos after, and that transcription happens in the cloud, not on the PC. Include `python -m pip install -U
"yt-dlp[default]"` in the same ask only if yt-dlp is missing or errors. Nothing else gets installed on the PC.

## Remote Control instructions (paste into start_remote_control, edit the <...>)
```
Background only: never open a browser, window or tab, never take focus (ay is gaming). Every python run already sets
BelowNormal priority and no console windows. Work only inside the Documents folder. Do NOT install or run any
speech-to-text (no faster-whisper, no whisper): transcription happens in the cloud.
S=%USERPROFILE%\Documents\expert-video-study\scripts
O=%USERPROFILE%\Documents\expert-study\<topic-slug>
1. python -m pip install -U --quiet "yt-dlp[default]"   (only if ay's OK included it, or yt-dlp errors)
2. python "%S%\find_videos.py" --channel @<handle> --limit 30 --match "<regex>" --out "%O%\list-<handle>.tsv"
   (repeat per creator; or --search "<words>"). Print the lists.
   A flat listing is newest first but has no dates; add --full if dates matter.
3. Keep only the videos ay OK'd: python "%S%\fetch.py" --out "%O%" --ids <id1> <id2> ... [--video]
   Audio + page info only (no captions: they 429 and stall the batch). Wait for "DONE" in %O%\fetch.log.
4. Only with --video: python "%S%\frames.py" sheet "%O%\<folder>\video.mp4" --every 3 --dedupe   (each video).
   KEEP video.mp4 for now: the sheets are too small to read tooltips and tables, so the cloud opens them first and
   then sends a second short Remote Control pass: frames.py at "<video>" 2:15 2:54 ... , zip again, delete the videos.
5. python "%S%\fetch.py" --out "%O%" --ids <same ids> --zip      (downloads nothing again; packs ONE light zip)
6. Print status.tsv, the zip path and size, and the last 20 lines of fetch.log. Then end the session.
```
Then `stop_remote_control` and `device_stage_files` the ONE zip (`<topic-slug>-light.zip`). It lands in
`/mnt/user-data/uploads/<folder>/...`; unzip it into `/mnt/project-files/knowledge/<topic-slug>/raw/` (each video
keeps its own `<date>_<id>` folder) and transcribe from there.
If the folder tools are gone after Remote Control ends, ask the coordinator for a thread that has the Documents folder
approved to stage the zip into the project's files folder. Plan for it: write the zip path in the RC report and in
HANDOFF.md.

## Rate limits and known errors
- YouTube captions: HTTP 429 after a few videos stalled a whole batch (12 Dec), so captions are OFF by default.
  `--captions` only for 1-3 videos or a non-English creator's own subtitles; it waits 45-70 s between requests and
  stops after two 429s.
- YouTube listings and audio: 8-16 s gaps (fetch.py's default) are fine for batches of ~15.
- yt-dlp errors about "n challenge", "signature", "JavaScript runtime" or missing formats: YouTube now needs yt-dlp's
  JS challenge solver. `python -m pip install -U "yt-dlp[default]"`; if it still fails, it needs Deno
  (`winget install --silent DenoLand.Deno`), which is a PC install, so it goes in ay's typed OK.
- Hugging Face (cloud, Whisper model download, once per container): anonymous downloads are shared by every cloud
  session and can be throttled, and some projects' clouds block it: use the PC model copy (SKILL.md Setup, route 2),
  then `--engine scribe`. Never Whisper on the PC.
- ElevenLabs Scribe (cloud): only with ELEVENLABS_API_KEY in the environment; free plan minutes are small, so keep it
  for when Whisper can't run.

## After the study
Delete every downloaded video from the PC once frames are saved (`video.mp4`, `span_*.mp4`), and the PC copies of the
audio once the zip is in the cloud. Transcripts, frame sheets and the note live in the project's own folder.
