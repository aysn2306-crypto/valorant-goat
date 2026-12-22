---
name: "stats-video-sound"
description: "Music and sound mix for ay's videos: music beds, ducking, drops, clip-to-voice handovers, levels and the checks before a draft. Use for any music placement, drop, clip audio or loudness work."
---

> Lives in the repo at `.claude/skills/stats-video-sound/`: load it as `stats-video-sound` (the saved `anthropic-skills:stats-video-sound` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/stats-video-sound/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# stats-video-sound: the music and sound pass

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos; the pack carries them at the same paths (refs delta-03). Copy the method, not the content.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/stats-video-sound.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/stats-video-sound.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/stats-video-sound.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

Load first: `ay-video-rules` and the current video's skill. Sound effects: none unless ay asks for one by name (RULES.md
section 8), and never one picked unheard.
Paths are relative to `/mnt/project-files/`. Claude can't listen: everything here is measured, and ay's ears decide.
Sound is one pass over the timeline (no picture re-render), so a sound fix never touches locked picture.
All paths that start `psych-video/` are the psych video's build; another video keeps the same tools under its own folder.


## Files in this skill (open them: they are part of the skill)

This skill's folder is the "Base directory" shown when it loads; `<skill>` below means that folder. Scripts are also kept in the shared folder (path given), copied there from the repo's `kit/` by the
`video-project-bootstrap` skill. Run the shared-folder copy (from kit); the skill's bundled copy in `scripts/` is
the fallback only when the shared-folder file is missing. The two copies are the same file (synced 13 Dec).

| File | What it is | Open it when |
|---|---|---|
| `<skill>/references/images/jxmy-climb-cut-explained.jpg` | how Jxmy's beat climbs and cuts on the outlier (levels against the words) | placing a drop (step 3) |
| `<skill>/references/images/jxmy-clip-handover-levels.jpg` | voice, music and clip levels around Jxmy's clip handovers | step 4 |
| `<skill>/scripts/music_map.py, handovers.py, hold_music_level.py` | draft checkers (live: `psych-video/overnight-9dec/tools/`) | step 7 |
| `<skill>/scripts/sound_check.py` | voice vs bed vs clip levels after ducking (live: `tools/script-screen-check/`); needs earshot from GitHub, ask before installing | step 7, instead of handovers.py RMS once music is ducked |
| `<skill>/references/images/music-map-12-5.jpg` | psych 12.5's music: one Suno song per story part, chorus and cuts on story beats, and where ay said the mood was wrong | step 1b |
| `<skill>/scripts/vo_vs_bed.py` | voice over music per line, rebuilt from the timeline (live: `psych-video/draft12/code/d125/`) | step 7 |
| `<skill>/scripts/prof2.py` | loudness + bass profile of a song every N s, to map its intro/build/drop/chorus (live: `psych-video/draft12/code/d125/`) | step 1b |
| `<skill>/scripts/seam.py, chroma_lag.py, make_loop.py` | find a song's bar length and a clean loop seam, then write the looped copy (live: same folder; make_loop in `psych-video/music/suno-11dec/edits/`) | step 1b, a song shorter than its part |
| `<skill>/scripts/voice_gaps.py` | narration missing under a running bed (psych 12.5 lost 23 s at 15:11; live: `skills/refresh-12dec/tools/`) | step 7 |
| `<skill>/scripts/caster_words.py` | caster words with times (ElevenLabs Scribe) and candidate clip ends | step 4 |
| `<skill>/scripts/drops.py` | finds music drops in a reference (live: `video-research/jxmy-sound/tools/`) | measuring a new reference |
| `<skill>/scripts/reffeat.py, songinfo.py` | measure a song against a reference bed; bar grid of a song (live: `tools/sound-map/`) | step 1 |
| `<skill>/scripts/soundmap.py, soundmap_plot.py, sep_chunks.sh` | whole-video sound map from a voice/music split of a reference (live: same folder); our own draft is measured from exact stems, because the split reads our voice bleed as music | measuring a new reference, council |

## Sources (open the one a step names)
| Study | File |
|---|---|
| How Jxmy drops and brings back music (7 videos, 38 drops) | `video-research/jxmy-sound/JXMY-SOUND-STUDY.md` |
| Clip-to-voice handovers (penguin, Moch, Thatch, Jxmy, 25 handovers) | `psych-video/sound/transitions/SOUND-TRANSITIONS.md` |
| Effects, punch drops, breaths (5 refs) | `psych-video/SOUND-GUIDE.md` (effects part only applies if ay allows effects) |
| Suno prompts by mood, 9 tracks | `psych-video/sound/SUNO-PROMPTS-8DEC.md` |
| Measuring tools (Demucs split, loudness, drops) | `psych-video/sound/TOOLS.md`, `video-research/jxmy-sound/tools/` |

## 1. Music choice

- GPT picks the music by ear from the files; ay gets the verdict and can veto (ay 13 Dec 10:38-11:00: no by-ear
  options for ay, "we just run a GPT study"; GPT leads all music and sound, Claude builds what GPT specifies and
  measures it). No type beats with voice tags.
- **Source: ay's Epidemic Sound account, always first (ay 22 Dec: "We have epidemic sound").** The thread downloads the
  shortlist through ay's signed-in Chrome (`rules/ALL.md`, "Downloads and fetching"). It clears a video only while a plan
  is active at upload and the channel is covered, so check both before posting.
- **Monetisation (ay 11 Dec): ay wants to monetise soon.** Songs made on Suno's free plan can't be monetised, even after
  upgrading (the psych beds are free-plan Suno). Fallbacks, only when ay asks or Epidemic has nothing that fits:
  - **Riot's creator-safe music** (checked 11 Dec, riotgames.com/en/riot-music-creator-safe-guidelines): the Riot Games
    and VALORANT playlists and the Sessions creator-safe albums may be used in monetised YouTube videos. Credit in the
    description: song title, artist, link, "Courtesy of Riot Games". Never Content-ID claim it; songs made with outside
    partners often aren't covered, so only tracks on those playlists.
  - **YouTube Audio Library** (no attribution for most; 15 tracks already measured in
    `valorant-goat-research/music/music_report.md`) and **StreamBeats** (free, monetisable). Check each track's licence
    line before offering it.
  - Suno only if ay accepts no ads on that video, or makes the songs while on a paid Suno plan (say the cost).
- Write Suno prompts by mood per story part (`psych-video/sound/SUNO-PROMPTS-8DEC.md`): style in Style, negatives in
  Exclude, no title credits.
- Songs change only at chapter boundaries (Jxmy; ay 12 Dec T585: a switch inside a chapter is a bug, 12.8 4:54). Mix
  major and minor across chapters (our League music was 98% minor drums). Write prompts
  by mood per part (upbeat, sad, orchestral) as in `SUNO-PROMPTS-8DEC.md`: style in Style, negatives in Exclude.
- A new track (or new section) at a chapter turn. Check every bed's start + length against its track length; when a
  track runs out, roll to the next (draft 9.9 had 9 minutes of silent bed).

## 1b. Fitting songs to the story (the psych 12.5 method; picture `music-map-12-5.jpg`)

1. **One song per story part**, from the part plan (psych: cold open, investigation, pressure, regions, DRX, Los Ratones,
   clutch, ending). Change songs only at a part's turn, with the 1.5 s crossfade.
2. **The mood follows the script inside the part, not just its title** (ay 11 Dec on 5a, T528: "the soundtrack
   throughout the DRX part sounds a bit too hype... It's more about them losing for the first part... a scaling
   orchestral where the start should match the script... at 8:57 sounds like some Avengers music, but we haven't even
   got into the comeback yet"). Map each song's sections (intro, build, drop, chorus, outro) with `prof2.py`-style
   loudness/bass profiles and match them to the part's beats: quiet or sad under the setback, the build under the turn,
   the big section only on the payoff. If a song's big section can't avoid the setback, start it later or pick another.
3. **Place by offset so musical moments land on story beats.** Start the song at the second that puts its drum
   entrance, chorus or last chord on a named word (12.5: 5a's chorus slams on 32b after the "eighty four" silence, its
   final chord on "ever"; 7a's real ending dies away under the last line). Write each placement in the draft notes
   (song, offset, the word it lands on).
4. **Too short for its part:** loop whole bars, never a fade-and-restart. Find the bar length (`chroma_lag.py <song>
   <bpm> <a0> <a1>`), the best seam (`seam.py`), then `make_loop.py <src> <out> <seam s> <jump s>` (sample-exact jump,
   60 ms crossfade), and hide the seam under a ducked clip. Keep ay's original file untouched; the edit is a new file.
5. **Same loudness as the bed ay has been hearing:** new vol = old vol x 10^((old song LUFS - new song LUFS)/20), then
   check voice over bed with `vo_vs_bed.py` (median per line, 13-21 dB).
6. A song's own quiet beat can sound like a dropout (12.4's dip at 2:56.6): run `hold_music_level.py` on every hold.

## 2. The bed under ay's voice

- Music plays almost the whole video (ay 4 Dec), except under clips of any kind (the clip's own sound only; ay 19 Dec
  T751) and planned drops. No unplanned silence: a drop is a ~1 s punch on a payoff, never a bed gap under a line.
- Voice 13-21 dB over the music (Jxmy about 13, documentary up to 20). Steady, not pumping: it lifts only 1-3 dB
  between sentences.
- Song switches crossfade. Never an accidental music cut-out or a silent gap between tracks (ay flagged 6:14 and 8:29 in
  the 9 Dec draft). A planned chapter pause is a choice to name for ay, not a default.
- Coming out of a clip, the bed fades back in over about 1.5 s; never jump from a clip straight into full music + voice.

## 3. Drops (silence is the effect)

- Cut on the word BEFORE the payoff (the name, the number, "but"), never for a whole sentence.
- Punch line: hard cut out (1-2 frames), about 1 s of silence (0.7-1.9), hard back.
- Climb to an outlier: the beat keeps playing on the way up and cuts the instant the camera lands; payoff said in
  silence (2-6 s for the biggest reveal only), then back by a slow fade (4-10 s) or a hard slam a few dB louder.
- Rare: once or twice in the whole video (ay 18 Dec), never at each new graph. Never under a list of numbers or a method.
- Before a video's biggest clip, one black + about 0.9 s silence is allowed.

## 4. Clips into ay's voice and back

1. Measure each clip's integrated LUFS and set its volume: talking clips (streams, interviews, doc speakers) 0 LU
   against ay's voice (window -2 to +1); screaming casters and crowds +2 LU (0 to +3); never outside -4 to +4.
   `vol_new = vol_old * 10^((target_LUFS - clip_LUFS)/20)`; pre-gain with ffmpeg if it needs more than 1.0.
1b. Where a caster or speaking clip ends: `caster_words.py <file> <start> <end>` gives every phrase with its time; end
   0.5 s after the phrase that lands the moment (ay 11 Dec: "when the caster says no way"), not on the shouting after it.
2. Gap from the clip's last sound to ay's first word: 0.2-0.5 s (never under 0.15 or over 0.7). With the +0.5 s clip
   tail rule, ay starts within about 0.1 s of the cut.
3. A 0.1-0.2 s fade on the clip's audio tail, never on a word or mid-shout. The picture cut stays put.
4. Talking clip (interview, documentary, stream): no bed under it either (ay 19 Dec), same handover as step 5.
5. Every clip: music out over 0.5-1 s before it, gone by the clip's first frame; back with ay's first word
   at the normal level or about 1 s after with a 1 s fade, never louder than before.
6. Into a clip: ay's last word, 0-0.3 s, then the clip.
7. Casters over a named play that ay talks over (only when ay asks): the clip sound sits about 8 dB under ay and rises
   between lines.

## 5. Sound effects

- **ElevenLabs is set up for timing, not sound effects** (11 Dec): the cloud key `ELEVENLABS_API_KEY` is used for
  forced alignment (ay's words on the take), Scribe (caster and interview word times, clip ends) and, if ever needed,
  voice isolation. ElevenLabs can generate sound effects, but on the Free plan nothing generated may be used
  commercially, and anything published from it must credit "elevenlabs.io" in the title (elevenlabs.io help: "Can I
  publish the content I generate"). So: no ElevenLabs-made effects or music in ay's videos unless ay moves to a paid
  plan and asks.
- Only an effect ay asks for by name, taken from myinstants.com (downloaded on the PC inside the one batched ask; the
  cloud gets a 403), copied to the video's sfx folder. The video skill says what's allowed (psych: none except the
  Vine boom on the 369 joke).
- If ay ever allows more: on picture events only, about 1.5 a minute at most, never on a talking clip, a quote being
  read or an emotional moment, levels in `SOUND-GUIDE.md` section 2.
- Never pick an effect unheard: Claude can't hear, so ay, or a GPT ear pass that passed the gpt-tandem ear test (memory sound-and-music), auditions every candidate (12.8's Sonniss
  effects were picked by filename and rejected, 12 Dec).
- Placing allowed effects (Zane Hoyer's sound prompt, `video-research/zane-hoyer/STUDY.md` section 6): listen to every
  effect before choosing, never pick by filename; trim each file's leading silence so the hit lands on the frame; a
  click on the press frame, a whoosh swelling through the fastest part of a move, an impact where motion stops; when
  several things move as one gesture, score the gesture once; start each effect low; if an effect masks a word, change
  the effect, never the voice; save the strongest accent for the most important moment and let quiet passages stay
  quiet; keep an effects-only WAV aligned from 00:00. Test: muted, the motion loses weight; on, the viewer notices the
  motion more than the sounds.

## 6. Levels for delivery

- Master to -14 LUFS, true peak -1 dBTP or lower with `uv run tools/qc.py --render <file> --fix` (repo). Normalise
  drafts too, so ay hears them at YouTube level (9.9 was -21.5 LUFS).
- Every audio cut gets a short fade (about 30 ms) so it doesn't click.
- Never join rendered chunks that carry sound (each join adds AAC padding; 9.2 drifted 0.17 s): sound is one pass.

## 7. Check before the draft goes out

1. `python3 <skill>/scripts/music_map.py <timeline.json>`: gaps, restarts, hard cuts, beds past their track. Read its "song
   change" rows against the chapter list: a switch inside a chapter, or a bed under a gameplay clip, is a bug to fix
   (the tool lists them but doesn't judge them).
2. Clip vs voice levels: `tools/script-screen-check/sound_check.py` (default; works with ducked music).
   `handovers.py <render> <timeline.json>` is a quick cross-check only (its RMS misleads once the music is ducked).
2b. **Voice present:** `python3 <skill>/scripts/voice_gaps.py <render> <timeline.json>`: any 1.5 s+ stretch inside a
   spoken line where the render drops 6 dB+ under the talking level (psych 12.5: 15:11-15:34, ay heard only music).
   silencedetect misses this when the bed keeps playing.
   Suno songs fade to silence at the end (Buant at 165 s, Late Night at 196.8 s): roll the bed before the fade with a
   1.5 s crossfade, and check with `hold_music_level.py`.
3. `silencedetect` on the render: every silence over 0.5 s is a planned drop, a planned clip gap, or a bug.
4. Voice over bed: `vo_vs_bed.py <timeline> <music dir> <vo dir>` per line (median 13-21 dB), or ebur128 in 3-4 talking spots.
5. Scratch voice lines cut from older takes can carry leftover words: silencedetect each line for trailing chunks.
6. GPT ear pass: our beds and drops next to a top creator's reel on the same topic, packed as in ay-project-workflow
   8b (`gpt-tandem`); check every GPT claim against the measurements above, and test first that it
   really hears (see 8b).
7. Write the result in the draft report: drops (time, word, length), handovers fixed, loudness. ay judges by ear;
   say what was measured, never that it "sounds good".

## Measuring a new reference (when ay names a channel's sound to copy)

- Split voice from music with Demucs htdemucs (model on ay's PC `Documents\jxmy-sound\model\`; in the cloud, copy the
  .th into `~/.cache/torch/hub/checkpoints` and run `demucs -n htdemucs --two-stems=vocals`; split files over ~25 min
  into 8-min pieces). BS-RoFormer only for short close looks (4x slower).
- Levels every 10 ms (pyloudnorm, EBU R128); drops = bed falls 12 dB+ for 0.5 s+; match every event to caption words
  and to frames. A claimed effect must show as a broadband transient in a speech gap on a spectrogram.
- An AI watcher's sound calls (whooshes, stings, loudness) are leads only: measure each one before it counts.
