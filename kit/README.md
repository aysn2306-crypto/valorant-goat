# kit: our own video tools, ready for any new project

`kit/` holds the tools we wrote while making the Mister Poppins videos (checkers, the edit engine, voice tools,
reference study tools), so a brand new Claude video project gets every one of them from a fresh clone of this repo.
The tools are topic free where it mattered (the edit engine, the checkers); the rest still carry notes from the video
they were made for, which is how the skills describe them.

## The path rule

`kit/` mirrors the shared folder. A file at `kit/<path>` belongs at `/mnt/project-files/<path>`, because our
skills name tools by their shared folder path (for example `quality-bar/tools/qa_gate.py`,
`tools/script-screen-check/run.sh`, `psych-video/tools/scene_render.mjs`). Keep that: add a new tool under the path a
skill will name, and never move one without updating the skills that point at it.

Which copy to run: run the shared-folder copy (from kit); a skill's bundled copy in its `scripts/` is the fallback
only when the shared-folder file is missing. The two copies are kept identical: when a tool changes here, change the
copy in every `.claude/skills/<name>/scripts/` that bundles it in the same PR.

## Live rules live in `rules/`, not in kit

The rules that change week to week are in the repo's `rules/` folder (`rules/README.md`), read from `main` at the start
of every thread; the skills keep only the stable steps. `setup_check.py` section k checks that `rules/ALL.md`
and one `rules/<skill>.md` per skill can be read from `main`.

## Setting up a new project

```bash
git clone https://github.com/aysn2306-crypto/valorant-goat && cd valorant-goat
bash kit/bootstrap.sh --pack <private pack folder> --dst /mnt/project-files [--install-deps]
python3 kit/setup_check.py --dst /mnt/project-files      # writes /mnt/project-files/SETUP-CHECK.md
```
- `bootstrap.sh` copies every kit file to the same path under `--dst`, never overwrites (a different file already
  there gets the kit copy beside it as `<file>.from-kit`, listed at the end), and is safe to run twice. With `--pack`
  it unzips `starter.zip` (rules, know-how, index, voice guide, reference registry) and every `refs/*.zip` whose md5
  matches `refs/REFS-MANIFEST.md`, with `unzip -n`, and copies the pack's text files (START-HERE.md,
  PROJECT-INSTRUCTIONS.txt, memory/*.md, refs/REFS-MANIFEST.md, skills-batch/SKILL-BATCH.md) to `<dst>/handoff/`, and
  each `skills-batch/zips/<name>.zip`'s SKILL.md to `<dst>/handoff/skills-batch/<name>.SKILL.md`. It WARNs with every
  zip REFS-MANIFEST.md names that the pack lacks, and re-reads what it wrote after 10 s (the shared folder is a network
  mount). `--install-deps` pip installs the OCR packages (rapidocr-onnxruntime, opencv-python-headless) that qa_gate
  and script-screen-check need; every new container starts without them.
- `setup_check.py` checks the repo's skills in `.claude/skills/`, every kit tool at its path, Python modules,
  ffmpeg and node, key names (never values), the hosts we use (the data sites a gear video needs only WARN), the
  shared folder (free space, a write and re-read after 10 s), the starter and handoff files, and that every
  shared-folder path in KNOW-HOW.md exists (plus `know-how/check_router.py` and the folders each REFS-MANIFEST.md zip
  fills), and WARNs with the shared-folder text files that mention Gemini outside a ban line. FAIL lines are what to fix first.
  What it does not do: tools with argparse and light imports run `--help`, the rest only compile (`py_compile`,
  `bash -n`, `node --check`). It never runs check.py, ledger.py, qa_gate.py or the renderer on real input: the
  bootstrap skill's smoke tests do that.

## Third party media never goes in this repo

This repo is public. Images, video, audio, frames, transcripts of other creators' videos, ay's narration scripts,
ledger rows, notes, keys and anything with a personal path or address stay in the shared folder or the private pack.
Keys are read from environment variables (names like `ELEVENLABS_API_KEY`), never from files in the repo. Run
`grep -rn "Users\|@gmail\|sk-" kit/` before every commit that adds a tool.

## Tools

Setup: "none" means the Python standard library; the pip names are the ones to install when a module is missing.
Paths are relative to the shared folder (`/mnt/project-files`) once bootstrapped.

### League knowledge and the Rift map

| Path | What it does | Setup | Example |
|---|---|---|---|
| `league/README.md` | start here: how vision works by year, what wins games, what the data lacks | none | read it |
| `league/vision/ward_sight.py` | what a ward, champion or turret sees from a spot, on the game's own map file (2014 and 2015 maps) | numpy, pillow; `setup` once | `python3 ward_sight.py sees 2014 6110,4480 7450,3850` |
| `league/vision/frame_spot.py` | where on the map a gameplay frame, or a pixel in it, is | numpy, pillow, scipy | `python3 frame_spot.py fit 2014 frame.png --near 6600,3800` |
| `league/vision/rift3d.py` | the same map in 3D, lit only where the wards see | bpy, numpy, scipy, pillow | `python3 rift3d.py example-2014-final.json out.png` |

### Edit engine (start every new video's edit here)

| Path | What it does | Setup | Example |
|---|---|---|---|
| `edit-engine/` | Remotion project and planner: cut list to timeline, scene cache drafts, scene swap. See its README and TESTED.md | Node, `npm install` in a work copy | `python3 plan.py cut.json && node tools/scene_render.mjs --dry-run` |
| `edit-engine/plan.py` | cut.json (talk, graphic, clip, card) to `src/timeline.json`, music beds with ducking, media copied in | ffprobe | `python3 plan.py demo/cut.json` |
| `edit-engine/tools/scene_render.mjs` | renders only scenes not in the cache, soundtrack in one pass, joins with `-c copy` | Remotion 4.0.544 | `node tools/scene_render.mjs --scale 0.5 --crf 28 --out out/draft.mp4` |
| `edit-engine/tools/swap_scene.sh` | replaces one scene on a delivered file, everything else byte for byte | ffmpeg | `TIMELINE=src/timeline.json bash tools/swap_scene.sh draft.mp4 line:C1 new.mp4 fix.mp4` |
| `edit-engine/tools/check_swap.py` | proof of a swap: frames and sound outside the scene unchanged, proof image | numpy, pillow | `python3 tools/check_swap.py draft.mp4 fix.mp4 98-142 --png proof.png` |
| `psych-video/EDIT-WORKFLOW.md` | the method behind the engine, with the psych video's measurements | | read it before the first draft |

### Draft checks (run before ay sees a draft)

| Path | What it does | Setup | Example |
|---|---|---|---|
| `tools/layered-shot/` | a drawn picture cut into layers and moved with physics (five chains that snap, a badge that falls); README there | numpy, opencv | copy the scripts, change the numbers |
| `quality-bar/tools/qa_gate.py` | the pre-draft gate: footage reuse, holds, text, sound rules; every `graphic` or `card` segment and every non-file visual type (bars, scatter, any new type) counts as a drawn graphic (read from `--render`); `--short` (automatic under 90 s) needs one chapter heading; any FAIL blocks the draft (exit 1) | numpy; OCR: rapidocr-onnxruntime, opencv-python-headless | `python3 qa_gate.py --timeline src/timeline.json --media-root public --render out/draft.mp4 --out qa/1` |
| `quality-bar/tools/bar_check.py` | is a draft at the channel's bar: near-empty screens, half-empty frames, no footage or photos, placeholder words, text size, a blank ending, measured against the floor video's frames, plus a side-by-side sheet; needs only the render, so it runs in any project (League final passes, a slideshow draft fails) | numpy, pillow; OCR: rapidocr-onnxruntime | `python3 -I bar_check.py out/draft.mp4 --out qa/bar --floor-frames quality-bar/floor` |
| `quality-bar/tools/cheap_look.py` | does a draft look cheap or copied: graphic titles an earlier video used (lists in `quality-bar/titles/`), graphics cut while still moving, the same title twice, cards of +% figures, clip cuts to listen to, and a by-eye list; needs only the render, 2 to 4 minutes (exit 1 on a FAIL) | numpy, scipy, ffmpeg; OCR: rapidocr-onnxruntime | `python3 -I cheap_look.py draft.mp4 --out qa/cheap --past ../titles/*.json` |
| `quality-bar/tools/graph_check.py` | can every graph be read without the voice: axes with names and values, the line's numbers on screen, bars of one width on one line, no dials or podiums, a reference picture; reads the video's `GRAPHS.csv` (columns at its top) and lays ours beside the reference; `qa_gate.py` runs it (G4); exit 1 on a FAIL | numpy, opencv-python-headless, rapidocr-onnxruntime, ffmpeg | `python3 -I graph_check.py draft.mp4 --graphs GRAPHS.csv --script SCRIPT.md --out qa/graphs` |
| `quality-bar/RECIPE.md`, `quality-bar/LEAGUE-CODE-MAP.md`, `quality-bar/PSYCH-CODE-MAP.md` | how the League video reached its bar, as steps for any new video; which Remotion file of the last two videos draws which graph | none | read before the plan |
| `quality-bar/tools/stray_frames.py` | a picture left on screen for 1 to 7 frames between two cuts, such as an old graph after a clip (flash_scan misses these); hits inside a gameplay clip are a WARN; look at the FAILs on the sheet; exit 1 | numpy, ffmpeg; pillow for the sheet | `python3 -I stray_frames.py draft.mp4 --timeline timeline.json --sheet out.jpg` |
| `quality-bar/tools/screen_text.py` | OCR of frames: clutter, small text, text off the edge, overlaps | opencv-python-headless, rapidocr_onnxruntime | `python3 screen_text.py draft.mp4 --every 10` |
| `quality-bar/tools/hold_check.py` | a graph sits still at least 0.7 s before the cut; edit-engine graphics are measured on the render; exit 1 when a graphic could not be measured | numpy | `python3 hold_check.py timeline.json public/ --render draft.mp4` |
| `quality-bar/tools/locked_diff.py` | scenes ay did not flag are unchanged between drafts | numpy | `python3 locked_diff.py --help` |
| `quality-bar/tools/src_collisions.py` | before a render: two files Remotion would play as one (its asset names are a 32-bit hash of the URL, so `BRn.mp3` and `C3n.mp3` collide); exit 1 on a hit, fix by renaming | none | `python3 -I src_collisions.py src/timeline.json` |
| `quality-bar/tools/voice_present.py` | after a render: every voice line really plays its own file, by matching the sound (voice_gaps.py only sees a drop in level, not the wrong line); exit 1 | numpy | `python3 -I voice_present.py draft.mp4 timeline.json public/` |
| `quality-bar/tools/clip_tails.py` | seconds of air between the last loud sound in each talking clip and the cut; SHORT = the speaker may be cut off; a list for the ear, loud crowds read SHORT too | numpy | `python3 -I clip_tails.py timeline.json public/` |
| `skills/refresh-12dec/tools/voice_gaps.py` | stretches where the voice should play but only music does | ffmpeg | `python3 voice_gaps.py draft.mp4 timeline.json` |
| `skills/refresh-12dec/tools/footage_freeze.py` | footage that turned into a still | ffmpeg | `python3 footage_freeze.py draft.mp4 timeline.json` |
| `skills/refresh-12dec/tools/caster_words.py` | what the casters say in a clip, word by word, and where it can end | `ELEVENLABS_API_KEY` | `python3 caster_words.py clip.mp4 1:20 1:45` |
| `skills/refresh-12dec/tools/ledger.py` | ay's asks ledger for any video: init, build, gate (ids T1 or T001; a line that does not parse blocks the gate) | none | `python3 ledger.py gate <video folder>` |
| `psych-video/overnight-9dec/tools/music_map.py` | every place the bed stops, jumps or changes song | none | `python3 music_map.py timeline.json` |
| `psych-video/overnight-9dec/tools/flash_scan.py` | 1 to 6 frame flashes in a render | numpy | `python3 flash_scan.py draft.mp4` |
| `psych-video/overnight-9dec/tools/handovers.py` | clip to voice handovers: level and gap | numpy | `python3 handovers.py draft.mp4 timeline.json` |
| `psych-video/overnight-9dec/tools/hold_music_level.py` | the song is not in a quiet patch under a held graph | numpy | `python3 hold_music_level.py timeline.json <music dir>` |
| `psych-video/overnight-9dec/tools/line_sheets.py` | frame sheets per line with the spoken words under them | pillow | `python3 line_sheets.py draft.mp4 timeline.json lines.json out/` |
| `video-research/league-clip-editing/tools/clip_check.py` | gameplay clip check: gameplay share, length, cut points | opencv-python-headless, pillow | `python3 clip_check.py draft.mp4 timeline.json` |
| `tools/scratch-vo/scratch_vo.py` | scratch voice for a first draft's picture: Piper TTS (voice from Hugging Face; espeak-ng fallback), one WAV per script line plus `lines.json` for the edit engine; never published | `pip install piper-tts` | `python3 scratch_vo.py SCRIPT.md --out <video>/scratch-vo` |
| `tools/script-screen-check/run.sh` | does the screen show what the voice says, when it says it; writes REPORT.md and sheets | installs `/tmp/ssc-venv` itself | `bash run.sh draft.mp4 timeline.json lines.json vo/ /tmp/ssc-out` |
| `tools/script-screen-check/ssc.py`, `words.py`, `screen_scan.py`, `sound_check.py`, `terms.json` | the parts `run.sh` runs (word timing, OCR, sound flags) | as run.sh | see its README |
| `know-how/check_router.py` | KNOW-HOW.md paths still exist; a thread's proof line is complete | none | `python3 check_router.py` |

### Edit and render helpers from the psych video

| Path | What it does | Setup | Example |
|---|---|---|---|
| `psych-video/tools/scene_render.mjs`, `swap_scene.sh`, `check_swap.py` | the psych copies the skills name (the engine has the generic ones) | as above | |
| `psych-video/tools/plan_psych9.py`, `PsychDraft.tsx`, `PsychDraft.picture-v99.tsx`, `g3/G911.tsx` | the psych planner and composition, for reference only (psych paths inside) | | read, do not run |
| `psych-video/tools/animatic.py` | scratch video from a recording sheet: cards timed at the speaking rate | pillow | `python3 animatic.py SCRIPT.md out/` |
| `psych-video/tools/speech_times.py` | speech segments in a clip (Silero VAD), so cuts never land mid word | torch, silero-vad | `python speech_times.py clip.mp4 out.json` |
| `psych-video/tools/word_times.py` | word timestamps for a clip | faster-whisper | `python word_times.py clip.mp4 out.json small` |
| `psych-video/tools/ocr_subs.py` | burned in subtitles from frames into a transcript | rapidocr_onnxruntime | `python3 ocr_subs.py frames/ out.txt` |
| `psych-video/tools/lp_cargo.py`, `draft_late_games.py`, `draft_comfort.py` | Leaguepedia cargo client and two draft data pulls | none | `python3 draft_late_games.py` |
| `psych-video/tools/psych_pull.ps1` | reference pull on ay's PC (yt-dlp, frames), hidden and low priority | PC: Python, yt-dlp, ffmpeg | `$env:KIT_ROOT=...; .\psych_pull.ps1` |
| `psych-video/ledger-work/build_ledger.py` | the psych ledger builder (`ledger.py` is the general one) | none | |
| `psych-video/graph-lab/README.md` | how a graph is rebuilt against a reference frame | | read it |

### Script, voice and sound

| Path | What it does | Setup | Example |
|---|---|---|---|
| `skills/goat-script/check.py` | prints a script's numbers beside other creators: numbers per sentence, AI tells (none is a target; same file as the goat-script skill's) | none; transcripts from the private pack (refs delta-03, shared-folder paths) or `GOAT_REFS` | `python3 check.py SCRIPT.md --lines` |
| `skills/goat-script/voice_check.py` | checks that facts have a source, that ay's lines are still ay's, that there are no fillers, and that each part says what it is for; `qa_gate.py` runs it (V1) | `voice-skill/AY-FREESTYLE.md` (private) in the shared folder or `AY_FREESTYLE` | `python3 voice_check.py SCRIPT.md --start` |
| `voice-setup/tools/measure.py` | loudness, noise floor, plosives, sibilance, pacing of a recording | numpy | `python3 measure.py take.wav` |
| `voice-setup/tools/chain.sh` | the voice post chain (EQ, de-esser, compressor, limiter) | ffmpeg | `bash chain.sh in.wav out.wav` |
| `voice-setup/tools/pitch.py`, `spec.py` | pitch range and spectrum of takes | numpy | `python3 pitch.py a.wav b.wav` |
| `voice-setup/tools/chain_lines.py` | the PD300X voice chain on a folder of voice lines with one gain for the whole track; prints the gain a re-record needs (`chain.sh` is the older Seiren chain, and ends at -14) | numpy, soundfile, pyloudnorm | `python3 -I chain_lines.py lines/ lines_chain/` |
| `voice-setup/tools/breath_pass.py` | breaths and mouth clicks in the pauses 10 dB down, the words left alone; run after the chain | numpy, soundfile, pyloudnorm | `python3 -I breath_pass.py voice.wav words.json out.wav` |
| `voice-setup/tools/rerecord_intake.py` | a re-record take into finished lines: last clean read of each phrase, level matched to the first take, same chain and gain, unread phrases kept from the old line; writes REPORT.md, `--apply` swaps the lines in | numpy, soundfile, pyloudnorm; chain_lines.py and breath_pass.py beside it | `python3 -I rerecord_intake.py --take new.mkv --words words.json --units units.json --lines lines_chain --line-words line_words.json --old-take take.wav --gain-db 6.2 --out rr1` |
| `lol-second-goat/tools/vo_edit.py` | move, drop or space out pieces of a finished voiceover and remap every word time (timing.json of `assemble_take.py`) | ffmpeg | `python3 -I vo_edit.py vo.wav timing.json out.wav out.json pieces.json` |
| `tools/stem-cut/stem_cut.py` | take a passage out of a finished mix (separate stems): voice, clips and effects cut with the picture, music spliced nearby where the waveform matches | numpy, soundfile | `python3 -I stem_cut.py --cuts cuts.json --out cut vo=vo.wav clip=clip.wav music=music.wav` |
| `voice-setup/tools/test_voice_tools.py` | synthetic test of all eight (fake words, music and a render; no real voice, no network, about 10 s) | as above | `python3 -I test_voice_tools.py` |
| `lol-second-goat/voiceover/tools/assemble_take.py` | one long take into a clean line by line voiceover, restarts fixed (last take wins) | numpy, soundfile, Whisper | `python assemble_take.py take.mkv SCRIPT.md` |
| `lol-second-goat/voiceover/tools/assemble.py`, `build_edl.py` | voiceover from several takes (config) or an edit list | numpy, soundfile, faster-whisper; copy `config.example.json` to `config.json` | `python assemble.py` |
| `lol-second-goat/voiceover/tools/doubles_check.py`, `repeat_check.py`, `audit.py` | lines said twice, restarts, unclear words, speed | faster-whisper | `python doubles_check.py` |
| `tools/sound-map/sep_chunks.sh` | voice/music split of whole videos in the cloud (Kim_Vocal_2 on 5-minute chunks, one process at a time; two full runs at once were OOM-killed) | venv with `audio-separator[cpu]`, audioread, librosa; ffmpeg | `setsid nohup bash sep_chunks.sh /tmp/sep A=ours.mp4 B=ref.m4a > /tmp/sep/sep.log 2>&1 &` |
| `tools/sound-map/soundmap.py`, `soundmap_plot.py` | whole-video sound map from that split: song and section changes, drops, silences, voice over bed per chapter, the same for ours and a reference | librosa, soundfile, matplotlib | `python3 soundmap.py mix.wav voc.wav inst.wav chapters.json out.md ours` |
| `tools/sound-map/reffeat.py` | a candidate song next to a reference bed: tempo, dynamic spread, brightness, low end, drum share | librosa | `python3 reffeat.py ref.mp3 cand1.mp3 cand2.mp3` |
| `tools/sound-map/songinfo.py` | bar grid of a song, so a cut or jump lands on a downbeat | librosa | `python3 songinfo.py song.mp3 --snap 12.0 39.0` |
| `tools/council/scribe_full.py`, `scribe_to_txt.py` | whole-video transcript with speakers and times (ElevenLabs Scribe, one call), as readable lines | `ELEVENLABS_API_KEY` | `python3 scribe_full.py a.mp3 a.json` |
| `tools/council/condense.py`, `cuts.py` | survey sheets (a frame every N s) for counting hero moments; hard cuts per minute for two videos measured the same way | Pillow; ffmpeg scdet | `python3 condense.py sheets/ out 4 1200` |

### AI 3D pipeline (the standard for 3D shots since 14 Dec 2026)

| Path | What it does | Setup | Example |
|---|---|---|---|
| `tools/greybox/render.mjs` | shot list spec to a timed block and mannequin motion guide MP4 (Three.js in headless Chromium, frame stepped); `--check`, `--shot`, `--look toon`, `--stills` | Node, `npm install` in the folder (three.js); Playwright Chromium | `node render.mjs examples/midrange-pullup/spec.json guide.mp4` |
| `tools/greybox/sbs_rep.py` | real rep next to the greybox at matched action times, the proof sheet | ffmpeg, pillow | `python3 sbs_rep.py --real clip.mp4 --offset 52 --greybox guide.mp4 --spec spec.json --moments "2.65@2:pickup" --out sbs.jpg` |
| `tools/greybox/vidfix.py` | contact sheet, first/last frames around broken seconds, frame-exact splice of a pickup | ffmpeg | `python3 vidfix.py splice take.mp4 pickup.mp4 6.0 fixed.mp4` |
| `tools/greybox/finish.mjs` | overlays on the final video-model take: scorebug, stat card and captions | `npm install` in `finish/` (Remotion 4.0.544) | `node finish.mjs overlay.json take.mp4 out.mp4` |
| `tools/greybox/TEMPLATES.md` | shot list, greybox brief, reference image and video prompt templates, pickups | | read before the first spec |

### Reference study

| Path | What it does | Setup | Example |
|---|---|---|---|
| `tools/real-page-capture/capture.js` | the real source page as a clean screenshot plus the box of each quoted line | Node, Playwright Chromium | `node capture.js <url> "<quote>" out/` |
| `tools/footage-eyes/eyes.py`, `setup.sh` | search footage by meaning, read the League HUD, shot lists | `bash setup.sh` (about 5 min, Hugging Face hosts) | `$E search /tmp/eyes-idx "a team lifting a trophy"` |
| `kit/tools/yt_preview_frames.py` (repo path) | frames of a YouTube video from the cloud, no download and nothing on ay's PC: about one a second at 160x90 on time-labelled sheets, a tiny overview, three HD stills. For finding the moment, not for full-size frames | `pip install yt-dlp pillow` | `python3 kit/tools/yt_preview_frames.py <video id> out/` |
| `kit/tools/yt_search_sheet.py` (repo path) | a YouTube search as one sheet of numbered covers with length, views and channel, from the cloud, no video opened | `pip install pillow` | `python3 kit/tools/yt_search_sheet.py "<words>" out/ --n 20` |
| `.claude/skills/hear-video/` (repo path) | hears a video or sound file: words with exact times, sounds, music, levels, cuts a minute, and whether a planned sound or movement is where it should be | `bash scripts/setup.sh` (1 to 2 min, 6 GB, Hugging Face) | `hear.py draft.mp4 --out /tmp/heard`, then read REPORT.md |
| `kit/tools/watch-video/` (repo path) | what to do with a video link: captions and frames in the browser with nothing downloaded, how the file is fetched when sound matters | a browser tool that runs JavaScript | read its README |
| `kit/tools/unused_studies.py` (repo path) | names study notes that no start page or job table leads to, so they stop being filed and forgotten | Python 3.9 | `python3 kit/tools/unused_studies.py --lists KNOW-HOW.md --in video-research` |
| `kit/tools/page_video_sheet.js` (repo path) | large labelled frames of the video on an open page (reel, YouTube) on one screen, no download | a browser tool that runs JavaScript | paste it in with a last line like `await sheet({n: 18, cols: 9})`, then screenshot |
| `skills/zips-11dec/tools/refsheet.py` | contact sheet of a reference frame folder | pillow | `python3 refsheet.py frames/ sheet.jpg` |
| `skills/zips-11dec/tools/sbs.py` | ours next to the reference frame, labelled | pillow | `python3 sbs.py ours.mp4 3.2 ref.jpg out.jpg "ours" "ref"` |
| `skills/vault-refs/tools/ref_triage.py` | numbered review sheets of a frame pool, duplicates dropped | pillow | `python3 ref_triage.py pool/ out/` |
| `skills/vault-refs/tools/yt_storyboard.py` | whole video overview from YouTube's storyboard sprites | pillow | `python3 yt_storyboard.py "<spec>" out.jpg` |
| `video-research/jxmy-graphs/tools/scan.py`, `cut.py`, `styles.py`, `pack.py`, `dl.ps1` | frame sheets and animation strips per graph of a reference video; `dl.ps1` downloads on the PC | pillow, ffmpeg (`FFMPEG` env if not on PATH) | `python -I scan.py <video dir>` |
| `video-research/jxmy-sound/tools/*.py` | music drops, sound events and stems in a reference video | librosa, soundfile; `sep.py` needs demucs and torch | `python3 drops.py <stems dir> <video id>` |

### 3D moves in Blender

| Path | What it does | Setup | Example |
|---|---|---|---|
| `kit/tools/blender-moves/` (repo path) | a real player's move from 2+ camera angles onto a Rigify rig in headless Blender: court line calibration, Pose2Sim bridge, ball, fingers, guide hand, head aim, clothes, `qa_report`; see its README | `bash install.sh` (bpy 5.2.6, Pose2Sim, aniposelib, el4cteo pinned) | `python test_kit.py` |

### Skills and rules

| Path | What it does | Setup | Example |
|---|---|---|---|
| `kit/tools/skill_lint.py` (repo path) | checks skill folders or zips against the top skill repos' patterns: size under the 20,000-character compaction cut, under 500 lines, description says when to use it, Live rules pointer, bundled files present, nothing past the cut, trigger evals | Python 3 | `python3 kit/tools/skill_lint.py <zips dir>` |
| `kit/hooks/live-rules.sh` (repo path) | start-of-session hook (wired in `.claude/settings.json`): prints `rules/ALL.md` from main at start and after every compaction | git or curl | runs by itself |

Not in the kit: `video-to-skill` (a third party tool; its setup notes stayed in the first project, not in a new
one), the footage-eyes index (built per project), the psych cut lists (they hold quoted
speech), the Gemini helpers (Gemini is no longer used) and every sample image.

## Shared with the private Roblox repo

`aysn2306-crypto/roblox` (private) holds the same copy of every path in `kit/SHARED.txt`. The master copy is here, and roblox takes
changes by itself. How to change or add one: `rules/README.md`, "Shared by both repos". The tool: `kit/tools/sync_shared.sh`.
