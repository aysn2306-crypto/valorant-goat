---
name: "ay-video-rules"
description: "Use at the start of every Mister Poppins video thread (League, psych, Valorant, gear, any topic) and again before any draft, script copy, graphic or clip goes to ay: ay's standing video rules as steps, with the pre-delivery checklist in references/."
---

> Lives in the repo at `.claude/skills/ay-video-rules/`: load it as `ay-video-rules` (the saved `anthropic-skills:ay-video-rules` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/ay-video-rules/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# ay-video-rules: how every video thread works

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos (refs delta-03 carries them). Copy the method, not the content.

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/ay-video-rules.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/ay-video-rules.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ay-video-rules.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

ay's newest explicit message wins over anything here. When ay gives a new rule, add it to
`/mnt/project-files/RULES.md` the same turn and tell the coordinator, so this skill can be updated.
Facts about one video (title, current draft, cut state) live in that video's own skill.
File paths below are relative to `/mnt/project-files/` unless they say otherwise.

## Files, tools and the pre-delivery checklist (in references/, read fresh at the step that needs them)
- `<skill>/references/PRE-DELIVERY-CHECKLIST.md`: open it and tick every line before ANY draft or script copy reaches
  ay. It lives in its own file so a compaction can't cut it off.
- `<skill>/references/TOOLBOX.md`: the files bundled in this skill, the measuring tools and which skill carries each,
  and where to look things up. Open it before picking a tool or a reference.

## 0. Start of every thread (do all of it before any work)

1. Load skills with the Skill tool, by the job:
   - every thread: `ay-project-workflow` FIRST (ay's rules for every project, HANDOFF.md
     included), then this skill + the current video's own file (`<video>/VIDEO-SKILL.md` in the shared folder, made
     from `<skill>/references/VIDEO-SKILL-TEMPLATE.md` once its plan is locked; the old psych video used a saved skill)
   - script: `goat-script` (run the shared-folder `skills/goat-script/check.py`)
   - first day of a new project: `video-project-bootstrap`; start of a new video:
     `new-video-kickoff`
   - data, models, fact checks for any field: `stats-data-sources`
   - working with GPT-6.3 Astra (packs, ChatGPT Project, Chrome): `gpt-tandem`
   - title, description, chapters, thumbnail prompts, comments: `ay-video-packaging`
   - graph, card or source page: `stats-graph-build` + built-in `dataviz`; a NEW reference: also
     `video-reference-study`
   - gameplay clips: `gameplay-clip-editing` (was league-clip-editing)
   - music, drops, clip audio, loudness: `stats-video-sound`
   - recording sheet, takes, re-records: `ay-voiceover`
   - any draft, rebuild or scene fix: `ay-draft-fix-gate`
   - review: `video-council`
   - Remotion: the repo's `remotion` / `remotion-official` skills
   - ay going to sleep or away for hours: `overnight-run`
   Never read a shared-folder SKILL.md copy instead.
2. Read `RULES.md` in full, then your row in `KNOW-HOW.md`, and open every file that row names. Where a row names a
   skill's SKILL.md in the folder, load the account skill with the Skill tool instead.
3. First reply opens with: `Skills loaded: <names> · Files opened: <paths>`. Name only what you really loaded or opened.
4. Check project memory before asking ay anything.

## 1. Talking to ay

- Questions, judgement calls and answers go to the **main project chat through the coordinator**, never inside a thread.
- Always answer in words. Never an emoji alone.
- Honest verdict first on ay's ideas (good / weak / wait, and why). Once ay decides, do it; don't argue it back down.
- Only real creative choices go to ay, with a recommendation. Never ask "go" on a process step.
- **Approvals list:** whenever anything needs ay, the coordinator posts ONE numbered list in the main chat of every open
  approval: decision cards, typed download OKs (exact words to type + link to the thread), connect prompts, keep/cut
  calls. Give the coordinator your items in that shape.
- When a reference is discussed, show the reference image.
- Never say done, used or studied unless the file is in `/mnt/project-files` and you opened it. Say where every input came from.
- Shortcuts: take a clearly better route without asking, but say up front what you did differently from the ask and
  why. When ay names a method ("watch tutorials", "only edit that part"), do it exactly that way.
- ay talks by voice: check every name on a real source for the field (Liquipedia, Leaguepedia, vlr.gg; the maker's
  page for gear) before it reaches a script or the screen.

## 2. Working rules

- **Model tiers (ay 3 Dec):** Opus 5.5 by default. Fable 5.2 only for Blender, hero graphics and the final script
  pass. Sonnet 5.5 low only for pure chores (copy/move files, transcript downloads, frame grabs). A cheap-model thread
  that hits judgement work stops and asks to be restarted on Opus. Effort: low chores; medium research, clip logging,
  studies, upload text; high scripts, graphics, edits, renders, audits; xhigh model/stat maths and final-draft
  assembly. Never max.
- No subagents or deep research without ay's OK (the council skill counts as OK when ay asks for a council).
- At most 4 working threads. Cap review loops at about 3 rounds. Never go idle: use waits for prep and reference work.
- **No length target.** Never cut anything to hit a runtime on your own. A length or trim target only counts when ay
  gives it; trims are proposals, and ay decides every cut.
- **ay's ideas go into the next build by default (ay 12 Dec).** Log every idea in the video's `AY-IDEAS-AUDIT.md` the
  moment it's given and build it; if a fact blocks it as said, build the closest true version and say so in one line.
  Only a real fork is a question. A recommendation to cut is a question; the idea stays in until ay answers.
- Every note ay gives is logged the same day in that draft's `AY-NOTES-*.md` (and the video's ledger), and every new
  kind of mistake becomes a line in `quality-bar/QA-GATE.md` (and a check in `qa_gate.py` where a machine can see it).
- **Fix everything before building.** Research, script, graphs, clips and downloads are done first; then ONE build,
  one version only, never two variants for ay to compare (unless ay asks).

## 3. Reading ay's notes

1. Read each note literally. If it can mean two things, keep what ay didn't clearly name and ask.
2. Confirm WHICH graph or clip by its timestamp in the draft ay watched before changing anything.
3. **Change only what ay names.** A one-word label fix changes that label, not the graph. A 5 s fix renders those
   seconds, not 30 s around them. Nothing ay liked gets "improved". Free changes only on drafts ay hasn't watched.
4. **Regression rule:** a fix ay asked for never comes back. Restore anything that changed without being asked.

## 4. Files and ay's PC

- One home: `/mnt/project-files`. Anything made or downloaded on the PC is copied there (one folder per source) and
  gets an `INDEX.md` line before any thread relies on it. Never depend on a file only on the PC or only in your container.
- A full shared folder refuses writes silently: check space first, re-read what you wrote. Archive to ay's PC before
  deleting anything worth keeping (ay-project-workflow section 7).
- PC work (YouTube, downloads, local files) runs in the background: never take focus (ay games on it), never
  `Start-Process`/`start`. Folders: Documents and Videos, approved once on day one (video-project-bootstrap); no other
  folder request without ay. Downloads: `Videos\ref-downloads\<video>\` (an SSD folder only once ay names it).
- **Downloads need ay's typed OK in the thread.** Batch every download for a job into ONE ask, listed before the build
  (line, link, in/out, reason), with the exact words ay types.
- Big files: commit to the PC in ~25 MB `zip -0` parts + JOIN .bat; stage from the PC under 400 MB; verify by decoded
  stream MD5. Third-party footage or frames never go in the public repo.
- Outside AI watchers (GPT-6.3 Astra): a pointer only, never proof of motion, timings, sound, facts or judgements.
  Packs and Chrome use as in ay-project-workflow 8b.

## 5. Script and voice

- Load `goat-script` and run it in full (side by side with Jxmy transcripts + ay's recorded speech,
  `check.py`, cold line-by-line read) before any script reaches ay. Keep chapter headings in every copy.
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
  recording, add what ay changed to `video-research/VOICE-GUIDE.md` ("How ay talks").

## 6. Data and claims

- Named, validated methods (win probability added, plus-minus, Elo with opponent strength, skill ratings), never plain
  KDA or gold difference as proof. Explain each model once with a worked example, MachineLoLing-style.
- Fan sanity check every result against what fans know; a number that looks wrong to a viewer is cut or explained.
- Every judgement call inside a model (caps, weights, cut-offs, pools) goes to ay as a question BEFORE it's applied.
- Never call a real effect "negligible" or "no difference"; a % gap is never "points"; exact figures, no "about".
- A number said in the voice is on screen when it's said.

## 7. Graphics

- **Reference first:** every graph, card, transition and source display copies a named reference IMAGE from a
  professional creator (Jxmy, MachineLoLing, Vox...; frames in `video-research/`), never our own earlier video.
  Pick it by what the line must show and the shape of the data, saved at full quality. Build with the frames open, then save a side-by-side (ours | ref) and register it in
  `quality-bar/REF-REGISTRY.csv`. No self-scores: list differences.
- **Open the reference image, every time.** Pick the frame from a contact sheet
  (`<skill>/scripts/refsheet.py`), write one line of what it shows, and make the side-by-side from that frame file with
  `<skill>/scripts/sbs.py`, never from an older side-by-side. Then open the side-by-side and check the ref half.
- Real axes. Vary chart shapes. Short titles, no explanation text under them, +N arrows instead of text labels.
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
  (T609: no back-timing onto the word); no backing music under gameplay (T610); end on the caster beat ("No way!"),
  found with `caster_words.py`; full broadcast frame, no zoom or push-in even when a review suggests one; the source must run past its slot (no still).
- B-roll shows the same feeling as the words, literally (better at Worlds = trophy lift; worse at home = losing,
  frustrated). When fans know an iconic moment for the point, use that one.
- Speaking clips end about 0.5 s after the last word, never mid-sentence or mid-thought, and before the source cuts to
  its next shot (ffmpeg scene detect + a frame sheet of the last second).
- Prefer an existing YouTube clip with a top-right credit (or ay's screen recording) over cutting our own.
- No filler clips, no tags or labels nobody asked for. Cinematic endings fade out. Never a held or frozen last frame
  at the end of the video or of a clip (ay 13 Dec 21:40: it "looked weird").
- Credit other creators on screen when we use their idea.

## 9. Sound

- Music is picked by GPT's ears, not ay's (ay 13 Dec 10:38-11:00: "Why are you giving me sound and music by ear
  options? Then we just run a GPT study"): never send ay by-ear options. Picks follow the method in `stats-video-sound`
  step 1 (references measured, curated pools, GPT listens to the files); ay gets the verdict and can veto a song (ay
  vetoed one on 14 Dec: "sounds like Pink Panther"). For a video meant to earn: monetisation-safe first (Riot's
  creator-safe playlists and Sessions albums with their credit line, YouTube Audio Library, StreamBeats); Suno free-plan
  songs can't be monetised. One song per part, its mood following the script inside the part (no triumphant music while
  the team is still losing), musical moments placed on story beats (`stats-video-sound` step 1b).
- Songs change only at chapter boundaries (Jxmy; ay 12 Dec T585). No backing music under gameplay clips; keep it under
  interviews, POV and stream clips (T610). No unplanned silences.
- Low under the voice (voice 13-21 dB over music), ducked under talking clips, fading back in ~1.5 s after a clip. Song switches crossfade; no accidental silence or music cut-outs. Drops only on
  payoffs (~1 s). Check no bed runs past the end of its track.
- Sound effects: only what ay asks for by name, taken from myinstants.com (PC download in the batch), never one picked
  unheard (ay, or a GPT ear pass that passed the gpt-tandem ear test, auditions it first). The video skill says
  whether a video uses any.
- Clips within -4..+4 LU of ay's voice (casters about +2); 0.2-0.5 s from a clip's last sound to ay's first word.

## 10. Graph timing

- Never cut a graph, clip, quote or side-by-side before it finishes; give the narrator a pause instead.
- A graph that runs after the voice stops plays only until its animation ends, then a short hold (about 0.7 s).
  Never jump to the next graphic the instant an animation lands while the line continues.
- No title over an empty graph for over ~3 s while ay talks; a graph held still 10 s+ gets states on the narrated words.

## 11. Builds and renders

- Drafts are half size; 1080p only when ay asks for the final.
- A new video builds its drafts with `edit-engine/` (from kit; read its README.md and TESTED.md): copy it to a work
  folder, `npm install`, `python3 plan.py cut.json`, `node tools/scene_render.mjs --dry-run`, then the half-size
  build. The psych `scene_render.mjs` (`psych-video/tools/`; ay-draft-fix-gate, `EDIT-WORKFLOW.md`) is only the old
  worked example. Either way: dry run first; only new
  or changed scenes render; sound in one pass; never join chunks that carry sound.
- **Once ay has watched a draft it is the master and every unflagged scene is LOCKED.** Change it only with
  `swap_scene.sh` on the delivered file + `check_swap.py` proof, and `quality-bar/tools/locked_diff.py --allowed <fix
  ids>`. Any frame outside the fix list that moved fails the draft.
- Never a full render (or a change to shared drawing code) without asking ay.
- The delivery message says how many scenes were re-rendered and how long it took.
- Before the delivery message: open `<skill>/references/PRE-DELIVERY-CHECKLIST.md` from disk and tick every line.

## 12. Packaging

- Titles: once ay locks one, never propose others. Upload text goes through `uv run tools/copy_lint.py`; the
  description and end card carry the publisher's fan-content line where the game has one (Riot: "not endorsed by
  Riot"); chapters measured from the real render. Full steps: `ay-video-packaging`.
- Thumbnails: ay makes the images in ChatGPT; Claude finds references and writes the prompts. Never AI-made faces of
  real players.

