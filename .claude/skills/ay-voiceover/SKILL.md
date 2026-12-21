---
name: "ay-voiceover"
description: "ay's voiceover from recording sheet to clean track: mic and OBS setup, the post chain, assembling ay's one take (last take wins), repeat and stumble checks, re-records. Use for any recording, take or VO work. Writing or checking the script's words is goat-script."
---

> Lives in the repo at `.claude/skills/ay-voiceover/`: load it as `ay-voiceover` (the saved `anthropic-skills:ay-voiceover` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/ay-voiceover/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# ay-voiceover: recording sheet to clean voice track

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos; the pack carries them at the same paths (refs delta-03). Copy the method, not the content.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/ay-voiceover.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/ay-voiceover.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ay-voiceover.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

Load first: `ay-video-rules` and the current video's skill. Script writing itself is `goat-script`.
Paths are relative to `/mnt/project-files/`. Full background: `voice-setup/VOICE-PLAN.md` (sections 4, 6, 7).


## Files in this skill (open them: they are part of the skill)

This skill's folder is the "Base directory" shown when it loads; `<skill>` below means that folder. Scripts are also kept in the shared folder (path given), copied there from the repo's `kit/` by the
`video-project-bootstrap` skill. Run the shared-folder copy (from kit); the skill's bundled copy in `scripts/` is
the fallback only when the shared-folder file is missing. The two copies are the same file (synced 13 Dec).

| File | What it is | Open it when |
|---|---|---|
| `<skill>/scripts/chain.sh, measure.py, spec.py` | post chain and the measuring tools (live: `voice-setup/tools/`) | step 3 |
| `<skill>/scripts/assemble_take.py, repeat_check.py, doubles_check.py, audit.py, build_edl.py` | take assembly and checks (live: `lol-second-goat/voiceover/tools/`); assemble_take needs faster-whisper + the medium.en model (about 1.5 GB) | step 4 |

## When ay records

- Order (ay 20 Nov): visuals first on a scratch voice (step 0), the script fitted to the approved video, then ay records ONCE in
  one OBS take. The voice goes to ay AUDIO-ONLY first, ay flags timestamps, then the video is cut to it.
- ay records after liking the video; never ask for a recording on a script ay hasn't read. ay 11 Dec: "once I think
  it's very close, then I'll do my script... I only need to record once we have the full thing exactly what we want."
  So the recording sheet is made from the settled cut, with every line ay changed in the ledger applied.

## 0. Scratch voice and ay's voice notes (before ay records)

What a first draft's picture runs on, in this order:
1. **ay's voice notes** for the video. ay records them on the phone or PC and saves them to
   `%USERPROFILE%\Videos\voiceover-takes\voice-notes\<video>\` (Videos is approved on day one). List the folder
   with `device_list_dir`, stage the files with `device_stage_files`, then transcribe with ElevenLabs Scribe (key
   `ELEVENLABS_API_KEY`; the pattern in `tools/script-screen-check/words.py` and `skills/refresh-12dec/tools/caster_words.py`). If the credits are
   out, use the repo's whisper extra (`cd /home/user/valorant-goat && uv sync --extra whisper`; the model downloads
   from Hugging Face). Save one transcript per note in `<video>/voice-notes/` (file name and date at the top), add an
   INDEX.md line, and use the notes as the script's raw words and as the scratch track.
2. **Piper scratch voice** when there are no notes yet:
   `pip install piper-tts && python3 tools/scratch-vo/scratch_vo.py <video>/SCRIPT.md --out <video>/scratch-vo`
   (free, offline; one WAV per line plus `lines.json` for the edit engine; espeak-ng if Piper cannot install; README
   in `tools/scratch-vo/`). Never an ElevenLabs voice: its credits are for Scribe.
Scratch audio is NEVER published, uploaded or sent as a final: plan.py marks the timeline and qa_gate warns (V0). ay
records the real voice once the cut is settled (below).

## 1. The recording sheet

- One plain number per line, in reading order, no internal ids (ids live in a line map for the edit). Chapter headings kept.
- Mark one hero word per sentence (the number, the name, the twist) for ay to lift.
- Mark planned pauses (e.g. a pause after "domestically." in the psych R6b line).
- Every line is ay's words: check against `video-research/VOICE-GUIDE.md`; never "AI", always "model".
- Numbers written the way they're said, and the same as the graphic ("one point eight" if the graph shows -1.8).

## 2. Mic and OBS (PD300X on the BA37, since 4 Dec; VOICE-PLAN section 6)

Send ay these settings only if something changed; don't repeat them every time.
- USB-C, talk into the foam end from about 10 cm, slightly off to one side. Duvet behind, fans down.
- Maono Link: Scene Original, EQ Flat, compressor and limiter unticked, noise gate OFF, gain from about 30, so loud
  words peak at -10 to -6 dB in OBS, never red. Monitor mix on Mic, headphones in the mic. Don't touch the knob or mute
  mid-take.
- OBS: 320 kb/s audio, 48 kHz, a -1 dB limiter only. No compressor, gate or EQ (they can't be undone). Noise
  suppression off unless the measured room floor is above about -60 dB (then RNNoise).
- Takes are saved to `Videos\voiceover-takes` on ay's PC (inside Videos, approved once on day one with Documents; no
  other folder request without ay); copy them into the shared folder before use.
- Still open (VOICE-PLAN): the PD300X test take (test script + 10 s of silence) to retune the chain for this mic.

## 3. Post chain

- `voice-setup/tools/chain.sh in.wav out.wav`: high-pass 70 Hz, warmth +4 dB at 180 Hz, -3 dB at 550, +3 at 900,
  +3 at 3.2 kHz, +9 dB shelf from 7 kHz, de-esser, 3:1 compressor, limiter, two-pass loudnorm to -14 LUFS / -1.5 dBTP.
- It was tuned on the Seiren Mini. Retune by measurement (`voice-setup/tools/measure.py`, `spec.py`) on the first
  PD300X take before trusting it, and send ay a before/after.
- chain.sh makes its own temp file with `mktemp` (fixed 11 Dec; tested: -14.2 LUFS, peak -1.5 dBFS).

## 4. Assembling the take (tools bundled in this skill; old live copies in `lol-second-goat/voiceover/tools/`)

1. `assemble_take.py <take.mkv> <SCRIPT.md>`: splits at 0.15 s pauses, transcribes each block on its own (Whisper
   hides repeats when blocks are heard together), places blocks on script lines, and for every part of a line keeps
   the LATEST go. Writes `out/voiceover.wav`, FLAC parts, `timing.json`, a cut list and a word-by-word check.
   It reads script lines written as `12. text` or `12b. text` (one per line; `*(stage notes)*` are ignored), so give
   it the numbered recording sheet, not a prose script.
2. `repeat_check.py`: re-transcribes every assembled line alone, flags repeats, restarts and unclear words.
3. `doubles_check.py`: flags a block that starts with words already said in the line, and long gaps.
4. `audit.py`: speaking rate per line, low-confidence words, clipped edges.
5. `build_edl.py <edl.json>` when ay's pieces are picked by hand from several takes.
6. Word times for the real take: ElevenLabs forced alignment (ay OK 11 Dec; key in the `ELEVENLABS_API_KEY` environment
   variable, never in files; how-to `tools-research/ELEVENLABS.md`). ElevenLabs Scribe also catches ay's repeated lines.

Rules the assembly must meet (each one came from an ay note):
- ay's LAST take of every line. No repeat, restart or stumble left in.
- Cuts land in silence: no doubled syllables or words at a cut, no word cut in half. Neighbouring blocks of one take
  play as recorded.
- Never keep a sentence ay abandoned or cut off. Never drop a piece of a sentence (check every skipped block of the take against
  the transcript before delivery).
- Trim dead gaps between lines, but keep the planned pauses and ay's breath before big numbers.
- Keep ay's own wording when it differs from the script (ay's version is better); quote ay from this recorded
  transcript from now on, never from the script.

## 5. After every recording

- Save the transcript of what ay actually said next to the take (`*-transcript.txt`) and add an `INDEX.md` line.
- Compare the transcript with the script and add every change ay made (words added, softeners, jokes, reorders) to
  `video-research/VOICE-GUIDE.md` under "How ay talks".
- Any line that now contradicts a graphic (a number, a name, an order) is listed for ay before the draft.
- Deliver the voice audio-only first, with the line list and timestamps, so ay can flag lines by time.

- After the voice is laid into the edit, run `voice_gaps.py <render> <timeline>` (in `ay-draft-fix-gate`): every line
  must actually play (psych 12.5 lost 23 s of a line under the music).

## 6. Re-records

- Give ay the FULL text of every line to re-record, numbered, in one list (never a fragment).
- Fit the new take into its line's slot. In the scene-cache workflow the length may change: only that scene and the
  soundtrack re-render, and everything after moves (`ay-draft-fix-gate` skill, `references/EDIT-WORKFLOW.md`). On a delivered master, use
  `swap_scene.sh` with `LENGTH=new`.
- When a line is re-voiced, re-clock every graphic that runs on that line's words.
- Never a full render for a re-record.
