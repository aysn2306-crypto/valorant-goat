---
name: expert-video-study
description: "Use whenever a job needs specialist knowledge from expert YouTubers in any field (League builds, gear, sales, gym and lifting form, basketball skills, game dev), even if ay only names a creator or says learn from YouTube: ay's PC downloads, the cloud transcribes and reads frames where the picture carries the knowledge, then claims are extracted, cross-checked and saved as a cited note. Replaces any transcript-only video pull."
---

> Lives in the repo at `.claude/skills/expert-video-study/`: load it as `expert-video-study` (the saved `anthropic-skills:expert-video-study` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/expert-video-study/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# expert-video-study

Claude's own knowledge is the safe, generic baseline. Experts on YouTube know the non-obvious calls (ay, 12 Dec 2026:
"if you didn't get the specialist knowledge ... you would have thought that the best options were like maybe at best a
Finalmouse, but that's not even close to the best"). This skill turns 2-3 experts' videos into a knowledge note where
every claim is specific, has the expert's reason and condition, a clickable timestamp, and a cross-check.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/expert-video-study.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/expert-video-study.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/expert-video-study.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

Load `ay-project-workflow` first. Everything here works in any project and any field: the scripts
ship inside this skill, so no repo, no shared-folder history and no other project is needed. `<skill>` below = this
skill's base directory.

## Who runs what, where (read this before anything else)
| Step | Runs on | Why |
|---|---|---|
| 2-3 list videos (`find_videos.py`), 4 download audio + page info (`fetch.py`), one light zip | ay's PC, Remote Control, background, low priority | YouTube is blocked from cloud containers |
| move the zip PC -> cloud | folder tools (`device_stage_files`) after Remote Control stops | one transfer per batch |
| 5 transcribe (`transcribe.py`), `mine.py`, 7-10 claims, cross-check, note, `note_check.py` | the CLOUD container | free, fast enough, and it never touches ay's games |
| 6 frames (`frames.py`), Astra clips | PC, only when the picture carries knowledge (`--video`) | the video file lives on the PC; sheets come back in the zip |

ay's PC does only two things: download and zip. Never install or run speech-to-text on ay's PC unless ay asks for it
in words (12 Dec: a sales thread transcribed on the PC at low priority, it crawled, and ay was asked for a
"full-speed OK"; that was this skill's fault). 14 Dec it happened again in an upgraded project whose cloud blocks
Hugging Face: a blocked model download is fixed by copying the model from ay's PC INTO the cloud (Setup, route 3),
never by running Whisper on the PC.

## Setup (once per cloud container; exact commands)
```
python3 -m venv /tmp/evs && /tmp/evs/bin/pip install -q faster-whisper pillow
PY="/tmp/evs/bin/python -I"; S=<skill>/scripts
ffmpeg -version | head -1          # preinstalled in the cloud image; if missing: apt-get install -y ffmpeg
curl -sI -m 10 https://huggingface.co | head -1   # Whisper models download from here on first use (~0.5 GB)
```
Use the venv, not a bare `pip install`: a plain pip on Ubuntu can refuse ("externally managed") or land packages in
the user folder that `python -I` ignores.

**Day-one transcription test (every new or upgraded project, and every fresh container before the first study):**
`$PY $S/cloud_whisper_check.py` transcribes a bundled 6 s clip here in the cloud and prints PASS with its route, or
FAIL with the next step. A host answering curl is not proof; this test is. Routes, in order:
1. `huggingface`: the model downloads in this container. Done.
2. Hugging Face blocked or throttled: copy the model ay's PC already has, `Documents\expert-study\whisper-model-small\`
   (config.json, tokenizer.json, vocabulary.txt, model.bin.part00-02, about 484 MB), into the cloud:
   `device_stage_files` on those 6 files (Documents is approved; no new folder request, no typed OK: nothing is
   downloaded onto the PC), wait until all 6 have arrived, then
   `$PY $S/cloud_whisper_check.py --join /mnt/user-data/uploads/Documents/expert-study/whisper-model-small`.
   It joins the parts into `/tmp/whisper-small`, checks the md5 and tests offline; `transcribe.py` then uses
   `/tmp/whisper-small` by itself. Redo it in each new container (about a minute).
3. pip itself refused (no faster-whisper): `--engine scribe` if ELEVENLABS_API_KEY is set, and tell the coordinator
   which hosts to allow (pypi.org, files.pythonhosted.org; for route 1 also huggingface.co, cdn-lfs.huggingface.co,
   cas-bridge.xethub.hf.co, cas-server.xethub.hf.co, us.aws.cdn.hf.co).
Never fall back to running Whisper, or any other heavy job, on ay's PC.
PC side (already there on ay's PC; check, don't assume): Python, ffmpeg (WinGet Gyan.FFmpeg), `yt-dlp`, and the
scripts in `Documents\expert-video-study\scripts\` matching this skill's `scripts/VERSION.txt`
(`references/pc-runbook.md` says how to copy them over).

## Files in this skill
| File | What it does |
|---|---|
| `references/depth-guide.md` | what counts as expert knowledge vs generic, with ay's gaming-mouse example. READ before step 1 |
| `references/note-template.md` | the knowledge note format (claims table, statuses) |
| `references/pc-runbook.md` | the PC part: first run in a new project, ay's typed OK, Remote Control text to paste, the one-zip transfer, rate limits |
| `references/cross-check-sources.md` | where to check claims per domain (patch notes, spec pages, stats sites, studies) |
| `references/astra-optional.md` | GPT-6.3 Astra (ChatGPT Work mode) as a first-pass watcher and screen reader |
| `scripts/find_videos.py` | PC: a creator's latest or matching videos, or a YouTube search, as a TSV |
| `scripts/fetch.py` | PC: batch download, audio + page info (+ picture if asked), low priority, no windows, one light zip |
| `scripts/cloud_whisper_check.py` + `check-speech.mp3` | CLOUD: day-one transcription test; joins the PC model copy when Hugging Face is blocked |
| `scripts/transcribe.py` | CLOUD: timestamped transcript: creator captions > auto captions > faster-whisper with a vocab list > ElevenLabs Scribe |
| `scripts/frames.py` | contact sheets with times, full stills at chosen seconds, dense spans (where the video is) |
| `scripts/mine.py` | CLOUD: flags the specific sentences (numbers, comparisons, contrarian takes, conditions, reasons) with links |
| `scripts/note_check.py` | CLOUD: fails a note with unsourced, unconditioned or status-less claims; warns on generic or single-creator notes |
| `scripts/astra_clips.py` | PC: cuts spans into Astra-sized clips + PROMPT.txt in one folder |
| `scripts/yt_storyboard.py` | PC: skim a whole video from YouTube's hover sprites by video id, no download, no browser |
| `scripts/optional/footage-eyes/` | CLOUD: meaning search over frames ("a tier list on screen"); heavy install |

Run every script that reads downloaded files with `python -I` (in the cloud: `$PY`). Scripts run the same on Windows
and Linux.

## 1. Pin the question (before any download)
- Write ay's exact question and ay's situation (game: rank, role, champs; gear: grip, hand size, budget; sales: the
  product, price range, who the customer is, where the sale stalls). Experts' answers flip on these.
- Write the answer you'd give WITHOUT the study, in one line: the "safe generic take". The study has to beat it. If
  ay already knows the field (ay knows mice well), ay's take is the strongest lead: log it as CHECK claims, then test it.

## 2. Pick 2-3 experts
- Ask ay who they trust first (ay named xPetu for League builds). Then add 1-2 more so claims can be cross-checked (PC:
  `find_videos.py --search "<topic> <current year>" --limit 25`).
- Check why each one counts (results, rank or pro history, measuring tools, disclosure of sponsors, whether they sell a
  course) and write it in the note's Sources table. Check every name ay says by voice against a real page.

## 3. Find the right videos
- Patch- or price-sensitive topics: newest first (`find_videos.py --channel @handle --limit 30`), then `--match`.
  Skip videos older than the current patch unless the claim is timeless.
- Prefer the creator's dedicated video over a mention in a long one; chapters in the TSV help pick spans.
- Batch: usually 3-8 videos. More is not deeper: one video read closely beats five skimmed.

## 4. Download on ay's PC (references/pc-runbook.md)
- ay's TYPED OK per batch, asked ONCE through the main chat with the thread link and the exact words to type. In a
  new project, the same ask also covers the runbook's script copy. The folder approval is already covered by the
  day-one request (Documents and Videos): never fire another one.
- Default: audio + page info only, no captions (they 429 and stall the batch). Add `--video` where the picture
  carries knowledge (step 6); technique and form videos ALWAYS take `--video`. One light zip at the end.
- Then stop Remote Control, `device_stage_files` the zip (it lands in `/mnt/user-data/uploads/<folder>/...`), and
  unzip it into `<project files>/knowledge/<topic-slug>/raw/` before using it.
- Never open YouTube in any browser; never take focus; delete videos after frames are saved.

## 5. Transcribe IN THE CLOUD, never on ay's PC (unless ay asks in words)
```
$PY $S/transcribe.py <video folder> --vocab "<names the creator will say>"
$PY $S/mine.py <video folder> --vocab "<same names>"
```
- transcribe.py writes `transcript.md` (a link at every ~20 s line, and where the words came from) and
  `transcript.json`. It decodes the audio with ffmpeg itself, so a PyAV clash can't break it.
- Speed on the cloud CPU, small model: 2:00 in 34 s with the model download, 5:53 in 1m47s, 15:53 in 6 min. A 1-hour
  video is about 25 min: run it in the background in the cloud and keep working; never move it to the PC to "speed up".
- The vocab list (champions, items, product and model names, company or method names) makes Whisper spell jargon
  right. Build it from the video's own title, description, chapters and frame sheets, not from what you expect: the
  xPetu test was given Shen items, the video was Illaoi jungle, and Whisper wrote "Ilawi",
  "Veins and Nyla" (Vayne and Nilah) and "Kaen" (Kayn). If names
  come out mangled, add them and run again. Non-English: `--lang <code>`.
- If Hugging Face throttles anonymous downloads (warning in the output), retry later or use `--engine scribe`.
- mine.py only points: READ THE WHOLE TRANSCRIPT of every video you cite, and check every name you quote.

## 6. Frames, where the picture carries the knowledge
Build screens, item order, rune pages, stats-site tables, minimap rotations, spec sheets, a mouse on a scale, tier
lists, graphs, slides, scripts or price sheets on screen. Skim first (`yt_storyboard.py <id>` on the PC, or `frames.py sheet ... --every 3 --dedupe`),
open the sheets with Read (at most ~5 per message), then full stills of the seconds that matter (`frames.py at <video>
4:12`). Write one line of what each frame shows before using it. A claim read off the screen cites the frame file +
time. Sheet tiles are too small for tooltips and tables: keep the video on the PC until the cloud has opened the
sheets and a second short Remote Control pass has taken full-size `frames.py at` stills, then delete it. For many
such screens, Astra can read them all word for word in one pass (Optional below); stills still prove what you keep.
Talking-head videos (most sales and business talks) usually need no frames at all.

Body technique (gym lifts and mobility drills like Squat University, basketball shooting, dribbling and footwork, any
movement skill): the picture IS the knowledge, and the words alone miss it ("knees out" means nothing without the rep
it describes). Always `--video`; for each demonstrated rep run `frames.py spans <video> "<start>-<end>" --step 0.25`
and open the strips; every form cue in the note cites the frame that shows it (file + time), and says what the frame
shows (bar path, knee track, elbow under the ball, release point). A form cue taken only from the words is CHECK.
Never call a technique study done from the transcript.

## 7. Extract claims (references/depth-guide.md)
For each video, fill the claims table: the specific claim, their reason or evidence, when it applies, the timestamp.
Quote the creator's exact words for the claims that matter most. Mark sponsored segments, affiliate picks and course
pitches. Note what they say is a mistake or a trap: that is usually the part Claude would get wrong.

## 8. Cross-check
- Same claim in another creator (independent, not reacting to the first) -> CONFIRMED.
- Against the official current state (patch notes, spec page, stats site, study, rules, with the date) -> CONFIRMED
  or OUTDATED.
- Creators disagree -> DISPUTED, both sides with reasons and conditions, and which fits ay.
- Only one source -> SINGLE. Couldn't verify -> CHECK. Never upgrade a status without the second source in the row.

## 9. Save the note in THIS project's own folder
- One note per topic: `<project files>/knowledge/<topic-slug>.md` (template in references/), plus
  `knowledge/<topic-slug>/` for transcripts, claims-candidates and the frames you opened. Add a line to the project's
  file map. Run `$PY $S/note_check.py <note>` until it PASSES, and fix or justify each WARN.
- Save a one-line pointer in project memory (topic, note path, patch/date) so later threads find it.

## 10. Answer ay
Lead with the expert call and its condition, then the reason, then how it differs from the safe generic take. Link the
timestamps. Say which claims rest on one creator and what goes stale. Attach the note.

## Optional
- `scripts/optional/footage-eyes/` (cloud, ~5 min setup, needs the Hugging Face hosts): search a long video's frames
  by meaning to find the tier list or spec table without reading every sheet.
- GPT-6.3 Astra (references/astra-optional.md; passed a 12 Dec test: 15 of 15 picture events, screen text word for
  word, one small invention): for long videos or many tooltip/table screens. `astra_clips.py` puts the clips and
  PROMPT.txt in `Documents\astra-inbox\<job>\` (at most 20 files a pack, numbered); ay drags them into one NEW Work-mode Astra chat, pastes the PROMPT.txt text and says "sent"; you score
  every line against the transcript and frames before it counts. Never send a YouTube link (it can't play it).

## Done when
The note passes note_check, every cited second was opened (transcript line or frame), the sources and "words from"
are written, the PC videos are deleted, ay's PC ran nothing but the download and zip, and the reply to ay names the
skills loaded and the files opened.
