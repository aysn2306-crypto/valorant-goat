---
name: hear-video
description: "Use when a video or sound file has to be heard: a finished draft before it goes to ay, a clip or reel ay sends, a reference whose sound matters, or any question like what plays when, does an effect or movement land on its word, is the music too loud under the voice, how many cuts a minute. Gives words, sounds, music, levels and cuts with their times, in the cloud, free."
---

# hear-video: what is in the sound, and when

Claude can't listen. This measures the sound and has two open models name it. Nothing leaves the container, no key, no cost.
It needs the FILE. Only a link: `kit/tools/watch-video/README.md` reads words and pictures without a file, and says how the file is fetched.

## Run it (cloud only, never on ay's PC)
```
S=<skill>/scripts                       # <skill> = the "Base directory" shown when this loads
bash $S/setup.sh                        # once per container: 1 to 2 minutes, 6 GB of disk
/tmp/hear-venv/bin/python -I $S/hear.py FILE --out /tmp/heard --vocab "names said in it"
```
A 37 s film takes about 20 s. Longer than 5 minutes: go part by part with `--from S --to S`, in the background.
Then **read all of `REPORT.md` and look at `sheet.png`** (frames, sounds, loudness on one time line). `words.json` holds every word with start and end.

Two checks to add on our own drafts:
- `--expect expect.json`: `[{"at": 6.0, "sound": "a whoosh"}]`. Is the planned sound there? The strongest use: it is far better at checking a named sound than at naming one.
- `--cues cues.json`: `[{"name": "graph drops", "at": 12.4, "word": "dropped", "nth": 1}]`. Does each movement land on its word? More than 0.25 s off = MISS.
  `at` comes from the code or timeline of the video. `nth` = which time the word is said; without it, the nearest one.

## How far to trust it (our own tests, 31 Dec 2026)
| What | Result |
|---|---|
| When a sound starts | five effects laid into a film with voice and music: all five found, 0.00 s off |
| When a word is said | 41 of 43 words compared, half within 0.02 s, the worst 0.06 s (AI voice over quiet music; not yet tried on ay's own recording) |
| Music too close to the voice | set 6 dB apart, it read 6 dB; a quiet bed gave no false alarm. Rough: read from the pauses |
| "Is this a ...?", 12 sounds alone | the right one of 12 came first for 10. Footsteps and a crowd's "ooh" failed |
| "What is this?", the same 12 with no hint | about 5 right, 4 close, 3 wrong. GPT on the same file: 7, 3, 2 |
| Names of sounds under music or voice | weak: a whoosh came out as "snare drum", applause as "wooden block" |

So: **times, levels, words and cuts are facts. A sound's name is a hint**: check it against the picture at that second, and write "sounds like".
It can't say if something is good, funny or fits the mood. That is ay's ear; GPT is the second listener (`gpt-tandem`), and its answers get checked against these times.
A cut here is a big picture change: a flash counts, a slow fade doesn't. Whether the same kind of graphic keeps coming back is for eyes: look at the frames.

## In a reply
Say what was measured and what was guessed, with times. Never "it sounds good".

## Where it comes from
- `earshot` by Leon Lin, MIT, github.com/Leonxlnx/earshot, version 1.0.0, installed from there and not copied here. Never use its `llm` command: it uploads the file.
- Models: CLAP and Whisper small (faster-whisper), AST, wav2vec2 for the word times. All free; `setup.sh` pins the versions.
- Hugging Face says "429, rate limited": it waits and goes on by itself, about 90 s. Blocked altogether: tell the main chat that huggingface.co must be allowed.
- The same repo has a skill `real-sound` (whole soundtracks from real, licensed recordings, for launch films). Not installed: ay wants sound effects
  only when asked. When ay does ask, read it there first; free sounds: `tools/sfx_search.py` (Openverse) in valorant-goat.
