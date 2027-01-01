---
name: "ay-video-rules"
description: "Load with the job's own skill in every Mister Poppins video thread (League, psych, Valorant, gear, any topic), whatever the job (draft, rebuild, scene fix, ay's notes, clips, graphs, music, script), and again before anything goes to ay: ay's standing video rules as steps, with the pre-delivery checklist in references/."
---

> Lives in the repo at `.claude/skills/ay-video-rules/`: load it as `ay-video-rules` (the saved `anthropic-skills:ay-video-rules` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/ay-video-rules/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# ay-video-rules: how every video thread works

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos (refs delta-03 carries them). Copy the method, not the content.

## Live rules
What is newer than this file is in `rules/ay-video-rules.md` of this repo and wins over it. Read it with the skill, from `main`:
`git -C <clone> show origin/main:rules/ay-video-rules.md` (no clone: the same path on raw.githubusercontent.com, repo
`aysn2306-crypto/valorant-goat`). If it can't be read, say so in the first reply. New rules go there, not here.

Facts about one video (title, current draft, cut state) live in that video's own skill.
File paths below are relative to `/mnt/project-files/` unless they say otherwise.

## Files, tools and the pre-delivery checklist (in references/, read fresh at the step that needs them)
- `<skill>/references/PRE-DELIVERY-CHECKLIST.md`: open it and tick every line before ANY draft or script copy reaches
  ay. It lives in its own file so a compaction can't cut it off.
- `<skill>/references/SOUND-BUILDS-PACKAGING.md`: sections 9-12 (sound, graph timing, builds and renders,
  packaging), read at those steps.
- `<skill>/references/TOOLBOX.md`: the files bundled in this skill, the measuring tools and which skill carries each,
  and where to look things up. Open it before picking a tool or a reference.

## 0. Start of every video thread
The start page (the repo's `CLAUDE.md`) has the order and the table of which skill each job loads; `rules/ALL.md` has talking to ay,
questions, honesty, files, the PC and models. Neither is repeated here. On top of them, a video thread:
1. Loads the current video's own file, `<video>/VIDEO-SKILL.md` in the shared folder (made from
   `<skill>/references/VIDEO-SKILL-TEMPLATE.md` once its plan is locked).
2. Reads its row in `KNOW-HOW.md` and opens every file that row names. Skills load with the Skill tool, never from a shared-folder copy.
3. Opens its first reply with: `Skills loaded: <names> · Files opened: <paths>`, only what was really loaded or opened.

## 1. Video-only lines on talking to ay
- When a reference is discussed, show the reference image.
- Names: check on the field's own source (Liquipedia, Leaguepedia, vlr.gg; the maker's page for gear).

## 2. Working rules
- **No length target.** Never cut anything to hit a runtime. A length or trim target counts only when ay gives it; a line that
  drags is our call (`rules/ALL.md`, "Decide, don't ask"): keep the longer version and name the cut. ay's own lines and ideas stay in.
- Log every idea in the video's `AY-IDEAS-AUDIT.md` the moment ay gives it, and build it into the next draft.
- Log every note the same day in that draft's `AY-NOTES-*.md` and the video's ledger. A new kind of mistake becomes a line in
  `quality-bar/QA-GATE.md`, and a check in `qa_gate.py` where a machine can see it.
- Research, script, graphs, clips and downloads are finished first; then ONE build, one version, never two variants to compare
  unless ay asks. A council runs when ay asks for one.

## 3. Reading ay's notes
1. Read each note literally. If it can mean two things, keep what ay didn't clearly name, take the most likely meaning and say which.
2. Confirm WHICH graph or clip by its timestamp in the draft ay watched before changing anything.
3. **Change only what ay names.** A one-word label fix changes that label, not the graph. A 5 s fix renders those seconds, not
   30 s around them. Free changes only on drafts ay hasn't watched.
4. Restore anything that changed without being asked.

## 4. Files
- Folders on ay's PC: Documents and Videos, allowed once on day one. Downloads: `Videos\ref-downloads\<video>\` (an SSD folder only
  once ay names it). List each clip's line, link, in/out and reason, and download them all before the build.
- Big files: commit to the PC in ~25 MB `zip -0` parts + JOIN .bat; stage from the PC under 400 MB; verify by decoded
  stream MD5. Third-party footage or frames never go in the public repo.

## 5. Script and voice

- Load `goat-script` and run it in full (`references/AY-VOICE.md`, `voice_check.py` at zero FAIL against what ay made up,
  `check.py`, cold line-by-line read) before any script reaches ay, for every version. Keep chapter headings in every copy.
- Never "AI" in the voice (say "model"). No "honestly", no filler like "some of it surprised me", no lines reused from
  earlier videos. Keep ay's softeners ("I'd just like to say", "feel free to", "you guys").
- Quote ay from the RECORDED transcript, never from a script.
- Every claim is proven with data or a model, or marked as ay's opinion (game-specific, never abstract).
- One question the whole video answers, asked early and answered last; every part feeds it (ay 11 Dec: without it
  "they could just click off whenever they want"). Stakes before every comeback; a spoken bridge at every switch of
  player or story; never the same topic twice. When ay gives a line, use ay's words at ay's length.
- Lead into a clip like MOCH: stop before the action and ask the question the clip answers.
- Voice edits: ay's LAST take of every line; no repeats, stumbles, doubled syllables or half words at cuts; never keep
  a sentence ay abandoned; never drop a piece of a sentence. Give ay the full line text for any re-record. After each
  recording, add every line ay changed or made up to `voice-skill/AY-FREESTYLE.md`.

## 6. Data and claims

- Named, validated methods (win probability added, plus-minus, Elo with opponent strength, skill ratings), never plain
  KDA or gold difference as proof. Explain each model once with a worked example, MachineLoLing-style.
- Fan sanity check every result against what fans know; a number that looks wrong to a viewer is cut or explained.
- Every judgement call inside a model (caps, weights, cut-offs, pools) is ours to make: test it, write it down with the reason and
  the other option's result, and name it to ay with the draft.
- Never call a real effect "negligible" or "no difference"; a % gap is never "points"; exact figures, no "about".
- A number said in the voice is on screen when it's said.

## 7. Graphics

- **Reference first:** every graph, card, transition and source display copies a named reference IMAGE from a
  professional creator (Jxmy, MachineLoLing, Vox...; frames in `video-research/`), never our own earlier video.
  Pick it by its job: what is said over it, why the picture is there, and whether our line needs the same (`video-reference-study`, section 1). Nothing fits: say so. Build with the frames open, save a side-by-side (ours | ref) and register it in
  `quality-bar/REF-REGISTRY.csv`. No self-scores: list differences.
- **Open the reference image, every time.** Pick the frame from a contact sheet
  (`<skill>/scripts/refsheet.py`), the finished one, and make the side-by-side from that frame file with
  `<skill>/scripts/sbs.py`, never from an older side-by-side. Then open the side-by-side and check the ref half.
- Both axes named, with values; `graph_check.py` at zero FAIL. Vary chart shapes. Short titles, no explanation text under them, +N arrows instead of text labels.
- Few words; labels 28 px+ at 1080p, inside the chart, never overlapping, cut off, crossed by a line, or covered by a
  logo or photo. No source lines, method lines or internal codes on screen (they go in the description).
- Elements appear on the word that names them (cue words are prefix matches: "six" hits "sixty"; pick a unique word and
  check the frame). Stats revealed one at a time, top to bottom. Animation follows directional words.
- Never show the same fact or graphic twice. Never leak a ranking before its reveal. No Riot/Valorant logos.
- Player photos: HD stock/press photos from the right era, never match-video frames, never a still in place of footage.
- Quotes: a player quote is his interview clip or the real source page; sources shown Jxmy-style (surrounding text,
  only the quote highlighted, zoom to the line being read, no sign-in clutter). Fan quotes are real, never invented.
  Never gameplay under a quote.
- ay's 12.5 graph notes (stats-graph-build step 4b): every graph earns its place; every number carries its unit;
  lines draw in 1-2 s; tied dots show their count; brackets sit exactly on the values they join; no decoration nobody
  asked for; no statistic on a joke; real comments keep their usernames.
- Remotion: graphics are a pure function of the frame (no CSS animation, seeded random only), rendered at concurrency 1.

## 8. Footage and clips

- **What's on screen matches what's said, every moment.** Keep a sentence-by-sentence shot list (line, visual, ref or
  source file). Every line that names a play shows THAT play. A line about drafting shows a draft, about strategy shows
  coaches, about mentality shows behind-the-scenes. No 20 s on one thing.
- We're a graph channel: gameplay ONLY for the exact play being said; never ambient gameplay under the voice; setups
  and questions get a graphic. Gameplay at normal zoom unless ay asks.
- Before placing any clip: frame sheet every 0.25-0.5 s and transcribe it (whisper word timestamps). Labels lie; check by eye.
- **Clock proof for every named play (ay 11 Dec), required before any draft:** take the play's game time from Riot
  data or the kill banner, find its clip second with `tools/footage-eyes/eyes.py clock`, and check with ElevenLabs
  word times that the event lands 2-3 s after the word that names it (ay 12 Dec, T609), in the order said. Write it in the
  draft's NAMED-PLAYS file (`quality-bar/QA-GATE.md`); a row without a measured clock is UNVERIFIED.
- Gameplay clips follow `gameplay-clip-editing`: one play uncut with casters, never cut inside a fight,
  never the same play twice in a row. The line names the play, then 2-3 s of gameplay with casters before the event
  (T609: no back-timing onto the word); no backing music under any clip (ay 19 Dec); end on the caster beat ("No way!"),
  found with `caster_words.py`; full broadcast frame, no zoom or push-in even when a review suggests one; the source must run past its slot (no still).
- B-roll shows the same feeling as the words, literally (better at Worlds = trophy lift; worse at home = losing,
  frustrated). When fans know an iconic moment for the point, use that one.
- Speaking clips end about 0.5 s after the last word, never mid-sentence or mid-thought, and before the source cuts to
  its next shot (ffmpeg scene detect + a frame sheet of the last second).
- Prefer an existing YouTube clip with a top-right credit (or ay's screen recording) over cutting our own.
- No filler clips, no tags or labels nobody asked for. Cinematic endings fade out. Never a held or frozen last frame
  at the end of the video or of a clip (ay 13 Dec 21:40: it "looked weird").
- Credit other creators on screen when we use their idea.

## 9-12. Sound, graph timing, builds and packaging (in references/)

Open `<skill>/references/SOUND-BUILDS-PACKAGING.md` before any music or sound work, graph timing, build or
render, and any title, thumbnail or upload text. Key ones: music picked by GPT's ears, never
by-ear options for ay; effects only on movements (`sound-effects`); songs change only at chapter boundaries, no music under
any clip; never cut a graph before it finishes; drafts half size, 1080p only for the final; only changed
scenes render and every unflagged scene of a watched draft is LOCKED; a full render only when the change touches every scene. A
title ay chose is never re-offered.
