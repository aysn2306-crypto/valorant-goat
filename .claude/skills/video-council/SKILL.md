---
name: "video-council"
description: "Blind 5-reviewer critique of a full video draft (script, stats credibility, pacing, graphics) before ay records or uploads. Use when ay asks for the council, a second opinion or an unbiased review of a draft."
---

> Lives in the repo at `.claude/skills/video-council/`: load it as `video-council` (the saved `anthropic-skills:video-council` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/video-council/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# Video council

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos; the pack carries them at the same paths (refs delta-03). Copy the method, not the content.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/video-council.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/video-council.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/video-council.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

Adapted from ay's Roblox `council-method`. One Claude reviewing its own work anchors on its own choices and grades itself kindly, so five fresh reviewers with different viewer personas look at the real draft blind.

**Cost:** 5 subagents reading ~25 images each. Needs ay's OK for subagents (ay's standing rule). Run it once per major draft, not per fix. Cap at ~3 rounds per video.

## 1. Build the pack (no conclusions in it)
Folder: `/mnt/project-files/<video>/council-<draft>/pack/`
- `sheets/`: contact sheets, 4x3 frames, one frame every 2.5 s, timestamp burned top left
  `ffmpeg -i draft.mp4 -vf "fps=0.4,scale=480:270,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{pts\:gmtime\:0\:%M\\\\\:%S}':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.7,tile=4x3" sheets/sheet-%02d.jpg`
- `frames/`: full frames every 4 s (`-vf fps=0.25`), for reading small text.
- `transcript.txt`: every spoken line with its time IN THE VIDEO, from the render itself: ElevenLabs Scribe on the
  whole video in one call (`tools/council/scribe_full.py`, then `scribe_to_txt.py`; bundled in `<skill>/scripts/`, which marks other voices with
  ">>"). This replaces mapping VO timing files. A reference video's YouTube captions are fine for the reference.
- `cuts-measured.txt`: hard cuts per minute, median shot, shots over 20 s, measured the same way for both videos
  (`tools/council/cuts.py`, ffmpeg scdet score 8+).
- For a versus council (our draft against a top creator's video): 1 fps contact sheets of 10x6 tiles at 320x180 with
  the time burned in, the same format for both, labelled A and B only. Brief: copy
  `<skill>/references/REVIEWER-BRIEF-VERSUS.md` (rubric 1-7, RUBRIC TALLY, HERO MOMENTS) and fill its `<...>` parts.
- The script as said, and the method notes (e.g. `MODEL-CURRENT.md`).
- `sound-map.txt`: the measured sound so seats aren't guessing. For both videos: split voice from music with
  `tools/sound-map/sep_chunks.sh` (audio-separator[cpu] with Kim_Vocal_2 on 5-minute chunks, ONE process at a time,
  run detached with setsid nohup; two full-length runs at once were OOM-killed), then `tools/sound-map/soundmap.py` (song and section
  changes, drops, silences, voice over bed per chapter) and 15 s blocks of bed level and movement. The split misreads
  OUR mix (voice bleed reads as music; 14 Dec, psych 12.12): measure our draft from exact stems mixed from the timeline
  (psych worked example `psych-video/draft12/code/d1212/exactmap.py`) and use the split only for the reference. For our draft also
  `music_map.py` output (song per part, gaps, cuts),
  `sound_check.py` / `vo_vs_bed.py` levels, and `caster_words.py` transcripts of every caster or interview clip.
  (12.3's sound picks came from the measured map and ay kept most of them; the 12.5 note on the DRX song's mood shows
  what a map can't tell: list "mood vs the script" as a question for ay's ears.)
- `README.md` (what each file is, title, channel stage, ay's style goal) and `REVIEWER-BRIEF.md` (copy `<skill>/references/REVIEWER-BRIEF.md` and fill its `<...>` parts; newest real one:
  `psych-video/council-12.9-vs-moch/REVIEWER-BRIEF.md`). `<skill>` is this skill's folder (the "Base directory" shown
  when it loads).
- Never include our audits, AY-NOTES, RULES or past review results: reviewers must not see our conclusions.

## 2. Fix the rubric before reading any review
1 Hook and retention (is there ONE question the video answers, asked early and answered last?), 2 Clarity, 3 Credibility of stats and method, 4 Graphics readability and variety, 5 Fan sanity, 6 Sound and music use (structure, not track taste), 7 Story and ending (does the end pay off the title and the opening image?).
On a versus council each seat also writes one RUBRIC TALLY line per item: "A clearly / A slightly / even / B slightly /
B clearly" with up to 8 words of why. The chair adds them up across seats; that is the scored verdict, compared with
the last council's. It scores the gap to the reference, never our draft on its own.
**Hero count (ay 14 Dec):** the chair counts hero moments (one-off set pieces built for one beat) in both videos from
survey sheets (`tools/council/condense.py`, one frame every 4 s) and writes `HERO-BALANCE.md`: count, seconds, share
of runtime, spacing, where they fall by chapter. The motion-designer seat answers the same question blind.

## 3. Five seats, spawned in ONE message, in the background
Each prompt = "read REVIEWER-BRIEF.md and follow it" + persona. Default seats for a stats/GOAT video:
1. **Hardcore fan / stats nerd**: wrong facts, names, title counts, rankings fans will laugh at. May web-check single facts (one real source for the field).
2. **Casual player on a phone**: jargon, confusion, lecture stretches, text too small, scroll-away points.
3. **Data scientist skeptic** (MachineLoLing audience): overclaiming, arbitrary weights, missing uncertainty, misleading axes, where one line of shown working adds credibility.
4. **YouTube editor / retention**: first 30 s, slow stretches, screen hold times, repeated chart shapes, open loops, reveal placement.
5. **Outsider** (sports-GOAT fan who never played the game): does the premise and story work without game knowledge.
Swap seats to fit the video (e.g. a Valorant pro-scene fan, or a gear reviewer for a peripherals video). Mixed
council (12.9 vs MOCH, 12 Dec): blind A/B of our draft against a top creator's video on the same topic, packed the same
way for both, with a motion-designer seat and a sound-supervisor seat reading the measured sound map; then a GPT ear
pass on both soundtracks (ay-project-workflow 8b, `gpt-tandem`), since no seat can hear.
 When ay can't
drag files (overnight), say so and list the ear pass as a morning option; never let a seat's sound verdict stand as heard. Output shape is fixed in the brief: verdict, click-away point, 3 strengths, up to 8 problems with timestamp + evidence + concrete fix + type, one change. No scores.

## 4. Merge (the chair is you)
- Reviewer rules in the brief: read only inside the pack, at most 5 images per message, no web search except the fan
  seat on the field's real source. Seats are background agents; the chair keeps working while they run.
- Save each raw review to `council-<draft>/reviews/seat-N-<persona>.md`.
- Group the same problem raised by several seats. Rank by: number of seats x severity x cost to fix (cheap graphic fix > re-record).
- Check every FACT claim yourself against the video's model file and a real source for the field before listing it. Drop wrong ones and say so.
- Check every fix against `RULES.md`, `LOCKED-VISUALS.md`, every AY-NOTES file AND the rules in the job skills
  (`gameplay-clip-editing`, `stats-graph-build`, `stats-video-sound`): if a fix would undo something ay locked or break a
  rule, keep it out of the main list and put it under "conflicts". Lesson: 12.3's pick 8 (push in on gameplay to show an
  account name) broke the no-zoom rule, went into 12.4, and ay flagged it on 12.5 ("why did you do that weird zoom in?").
- Write `council-<draft>/COUNCIL-FIXES.md`: top fixes (each: what, seats that raised it, evidence timestamp, exact fix, needs re-record yes/no), then lower ones, then dissent (where seats disagreed), then the conflicts list. Add an INDEX.md line.
- Do NOT apply fixes. Label every item as a council suggestion, so ay can tell council picks from ay's own notes (ay
  11 Dec: "was this final draft council decided?... I want to see that list one more time"). Show the video's ideas
  list (IN/OUT) beside it. Bring the top 5-8 to ay (via the coordinator, main chat) to pick; full re-record lines get their full text.

## Honest limits
All seats are the same model family, so this reduces bias but doesn't remove it. Seats can't hear the audio (they read the timeline), so voice delivery, mix and the music need ay's ears. Real viewer data (retention, comments) beats the council once the video is out.
