# Script-vs-screen checker (10 Dec 2026)

Checks a rendered draft for the screen drifting from the script: at the moment the voice says something, does the
picture show it? Made for the psych video ("What Makes League Pros Clutch"), works on any draft built the same way
(a render plus its `timeline-*.json`, the lines' text and the per-line VO files).

## Run it (one command)

From any folder, on a cloud thread (first run installs its tools into `/tmp/ssc-venv`, about 2 minutes):

```
T=/mnt/project-files/tools/script-screen-check
V=/mnt/project-files/psych-video/draft-v9
bash $T/run.sh "$V/vfinal/Psych draft 11 - half size.mp4" "$V/vfinal/timeline-Psych draft 11 - half size.json" \
  $V/scratch-vo/lines-11.json $V/vo11 /tmp/ssc-out/draft11 --skip T1,T1b,T1c,T1dn
```

- Edit-engine drafts (13 Dec): `bash $T/run.sh out/draft.mp4 src/timeline.json lines.json public/_local/vo <out>` from
  the work copy (plan.py writes `lines.json` from each item's `"text"`). Graphics are rendered files (`graphic`),
  stills (`image`) and everything the engine draws: every `graphic` or `card` segment and every shot whose visual type
  is not a file type (`bars`, `number`, `scatter` or a type a video adds), in `talk` or the engine's voiced `graphic`
  segments; REPORT.md says how many were checked ("Graphics checked: n").
- Takes about 30 minutes for a 16-minute draft: OCR of 2 frames a second is most of it (`--fps 1` halves it).
  Word timing is under a minute, cut finding about 2 minutes, the matching itself a second.
- `--skip` takes line ids that are deliberate metaphors (the chess beat), so footage-content checks leave them alone.
- Output in the out folder: `REPORT.md` (every picture flag, worst first per time), `flags.csv`, `sheets/flag_NNN.jpg`
  (3 frames per flag with the words being said on each), `SOUND.md` (sound flags), plus the cached steps
  (`words.json`, `cuts.json`, `screen.json`, `frames/`). Delete a cached file to redo that step.
- Copy `REPORT.md`, `SOUND.md` and `sheets/` into the draft's folder in the shared folder; leave `frames/` in /tmp
  (it is ~200 MB).
- Look at every sheet before acting on a flag. The checker points; eyes decide (RULES: labels lie, and so does OCR).

## What it does

1. **Word timings** (`words.py`): each line's VO file is force-aligned to its script text with PocketSphinx
   (offline, the model ships inside the pip package, so it works in the cloud), then placed on video time from the
   timeline (each VO plays from its segment's `from`). Lines that fail to align fall back to spreading words evenly
   and are marked `even` (1 of 117 lines on draft 11).
   - `--words elevenlabs`: ElevenLabs Forced Alignment, the DEFAULT since 11 Dec whenever ELEVENLABS_API_KEY is set (ay "all yes"); `--words sphinx` forces the offline route (needs `ELEVENLABS_API_KEY` as a cloud environment
     secret and api.elevenlabs.io allowed; never put the key in a file). Tested 11 Dec: draft 11 in 19 s, about 600 of 10,000 free monthly credits.
   - `--words import:FILE`: word times made elsewhere (WhisperX on ay's PC), JSON `[{id, word, t0, t1}]`.
   - For ay's real recording (not the scratch voice), use ElevenLabs or Whisper on the as-said transcript, since ay
     changes words while recording.
2. **Cuts** (PySceneDetect adaptive detector) merged with every place the timeline switches source.
3. **Screen text** (`screen_scan.py`, RapidOCR, same engine as `quality-bar/tools/screen_text.py`) and a pixel
   measure of how much of each graphic is drawn.
4. **Matching** (`ssc.py`) with the names in `terms.json` (teams, players, events, stages; add new ones per video,
   Valorant teams included):

| Flag | Means | Draft 11 hit rate (checked by eye) |
|---|---|---|
| EMPTY | a graphic opens empty (under 25% drawn) for 3 s+, or sits empty 5 s+, while the voice talks | 6 of 8 right |
| NUMBER | the voice says a number over a graph that never shows it; `ROUNDED` = only after rounding ("two" over -1.8) | 3 of 8 right, 1 debatable |
| GRAPH_MISSING | the line names an event or stage (MSI, Worlds, semi) the graph never shows | 1 of 3 right, 1 debatable |
| UNSUPPORTED | footage under the voice for 2 s+ where nothing on screen or in the clip's name matches the teams/players named | 2 of 7 right, 1 debatable |
| CUE | a cut inside a line brings in a shot matching a word, but 1 s+ away from that word | 1 of 3 right |
| CONFLICT | voice names one team or stage, screen shows a different one | 0 of 1 right |
| LONG_SHOT | one footage shot under the voice 12 s+, or a graphic whose text doesn't change for 15 s+ | 0 of 1 (+1 debatable); on draft 10 it caught M12, 20b, 17cm, C7n |

Overall on draft 11: 30 flags, 13 right, 13 wrong, 4 debatable; 5 of the 6 open mismatches caught (TEST-DRAFT11.md).

Known blind spots: faces (OCR can't tell 369 from a stranger), tiny labels OCR misses ("8TH OF 96"), graphs whose
empty axes and grid read as "drawn" (8d, LRF3n, C6 on draft 11), whether gameplay is the *right* moment (34), and reused shots (`quality-bar/tools/qa_gate.py` T1 does those).
Related: `video-research/league-clip-editing/tools/clip_check.py` (crop-zoom, short gameplay, repeated footage).

## Sound (`sound_check.py`)

Measured on the render's own audio with Earshot's BS.1770 loudness code (github.com/Leonxlnx/earshot, MIT, pinned to
commit 7a7f7c5, code read before use: it only calls ffmpeg/ffprobe and downloads nothing in the base install):
- MUSIC_OUT: the bed is gone (under -45 LUFS) in the pauses between words while the voice carries on.
- BED_JUMP: the bed jumps 8 LU+ between two nearby pauses.
- CLIP_LEVEL: a clip more than 4 LU louder or quieter than the narrator around it (KNOW-HOW sound row).

It complements, not replaces, `psych-video/overnight-9dec/tools/music_map.py` (reads the music plan, so it names the
song and the jump) and `handovers.py` (RMS levels). Earshot's listening part (tags such as "crowd", "whoosh",
sections, "does this sound fit") needs two models (~1.1 GB) from Hugging Face, which the cloud can't download; it
can run on ay's PC.

## Files
- `run.sh` one command for both checks · `ssc.py` matcher and report · `words.py` word timings · `screen_scan.py` OCR
  and ink · `sound_check.py` sound · `terms.json` names to look for · `TEST-DRAFT11.md` how it did on drafts 11 and 10.
