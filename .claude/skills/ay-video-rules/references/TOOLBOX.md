# ay-video-rules: files, toolbox and lookups

Opened from SKILL.md when a job needs a tool, a bundled file or a lookup. `<skill>` is the ay-video-rules folder.

## Files in this skill (open them: they are part of the skill)

`<skill>` means this skill's folder (the "Base directory" shown when it loads). Run each script's shared-folder copy
(path given; copied from the repo's `kit/` by `video-project-bootstrap`); the bundled `scripts/` copy (or the job
skill's that the toolbox names) is the same file, used only when the shared-folder one is missing.

| File | What it is | Open it when |
|---|---|---|
| `<skill>/references/images/good-sbs-8c0k.jpg` | a side-by-side ay liked (ours left, Jxmy right) | before any graphic |
| `<skill>/references/images/wrong-vs-right-ref-P1n.jpg` | draft 12 passed basketball gameplay as a graph reference; the right frame beside it | before picking or checking a reference |
| `<skill>/references/VIDEO-SKILL-TEMPLATE.md` | the shape of a per-video skill (like `psych-video`): copy it | a new video's plan is locked |
| `<skill>/scripts/refsheet.py, sbs.py` | pick the finished-graph frame from a folder; ours \| ref from the pro's own frame file (live: `skills/zips-11dec/tools/`) | section 7 |

## The toolbox (what we can measure; each job skill bundles its own copies)

| Need | Tool | In skill |
|---|---|---|
| Find a kind of scene in our footage (trophy lift, crying player, webcam) | `tools/footage-eyes/eyes.py search` (SigLIP, cloud) | gameplay-clip-editing |
| Find a League play's second in a VOD from its game clock; kill banners | `eyes.py clock`, `eyes.py hud` | gameplay-clip-editing |
| Shot list of a draft (line, picture, clock, players) | `eyes.py shots` | gameplay-clip-editing |
| ay's words on the take, exact cue times | ElevenLabs forced alignment (`tools/script-screen-check/words.py`, key `ELEVENLABS_API_KEY`) | ay-voiceover |
| What casters or interviewees say, and where a clip can end | `caster_words.py` (ElevenLabs Scribe) | gameplay-clip-editing, stats-video-sound |
| Screen vs speech (empty graphs, numbers not shown, unsupported footage) | `tools/script-screen-check/run.sh` | ay-draft-fix-gate |
| Narration missing under music; footage frozen into a still | `voice_gaps.py`, `footage_freeze.py` | ay-draft-fix-gate |
| Clip levels, bed jumps, voice over bed | `sound_check.py`, `vo_vs_bed.py`, `music_map.py` | stats-video-sound |
| Fit a song to a part (sections, bar loops) | `prof2.py`, `chroma_lag.py`, `seam.py`, `make_loop.py` | stats-video-sound |
| Pick a reference frame; ours \| ref | `refsheet.py`, `sbs.py` | this skill, stats-graph-build |
| A web page as proof (vlr.gg works from the cloud) | `tools/real-page-capture/` | stats-graph-build |
| Ledger of ay's asks for any video | `ledger.py` | ay-draft-fix-gate |
| Scratch voice for a first draft's picture (never published) | `tools/scratch-vo/scratch_vo.py` (Piper) | ay-voiceover |
| Locked scenes, scene swap proof, QA gate | `locked_diff.py`, `check_swap.py`, `qa_gate.py` | ay-draft-fix-gate |

ElevenLabs here means timing (alignment, Scribe), not sound effects or music: on the Free plan nothing it generates may
be used commercially, and published output must credit it in the title.

**Look at the pictures, not the notes.** A text note about a reference is not the reference: open every frame you choose, build from or compare against with Read in this thread, and write one line of what you saw (chart type, axes, what's lit up) before using it. Files opened go in the first reply.

## Where to look things up (open, don't copy here)

| Need | File |
|---|---|
| Full standing rules, newest first wins | `RULES.md` |
| Which files a job must open | `KNOW-HOW.md` (rows: script, graph, footage, data, council, render, sound, voice, upload, thumbnail, refs, pc) |
| Every QA check and where it came from | `quality-bar/QA-GATE.md` |
| The video's locked graphic decisions | `<video>/LOCKED-VISUALS.md` (made at kickoff; League example `lol-second-goat/LOCKED-VISUALS.md`) |
| Build, swap and proof tools | `edit-engine/README.md`, `TESTED.md` (new videos); ay-draft-fix-gate's `references/EDIT-WORKFLOW.md` (psych worked example) |
| How to write a part, ay's words | goat-script `references/WRITE-A-PART.md`, `voice-skill/AY-FREESTYLE.md`; check: `voice_check.py` |
| Background on how ay works | `briefs/ay-handoff-brief.md` |
| File map (grep it) | `INDEX.md` |
