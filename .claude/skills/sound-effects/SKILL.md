---
name: sound-effects
description: "Find, choose, time and level a sound effect that belongs to a movement on screen, for a video, a Blender film, a menu or a Roblox game: free professional recordings fetched one at a time, licence known. Also the page turn transition. Use whenever something that moves, lands, snaps, turns or fills needs its sound, or a sound comes too early, too late or stops short. Music beds and voice levels are stats-video-sound."
---

# sound-effects: the right sound, on its movement

Proven 31 Dec 2026. **The standard is version 2 of the test, `sound-test-v2.mp4`** (shared folder, `video-research/moch-23h0pZjZxRg/sound-test/`), and
`references/example-cues.json` is its cue file. ay on it: "if you keep that level of sound design for anything we do, we're set". Compare new work with it. ay: "the sound effects and the animation is clean as hell", "the timings for the chains were actually spot on",
"just use the same systems for my other projects". The four notes that came with it are rules 1 to 4.
What is newer than this file: `rules/sound-effects.md`, if it exists.

## The rules ay gave
1. **A sound belongs to something that moves in the picture.** First list the movements, then look for sounds. Nothing moves: no sound.
2. **Nothing is heard before it happens.** Our crash came while the logo was still falling: "if the logo is still in frame ... it wouldn't make any
   sense for there to be a crash noise". Something that falls out of the picture leaves it whole, then there is a gap (0.7 s in the fixed version), then
   the crash, and the picture answers: the wall shakes, loose things jump, dust.
3. **Picture and sound both finish.** Our mist stopped short of the trophy and the sound was cut with it. ay read it as a fault: "you might as well
   complete it fully". Something that starts moving arrives, and its sound rings out. A cut-off is no way to say "they fell short".
4. **A big transition is rare.** A page turn is "a one-time transition that you might do once in a while, or just once a video, depending on the
   situation that calls for it". Never two in a row. It goes where the story jumps to another place or time. The other cuts stay plain, or get
   another kind of transition with its own reason. The same goes for every loud accent.
5. Memes and their sounds are ay's own pick. This skill never suggests one.
6. In a video: no effect over a talking clip, a quote being read, or a sad moment, and never one that covers a word.

## The steps
1. **Look first.** Frame sheet of the shot, 8 pictures a second at the fast parts. Write one line per movement: what moves, what it is made of, how heavy,
   the second it starts, peaks and ends, left or right. The time comes from the animation's own code or from the frames, never from memory.
2. **Search by what the thing is made of**, not by mood: chain, glass, paper, metal plate. `<skill>/scripts/sonniss.py`:
   ```
   pip install remotezip && python3 sonniss.py index          # 4,853 names, seconds
   python3 sonniss.py find "chain" "page.*turn|paper"
   python3 sonniss.py get "Metal_Chain_Hit_10"                 # raw/ and raw/SOURCES.tsv
   ```
   Host blocked? It is ftpmirror.your.org, the mirror Sonniss links to itself. Ask for it on the network card once.
3. **Three or more candidates for each movement.** One file often holds ten takes: cut out the single hit that fits. Then
   `/tmp/hear-venv/bin/python -I rank.py "a metal chain breaking" a.wav b.wav` (`hear-video/scripts/setup.sh` builds that environment). Drop what it calls
   "likely code-synthesized". Never choose by file name alone: ay turned down effects chosen that way (12 Dec).
4. **Put them on the picture.** One cue file, `<skill>/scripts/mix.py cues.json --video picture.mp4 --out test`. Start from
   `references/example-cues.json`, the mix ay liked with the notes fixed. `at` = the loudest instant, for a snap, a page or a whoosh. `start_at` = the first
   sample, for a crash or a boom. The table it prints shows when each sound is first HEARD: compare that with the frames.
5. **Levels.** A small sound under a voice: 10 to 12 dB under its loud moments (MOCH's paper flick: 10 to 13 under in four of five). A hit with no voice
   near: up to the level of the voice. The strongest sound goes to the most important moment. Heavy things get a second, lower layer; the last of a row
   is lower and louder.
6. **Check.** `hear.py mix_with.wav --expect expect.json` (`hear-video`): every hit within 0.05 s of its picture. Look at the frames at each cue time.
   GPT listens once, to a near-final draft and not to every test (its usage is small and shared), and never to the raw library files. The approved
   standard was made without it. Say plainly in the reply who has heard the mix.
7. **Write down** each sound, maker, pack and where it plays, beside the video or in the game's sound list.

## Page turn (`<skill>/scripts/page_turn.py in.mp4 out.mp4 --cuts 6.1`)
The old picture curls over like paper and shows the new one, 14 frames. It prints the second the paper sound belongs on. One a video as a rule.

## A picture that moves like the chains
`kit/tools/layered-shot/README.md`: GPT draws it, we cut it into layers and move them with our own physics.

## Licence (Sonniss GameAudioGDC, version 2.0, read 31 Dec 2026: sonniss.com/gdc-bundle-license)
- Videos, films, apps and games, monetised too, any number, no credit needed. We may cut and change the sounds.
- **Never hand on the sounds themselves**, changed or not: not in this repo or any public place, no pack, no template, no free model.
- Never used to train or build an AI. So library files don't get uploaded to a chatbot either; the finished mix may be.
- Other sources: read their licence first and write it down. Free ElevenLabs plan: not for anything published.

## In a Roblox game
- **First Roblox's own licensed audio** (`lihfolk-sfx`, `roblox-baseline`): nothing to upload. A Sonniss sound when nothing there fits.
- Sonniss names games, and says nothing about platforms like Roblox. Our reading: it may be uploaded as a **private** asset that only our game plays.
  Never turn on "Distribute on Creator Store": that hands the sound itself to everybody.
- `<skill>/scripts/roblox_export.py in.wav hit.ogg --from 0.02 --to 1.3`: one hit, mono, even loudness, ogg. It prints `peak`: start the sound that much
  before the hit. Roblox takes mp3, ogg, wav and flac under 20 MB and 7 minutes; 2,000 a month with a verified ID, 100 without (docs, December 2026).
- Upload under the owner of the game (the group, for a group's game), or it is silent for players. ay or their partner does the upload step where a sign-in is needed.
- The timing rules above hold in the game too: tie the sound to the animation's marker, never to a guessed delay. At least three takes for a sound
  that plays often. The game's own rule about what goes in, and who says yes, still counts.
