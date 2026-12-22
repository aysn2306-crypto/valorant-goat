---
name: new-video-kickoff
description: "Start a new Mister Poppins video on any topic (League, Valorant, another game, gaming gear, anything) and take it from ay's idea to a locked plan: the one question, niche references as images, data plan, last video's comments, video folder with ledger, beat sheet, then the per-video skill. Use when ay names a new video, topic or idea to make next, or a project has no video folder yet."
---

> Lives in the repo at `.claude/skills/new-video-kickoff/`: load it as `new-video-kickoff` (the saved `anthropic-skills:new-video-kickoff` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/new-video-kickoff/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# new-video-kickoff: from ay's idea to a locked plan

Load first: `ay-project-workflow`, then `ay-video-rules`. The project must be set up
(`/mnt/project-files/SETUP-CHECK.md` exists; if not, run `video-project-bootstrap` first).
Nothing here builds a graphic or renders anything: the output is a plan ay locks. Opus 5.6, high effort.
Router row: `kickoff` in KNOW-HOW.md (must open STATE.md, QUESTIONS.md, BACKLOG.md, `templates/`, the last video's
comments file; the coordinator runs `check_router.py --row kickoff` on the final proof line).

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/new-video-kickoff.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/new-video-kickoff.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/new-video-kickoff.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

Why this exists: VIDEO-SKILL-TEMPLATE told threads what a video skill looks like, but nothing said when and how a
video starts, so each video began from whatever the last one left behind (League rules on a psych video, psych file
paths on the next). Every step below works for any topic: where an example is League, it is one example.

## 1. Pin ay's idea (same turn ay gives it)
1. Quote ay's message in full in the new video's ledger (step 4 makes it) and in `AY-IDEAS-AUDIT.md`. Every idea in it
   is IN by default (ay-video-rules section 2).
2. Write the **one question** the whole video answers, in fan words, and ay's angle (ay 11 Dec: without it "they could
   just click off whenever they want"). Examples: "Who is the greatest Valorant player, decorated or dominant?";
   "Is a lighter mouse really better for aim, or is it marketing?". If ay's idea allows two questions, that is a real
   fork: one decision card with a pick.
3. Name the audience: fans of the game, players of it, or buyers of the gear. It decides the references and the data.

## 2. Domain primer and data (one short file)
- `<video>/PRIMER.md`: the names, terms and numbers a viewer of this niche knows (players and teams; or products,
  makers and specs), each checked on a real source for the field, with the date. This file also goes into the GPT
  Project brief (`gpt-tandem`).
- Data plan with `stats-data-sources`: where each number comes from, which sites the cloud can
  reach, which named method proves each claim, and every judgement call in the model listed as a question for ay
  BEFORE it is applied. A refused host (gear: rtings, techpowerup, eloshapes, pcpartpicker) goes to ay as QUESTIONS.md
  Q6 with the exact host list in this same round; the pull itself runs in a NEW thread after ay allows them, and the
  built-in browser on ay's PC reads pages as text meanwhile.

## 3. References from the top creators of THIS niche
- 8-10 references from the best channels in the video's own niche (a gear video needs gear reviewers, not only Jxmy;
  a Valorant video needs Valorant storytellers), plus the channel-wide style references (Jxmy for graphs,
  MachineLoLing for showing the working, MOCH for footage against the script). Gather the candidate reference list
  without waiting for ay; downloads onto the PC still go in the one batched ask with ay's typed OK (YouTube is only
  reachable from ay's PC, so the frames come after that OK).
- Gear starter list (verify on YouTube before use: channel still active, the video really measures what you need):
  RTINGS, Optimum, Rocket Jump Ninja, Hardware Canucks, Gamers Nexus, Linus Tech Tips. Other niches: find the 8-10
  by views and by how the field's fans rate them. If this kickoff has no creator ay named for the niche, add one
  QUESTIONS.md item: "Which creators do you like in this niche?" (with your list as the recommended pick).
- Study each with `video-reference-study` (graphs, panels, transitions) or
  `expert-video-study` (what experts in the field know). They travel as IMAGES: frames and contact
  sheets saved under `<video>/refs/<topic>/frames/` (a channel-wide study: `video-research/<topic>/`) with a REF-CARD.md (channel, upload date, time, what it shows). Open every
  frame with Read; the proof line in every reply is `Frames opened: n of m`.
- First search what we already have (`INDEX.md`, `refs/`, `video-research/`) and reuse a saved study as a whole when
  it shows what ay describes.
- When ay names a channel or video to copy, study it FIRST and show ay the frame sheet before building anything.

## 4. Make the video folder (once)
```
python3 /mnt/project-files/skills/refresh-12dec/tools/ledger.py init /mnt/project-files/<video> "<working title>"
# (shared-folder copy from kit; ay-draft-fix-gate's bundled scripts/ledger.py only if that file is missing)
```
Then add, in `/mnt/project-files/<video>/`: `AY-IDEAS-AUDIT.md` (copy the starter template), `LOCKED-VISUALS.md`
(empty list, filled as ay locks things), `threads/` (each thread on this video keeps its own
`threads/<short-thread-slug>/HANDOFF.md`, the path the coordinator writes on its brief's "Work folder:" line; never one
shared HANDOFF.md), `PRIMER.md`, `refs/`. One INDEX.md line per file and per HANDOFF.md. ay's
message from step 1 is row 1 of `ledger-work/raw-asks.md`, in ay's words.

## 5. Read the last video's numbers and comments
Views, retention, traffic sources and CTR of the channel's last upload, and its comments (what people liked, what
they didn't, what they asked for). From a fresh project YouTube is blocked in the cloud and the stats token isn't set
up, so the routes, in this order:
- **Already saved:** `research-13dec/` holds the League GOAT video's comments and posting research, 13 Dec
  (`research-13dec/comments/league-comments-new-since-3dec.txt`, `comments/STUDIO-SNAPSHOT-13DEC.md`, `REPORT.md`,
  `posting/POST-DRAFTS.md`). Read them first; if the last upload is newer, use the routes below.
- **YouTube Studio as text:** the 13 Dec research read Studio's comments and numbers through the built-in browser on
  ay's PC (`Claude_Browser` tools, `get_page_text`), nothing downloaded. Never ay's own Chrome, never a video tab.
- Comments: on ay's PC, `yt-dlp --write-comments --skip-download -o "%(id)s" <video url>` run in the background (no
  window), as one line inside the one batched download ask that needs ay's typed OK; then stage the `.info.json` into
  the video folder.
- Numbers: ay exports the video's YouTube Studio analytics as CSV (Studio, Analytics, Advanced mode, Export) into
  Documents; stage it from there. Screenshots are the fallback.
- The repo's `youtube-stats` skill only when its token is set up (`youtube_upload.py --auth` done once with ay). Write the 3-5 lessons that touch this video
into the plan (e.g. "91% of views came from the home page: the thumbnail question matters most"). Quote real comments
with their usernames, never invented ones.

## 6. Lock the plan (one file ay reads: `<video>/PLAN.md`)
1. **Outline:** chapters, each with the point it makes toward the one question, and where the question is asked
   (first 30 s) and answered (the end).
2. **Beat sheet for the script** (ay 12 Dec script method): per part, the point, the facts and the numbers with
   sources. ay voice-notes each part in their own words and saves them to
   `%USERPROFILE%\Videos\voiceover-takes\voice-notes\<video>\`; we stage and transcribe them (ElevenLabs Scribe,
   whisper if credits are out: ay-voiceover step 0), keep ay's words, tighten and add stats with
   `goat-script`, then ay reads it aloud. Never a finished script written for ay first. The first
   draft's picture runs on those voice notes, or on the Piper scratch voice (`tools/scratch-vo/`) until they exist;
   scratch audio is never published.
3. **Graphics list:** each graphic with the line it sits under, the data shape and the named pro reference frame
   (`stats-graph-build` step 1). No reference, no graphic.
4. **Footage list:** each named play or moment with its source and how its second is found
   (`gameplay-clip-editing`); one batched download ask for all of it, with the exact words ay types.
5. **Music and sound:** music from ay's Epidemic Sound account (plan active, channel covered; GPT picks by ear
   from files with the method in `stats-video-sound` step 1, ay gets the verdict),
   one song per chapter, no bed under gameplay, whether any sound effect is allowed (none unless ay names it; never
   one picked unheard). `stats-video-sound`.
6. **Title and thumbnail direction:** 3-5 title drafts and 2-3 thumbnail concepts with real reference thumbnails
   (`ay-video-packaging`); ay picks, nothing is locked by us.
7. **Open questions:** only real forks, each with a pick, sent to the coordinator the same round (QUESTIONS.md).

Send the plan to ay through the coordinator with the reference frame sheets attached. ay's answers go into the ledger.

## 7. Once ay locks the plan: the per-video skill
Copy `ay-video-rules/references/VIDEO-SKILL-TEMPLATE.md`, fill it for this video (title if locked, the one question,
sound rules, where everything lives, keep/cut switches, gates) and save it as `<video>/VIDEO-SKILL.md` in the shared
folder (private: it holds the unreleased script and plan, so never in the public repo, and never a skill card for ay).
From then on every thread of this video loads ay-project-workflow and ay-video-rules and reads that file first. Update
it in place after each draft.

## Done when
`<video>/` has the ledger, ideas log, LOCKED-VISUALS, PRIMER, PLAN and refs with an INDEX line each; PLAN.md lists
what is locked and what is open; references are saved as IMAGES (frames + REF-CARD.md), not notes; the per-video skill
card is drafted (step 7, sent once ay locks); the plan went to ay with frame sheets; the first reply named the skills
loaded and the frames opened.
