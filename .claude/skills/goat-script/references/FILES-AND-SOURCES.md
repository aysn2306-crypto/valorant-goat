# goat-script: bundled files and sources

Opened from SKILL.md before the first step that needs a file or source. `<skill>` is the goat-script folder.

## Files in this skill (open them: they are part of the skill)

This skill's folder is the "Base directory" shown when it loads; `<skill>` below means that folder. Scripts are also kept in the shared folder (path given), copied there from the repo's `kit/` by the
`video-project-bootstrap` skill. Run the shared-folder copy (from kit); the skill's bundled copy in `scripts/` is
the fallback only when the shared-folder file is missing. The two copies are the same file (synced 13 Dec).

| File | What it is | Open it when |
|---|---|---|
| `<skill>/references/WRITE-A-PART.md` | the one page: what a part is for, the beats, what to cut, the reads | before every part |
| `<skill>/scripts/voice_check.py` | checks facts have a source, no fillers, and ay's lines are still ay's; needs `voice-skill/AY-FREESTYLE.md` (private) in the shared folder; `qa_gate.py` runs it as V1 | step 6.2 |
| `<skill>/scripts/check.py` | numbers beside other creators, never a target (live: `skills/goat-script/check.py`); reads `**ID.** text` prose .md (fixed 11 Dec), `12. text` sheets and .txt transcripts; finds the transcripts bundled here, at `GOAT_REFS`, or at the shared-folder paths (refs delta-03), and prints a WARNING and "n/a" for any it can't find | step 6.2 |
| `<skill>/references/transcripts/` | the comparison transcripts check.py uses: `jxmy/` (8), `machineloling/` (2), `ay/vo-1121c-transcript.txt` (ay reading our script, League take) and `ay/league-final-transcript.txt` (the published League final) | step 1b, step 6 |
| `<skill>/references/humanizer.md` | the AI-tell list (blader/humanizer v4.0.0, MIT; licence in `humanizer-LICENSE.txt`) | step 6.2b |

## The sources (read the ones a step points to; don't work from memory)
| Study | File (under /mnt/project-files/) | What it gives |
|---|---|---|
| ay's own words | voice-skill/AY-FREESTYLE.md | the passages ay made up, F01 on; lines marked AY are checked against it |
| Older voice study | video-research/VOICE-GUIDE.md | how Jxmy and others talk to viewers, AI tells. For how to write a part WRITE-A-PART.md wins |
| Graphs | video-research/jxmy-graphs/GRAPH-NARRATION.md | how a graph is talked through, beat by beat |
| Section openers | video-research/goat-section-study/SECTION-OPENERS.md | how each part starts (B-roll, card, graph) |
| Speech | lol-second-goat/refs/SPEECH-STUDY.md | pace, method explainers, reacting to a number |
| Rival AI video | video-research/rival-ai-video/RIVAL-STUDY.md | the shapes that make a script sound machine-written |
| Transcripts | bundled: `<skill>/references/transcripts/`; full sets: video-research/jxmy-graphs/transcripts/, video-research/transcripts/ | Jxmy (8 punctuated), MachineLoLing (j7tOMY-HAsk, 3t5dEYyLua0), Thinking Basketball |
| ay as said | bundled: `<skill>/references/transcripts/ay/`; League: lol-second-goat/SCRIPT-AS-SAID.md, lol-second-goat/voiceover/assembled/vo-*-transcript.txt | what ay said when recording, mostly our lines: use it to quote a published line, not as a model of ay's voice |
| Rules | RULES.md, lol-second-goat/LOCKED-VISUALS.md | ay's standing rules |

