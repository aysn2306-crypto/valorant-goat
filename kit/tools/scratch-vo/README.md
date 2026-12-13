# scratch-vo: a scratch voice for first drafts

A free, offline stand-in voice so the picture of a first draft can be built and timed before ay records. It reads a
script copy and writes one WAV per line plus the `lines.json` the edit engine reads.

**Scratch audio is never published.** Not uploaded, not sent as a final, not mixed into anything ay ships. It is for
picture work only. The voice folder gets `SCRATCH-VOICE-NEVER-PUBLISH.txt`; `edit-engine/plan.py` then marks the
timeline `"scratchVoice": true` and prints a warning, and `quality-bar/tools/qa_gate.py` adds a V0 WARN on every
draft built from it. When ay's real takes arrive (ay-voiceover), point the cut list's `vo` root at them and rebuild.

Which voice a draft uses, in order:
1. ay's own voice notes for the video, when there are some (see "ay's voice notes" below): the best scratch track.
2. This tool (Piper TTS), when there are none yet.
3. espeak-ng, only if Piper cannot install in the container (the tool falls back by itself and says so).
ElevenLabs is not used for scratch: its credits are kept for Scribe transcription.

## Run it

```bash
pip install piper-tts                                     # once per container (about 10 s)
python3 /mnt/project-files/tools/scratch-vo/scratch_vo.py <video>/SCRIPT.md --out <video>/scratch-vo
```
- The script copy is the same one qa_gate reads: each line as `**L1.** text` under `## ` headings. Plain rows
  `L1. text`, `L1: text` or `L1 | text` also work.
- The voice model (`en_GB-alan-medium`, about 63 MB) downloads once from Hugging Face (`rhasspy/piper-voices`) into
  `~/.cache/piper-voices`. `--voice en_US-lessac-medium` is the other clear English voice. `--speed 1.1` is 10% faster
  (ay reads at about 2.6 words a second; the default model reads at about 2.4).
- Only changed lines are voiced again (the text of each line is kept next to its WAV); `--only L3,L7` forces some.

Out, in `<video>/scratch-vo/`:

| File | Use |
|---|---|
| `vo/L1.wav` ... | 48 kHz stereo, one per line: the cut list's `"roots": {"vo": "<video>/scratch-vo/vo"}` |
| `lines.json` | `[{id, line, text}]`: the cut list's `"lines": "<video>/scratch-vo/lines.json"` fills each item's `text` |
| `cut-items.json` | one talk item per line with a placeholder shot, to paste into a new cut list and then give real shots |

Then `python3 plan.py cut.json` and build as usual (`edit-engine/README.md`). `demo/script-scatter.md` with
`demo/cut-scatter.json` is a worked example (bars, a scatter, a number card, all on the scratch voice).

## ay's voice notes

ay records voice notes on the phone or PC and saves them to
`C:\Users\Jet Set\Videos\voiceover-takes\voice-notes\<video>\` (Videos is approved on day one). A thread then:
1. lists the folder with `device_list_dir` and stages the files with `device_stage_files` into the container;
2. transcribes them with ElevenLabs Scribe (key `ELEVENLABS_API_KEY`, the pattern in
   `tools/script-screen-check/words.py` and `skills/refresh-12dec/tools/caster_words.py`); if the credits are out, with the repo's whisper
   extra instead (`cd /home/user/valorant-goat && uv sync --extra whisper`, model from Hugging Face);
   One note: `python3 /mnt/project-files/skills/refresh-12dec/tools/caster_words.py <note.m4a> 0 <length in s> --out
   <note>-words.json` prints every word with its time (Scribe, any speaker);
3. saves the transcripts to `<video>/voice-notes/` in the shared folder (one `.md` per note, the file name and date at
   the top), and uses the notes as the scratch track and as the script's raw words.
