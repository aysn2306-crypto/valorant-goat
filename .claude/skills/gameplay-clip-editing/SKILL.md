---
name: "gameplay-clip-editing"
description: "Find, cut and time gameplay clips (League, Valorant or any game) under ay's narration like MOCH, GGN and Myth: name the play, let 2-3 s of gameplay and casters lead into it, end on the caster beat. Use for any gameplay clip placement, fix or check."
---

> Lives in the repo at `.claude/skills/gameplay-clip-editing/`: load it as `gameplay-clip-editing` (the saved `anthropic-skills:gameplay-clip-editing` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/gameplay-clip-editing/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# gameplay-clip-editing

Was `league-clip-editing` (never saved under that name). Built from measured studies (paths under
`/mnt/project-files/`): `video-research/moch-gameplay/MOCH-GAMEPLAY-STUDY.md` (MOCH Chovy + Faker videos, 11 Dec) and
`video-research/league-clip-editing/STUDY.md` (GGN, Myth, 10 Dec), plus what worked and failed in psych draft 12.4/12.5
(ay's notes 11 Dec 21:53, ledger rows T518-T551). Load with `ay-video-rules` and the video's own skill. Open the study
files; don't work from this summary alone.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/gameplay-clip-editing.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/gameplay-clip-editing.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/gameplay-clip-editing.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

## Files in this skill (open them: they are part of the skill)

This skill's folder is the "Base directory" shown when it loads; `<skill>` below means that folder.
Scripts are also kept in the shared folder (path given), copied there from the repo's `kit/` by the
`video-project-bootstrap` skill. Run the shared-folder copy (from kit); the skill's bundled copy in `scripts/` is
the fallback only when the shared-folder file is missing. The two copies are the same file (synced 13 Dec).

| File | What it is | Open it when |
|---|---|---|
| `<skill>/references/images/good-backtimed-play-14m28.jpg` | the clip ay called "spot on" on 11 Dec (psych 12.5, 14:28); on 12 Dec ay asked for 2-3 s more gameplay before the event (T609), so copy its feed and caster handover, not its timing | before placing any named play |
| `<skill>/references/images/bad-push-in-15m46.jpg` | a push-in on gameplay that ay called "weird" (a council idea): never zoom | before any zoom, or when a review suggests one |
| `<skill>/references/images/bad-footage-runs-out-17m45.jpg` | the source ran out and the render held a still for 8.3 s | before delivery |
| `<skill>/references/images/ref-patterns-ggn-myth.jpg` | how GGN and Myth frame gameplay under narration (full broadcast frame, HUD kept) | before choosing an in-point |
| `<skill>/references/images/zoom-ours-vs-refs.jpg` | our crop zoom next to the pros' full frame | before any zoom |
| `<skill>/references/images/ours-draft11-fails.jpg` | draft 11 clips that broke these rules | clip checks |
| `<skill>/references/images/C4n-rengar-before-after.jpg` | a rule fix done right: the kill moved onto "having fun" | making a fix as a switch |
| `<skill>/references/images/moch-chovy-sheet-001.jpg` | 1 frame a second of MOCH's Chovy video (full set: `video-research/moch-gameplay/chovy/sheets/`) | step 1, how a named play runs |
| `<skill>/scripts/caster_words.py` | caster (or interview) words with times via ElevenLabs Scribe, and candidate clip ends (live: `skills/refresh-12dec/tools/`) | step 3, every clip with casters or speech |
| `<skill>/scripts/footage_freeze.py` | flags footage that turns into a still on the render (live: `skills/refresh-12dec/tools/`) | step 5 |
| `<skill>/scripts/clip_check.py` | SOFT/SHORT/REPEAT flags on a render + timeline; needs OpenCV (live: `video-research/league-clip-editing/tools/`) | step 5 |
| `<skill>/scripts/footage-eyes/` | eyes.py (meaning search, League HUD clock, kill banners, shot list) + setup.sh (live: `tools/footage-eyes/`) | steps 2 and 5 |

**Look at the pictures, not the notes.** Every frame you choose, build from or compare against is opened with Read in
this thread, and you write one line of what you saw before using it. Files opened go in the first reply.

## 1. Decide what the clip is for (MOCH's three uses)
- **(a) Illustration, 2-7 s:** a general line over short pieces of the subject (a result line over the nexus). No
  casters. We're a graph channel, so only when the line is about that exact player or result.
- **(b) One named play, 10-30 s, uncut:** setup sentence, narration over the build-up of the SAME feed (no backing music under gameplay, T610),
  stop on the question the play answers or on the words that name the action, then the casters take the payoff,
  then about 1.5 s more.
- **(c) A game told as a story, 60-137 s:** narration and caster bites alternate over one game, jumping forward only
  between beats.

## 2. Pick the right clip
- **The iconic one.** When fans know a famous moment for the thing you're saying, use that one (ay 11 Dec: the
  Faker phone-roll catch, not a random ad, for Faker and Karina). Search the footage library by meaning
  (`eyes.py search "a player diving to catch a phone"`) before asking for a download.
- **B-roll says the same feeling as the words, literally** (ay 11 Dec, T524): "better at Worlds" = lifting the
  trophy, hugging; "worse at home" = losing, frustrated, a runner-up medal. A neutral shot under an emotional line
  "doesn't fit the script".
- **Find the play by its clock, not its label.** Riot match data (or the kill feed) gives the game time; `eyes.py
  clock <clip> 28:51` finds that second in a League VOD. Valorant: use the round number, score and round timer on the
  broadcast HUD and the kill feed (vlr.gg match page gives round-by-round results); read them by eye from upscaled
  crops until footage-eyes has a Valorant reader.
- **Two files of one broadcast:** match them by one shared frame (the same kill banner) to get their offset, then
  take the cleanest piece. That's how the 14:28 Galio clip was found.
- **Long enough for its slot.** The source must run past the segment's end (in-point + slot length); otherwise the
  render holds a still (psych 12.5, 17:45.7, ay T518).

## 3. Lead into the play, then let it breathe (ay 12 Dec T609; replaces landing the event on the word)
The line names the moment, then 2-3 s of gameplay with casters run before the event; never narrate over the caster
call. Start on the play's decisive setup (the Taliyah wall with Peyz beside it), not an earlier pick ay didn't ask for.
No backing music under gameplay: casters and game sound only; music stays under interviews, POV and streams (T610).
The steps below still find the second.
1. Get the event's second in the source file (the flash, the kill, the steal): frame strip at 0.25 s around it.
2. Split the narration line at its natural pause so one piece names the action ("Then Faker flashed onto knight and
   taunted him,"). Get that piece's length from the voice file (ElevenLabs forced alignment on the real take).
3. In-point = event time - (piece length + 2 to 3 s). The piece plays over the build-up of the same feed and the event
   lands 2-3 s after the words that name it. Never the other way round (event before its words).
4. The casters carry the 2-3 s lead-in and the event, and run uncut to the payoff (ACE, kill, nexus) + about 1.5 s
   (`pclip` in the psych planner; level +2 LU over ay's voice; music out).
5. The next narration piece goes back on the graphic or panel, its own clock lined up to its cue word.
Check on the render: the event frame is 2-3 s after the naming word, and casters are already audible before it.

## 4. Cutting and ending
1. Never cut seconds out of a fight. MOCH's 35 cuts inside gameplay were all clock-continuous (camera, player-cam or
   replay switch) or skipped 2-19 minutes between beats. Two kills 7 s apart stay one shot.
2. Skip time only between beats, and the voice says the jump.
3. **Full broadcast frame with the HUD**, or the broadcast's own close or replay camera. **No crop zoom and no
   push-in, whoever suggests it** (a council pick did, ay 11 Dec: "why did you do that weird zoom in? Couldn't you just
   kept the gameplay normal?"). Only exception so far: the knight gold-card shot in the psych video.
4. Never one play twice in a row. A replay only after the live play, with narration explaining it.
5. **End on the caster beat** (ay 11 Dec T527/T536: "8:39 maybe, when the caster says no way. I know you can
   understand sound now"). Run `caster_words.py <file> <start> <end>`: it lists every caster phrase with its time
   and a candidate end 0.5 s after it (or just before the next word). Pick the phrase that lands the play ("No way!",
   "are you kidding me?"), not the shouting that follows. Then check the source camera doesn't cut inside that last
   0.5 s (ffmpeg scene detect + a frame strip). Caster bites: median about 9 s, climaxes 20-25 s; longer needs a reason.
6. Casters within about 2 LU of ay's voice; 0.2-0.5 s from the casters' last sound to ay's first word.

## 5. Lead-ins and switches
- The first frame matches the first words ("In game two, [player] dies on an invade" lands on the invade).
- Say the stakes in fan words (gold, who's alive, the series score, what's on the line for this player), then stop on a
  question ("So there's no way he goes for that play, right?"). The play answers it.
- **A new player or play gets a spoken bridge** (ay 11 Dec T537): "Now on to [player], the leader of our list, and his
  big play", never a hard switch from one player's play to another's.
- Write lead-ins with `goat-script` and run copy_lint.

## 6. Proof for every clip (required before any draft)
1. Game clock: Riot data or the kill banner, found in the clip with `eyes.py clock` (QA-GATE clock-proof row). Read
   clocks by eye from upscaled HUD crops when OCR fails (480p).
2. Word time: ElevenLabs forced alignment; the event lands 2-3 s after the word that names it (T609), events in
   the order said.
3. Frame strip of the span (1 fps, 0.25-0.5 s around the event and the end) and look at it.
4. `clip_check.py` on the render (SOFT, SHORT, REPEAT each get a verdict; use (a) result shots may be SHORT) and `footage_freeze.py <render> <timeline>`
   (any still inside footage is a bug unless the broadcast itself paused).
5. The voice is really there: `voice_gaps.py` from `ay-draft-fix-gate` (psych 12.5 lost 23 s of narration and casters
   at 15:11 under a running music bed, and nobody heard it before ay).
6. A fix to a watched draft goes in with `swap_scene.sh` + `check_swap.py` (sound byte-identical) and a before/after frame.

## 7. What goes to ay
- A clip choice that changes the sound or what ay liked, any cut, any download (one batched ask, typed OK, game clock
  in/out), and any review idea that breaks a rule here (it goes in the conflicts list, never into the draft).
- Pure rule fixes (wrong in-point, play not on screen, clip runs past its caster beat) are applied as switches and
  shown with proof.
