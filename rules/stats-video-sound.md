# stats-video-sound: live rules

Read at the start of any thread that loads `anthropic-skills:stats-video-sound`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Section 1, music choice
- **Picks follow a method, never ad-hoc keyword searches (ay 14 Dec 01:10: "u dont just start pulling tracks
  randomly").** (1) Reference first: name the reference bed for each part from ay's creators (MOCH, Jxmy) and measure
  it (`<skill>/scripts/reffeat.py`: tempo, drum share, brightness, dynamic spread). (2) Proven pool before search:
  the library's curated lists (Epidemic Themes > Documentary, Creator's Picks from storytelling creators, Staff Picks,
  Now Trending), then its discovery tools (Find similar, Search by reference, the Assistant tab, which beats keyword
  search; a track's Popular Segments shows the part creators use). (3) Fit filter: tempo and palette next to the
  neighbouring chapter's song, drums, brightness and dynamics close to the reference bed, and ay's vetoes (no jazz
  walking bass, flute, pizzicato, comedy or spy feel; ay 14 Dec). (4) The thread downloads the shortlist itself in ONE
  batch (`rules/ALL.md`, downloads) and measures each file against its reference. (5) GPT picks by ear from the
  files, with ay's complaint restated (`anthropic-skills:gpt-tandem`). (6) Build the swap on the bar grid
  (`<skill>/scripts/songinfo.py`: bar starts, so a cut or jump lands on a downbeat) and check the handover tempo
  (psych 14 Dec: The What at 107.7 BPM cut mid-bar into Radar Focus at 100 BPM, one reason ay heard it as off).
  Say the limit: Epidemic shows no per-track usage counts, so "proven" means curated lists plus a measured match to
  ay's creators. Worked example: `psych-video/gpt-sound-lead/proven-14dec/METHOD-PROVEN-PICKS.md`; psych build tools
  (offline mixer, song swap, cold-open level check) in `psych-video/draft12/code/d1212/` (mixer.py, songswap.py,
  cowin.py, grp.py).
- Licence: Epidemic clears a video only while a plan is active at upload, and the channel must be safelisted in the
  Epidemic account before upload (ay did it 14 Dec for Mister Poppins).
