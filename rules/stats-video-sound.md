# stats-video-sound: live rules

Read at the start of any thread that loads `stats-video-sound`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Section 2, no music under any clip (ay 19 Dec)
- ay: "shouldn't that just be for every clip now? That we just get rid of the music?" Music stops under EVERY clip
  (gameplay, documentary, interview, stream) and comes back with ay's voice. This replaces the older "keep it under
  interviews, POV and streams".
- How a clip ends (caster beat, last word, fade) is in `gameplay-clip-editing.md`, section 4.

## Section 1, music choice
- **Source: ay's Epidemic Sound account, always first (ay 22 Dec).** The rule is in `rules/VIDEO.md`, "Music comes from Epidemic
  Sound first".
- **Picks follow a method, never ad-hoc keyword searches (ay 14 Dec 01:10: "u dont just start pulling tracks
  randomly").** (1) Reference first: name the reference bed for each part from ay's creators (MOCH, Jxmy) and measure
  it (`<skill>/scripts/reffeat.py`: tempo, drum share, brightness, dynamic spread). (2) Proven pool before search:
  the library's curated lists (Epidemic Themes > Documentary, Creator's Picks from storytelling creators, Staff Picks,
  Now Trending), then its discovery tools (Find similar, Search by reference, the Assistant tab, which beats keyword
  search; a track's Popular Segments shows the part creators use). (3) Fit filter: tempo and palette next to the
  neighbouring chapter's song, drums, brightness and dynamics close to the reference bed, and ay's vetoes (no jazz
  walking bass, flute, pizzicato, comedy or spy feel; ay 14 Dec). (4) The thread downloads the shortlist itself in ONE
  batch (`ay-project-workflow`, section 8) and measures each file against its reference. (5) GPT picks by ear from the
  files, with ay's complaint restated (`gpt-tandem`). (6) Build the swap on the bar grid
  (`<skill>/scripts/songinfo.py`: bar starts, so a cut or jump lands on a downbeat) and check the handover tempo
  (psych 14 Dec: The What at 107.7 BPM cut mid-bar into Radar Focus at 100 BPM, one reason ay heard it as off).
  Say the limit: Epidemic shows no per-track usage counts, so "proven" means curated lists plus a measured match to
  ay's creators. Worked example: `psych-video/gpt-sound-lead/proven-14dec/METHOD-PROVEN-PICKS.md`; psych build tools
  (offline mixer, song swap, cold-open level check) in `psych-video/draft12/code/d1212/` (mixer.py, songswap.py,
  cowin.py, grp.py).
- Licence: Epidemic clears a video only while a plan is active at upload, and the channel must be safelisted in the
  Epidemic account before upload (ay did it 14 Dec for Mister Poppins; check any other channel before
  posting there).

## Section 3, music stops and drops (ay 18 Dec)
- **A full stop or drop is used once or twice in the whole video, not per chapter** (ay: "the pauses are meant to be
  dramatic, like once or twice a video type thing"). It sits only on a truly dramatic beat, such as one player far above
  everyone just before the camera reaches them, never in normal talking and never on a graph where the named player isn't
  the standout. This replaces "1-3 story drops per chapter" and the dip at each new graph.
- **New words in a finished mix: build that stretch again from the stems, never subtract the old voice (2 Jan).** What the limiter changed stays behind: in four places the old voice was still there, 14 dB under the
  new one, with words you could make out. Loudness, transcript and gap checks all passed; GPT heard it. Test: turn up the gaps between sentences and run speech recognition on them. It must find nothing.
- **Scan the finished music stem for silence before a draft.** A gap between two beds, or a volume curve that touches zero,
  is heard as a mistake. List every dip under the voice with its time and match each one to a clip or a planned stop.
  Anything left over is a bug.

## Section 1, mood (ay 14 Dec)
- **Upbeat and simple by default.** Tense parts sound like an investigation, not sad ("it's more of like a detective
  investigation type music"). A soundtrack that feels downbeat overall is a FAIL even when each song fits its own part.
- Judge a song against the picture it plays under, not alone. Compare the bed's level with our last published video as well
  as with the references: ay notices a louder bed.
- GPT's listening study makes the pick (ay 13 Dec: no by-ear options for ay). ay can veto it in the draft.

## Section 5, sound effects (ay 31 Dec 2026)
- ay heard the first test, "clean as hell", and wants the same system in every project. This replaces "no sound effect unless ay asks for one by
  name": an effect may sit on something that moves in the picture, made with the `sound-effects` skill and its rules. Memes stay ay's pick;
  how to time and level one ay named is in that skill's `references/memes.md`.
