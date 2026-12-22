---
name: "ay-project-workflow"
description: "Load first whenever a thread, main chat or project starts (video, Roblox, any other) and for any question on how work with ay runs: talking to ay, questions and approvals, honesty, handoffs and compactions, files, GPT in tandem, PC safety, references; models, past mistakes and every newer rule live in the repo's rules/ folder, read at the start."
---

> Lives in the repo at `.claude/skills/ay-project-workflow/`: load it as `ay-project-workflow` (the saved `anthropic-skills:ay-project-workflow` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/ay-project-workflow/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# ay-project-workflow: how every project works with ay

Load this FIRST in every thread and in every project's main chat, then the project's own skills (videos:
ay-video-rules; Roblox: ay-standing-rules). ay's newest explicit message wins over anything here. When ay gives a new
rule, it goes in the project's RULES.md the same turn and, when it applies beyond one project and is safe to publish,
into the repo the same day by PR (`rules/`, or this skill's own folder in `.claude/skills/`; we merge it ourselves).
Private rules stay in RULES.md and project memory. Never ask ay to upload or save a skill (ay 20 Dec).

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/ay-project-workflow.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/ay-project-workflow.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ay-project-workflow.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

## 0. First run in a new project (main chat, once; any thread that finds a gap fixes it or reports it)
0. Every project gets the FULL toolset, whatever it is for (ay 13 Dec: "you might as well just give it the same
   tools. There's not any harm"): all skills, the repo kit, the video tools and references, GPT in tandem. A new
   VIDEO project runs `video-project-bootstrap`. Any other new project (sales, health, basketball,
   mice, anything), and any OLD project being brought up to date, follows the pack on ay's PC
   `%USERPROFILE%\Documents\project-upgrade-pack\` (`SETUP-RUNBOOK.md`, modes NEW and UPGRADE): its own
   rules and memory, plus the video kit and references from the next-video pack, ending in `PROJECT-CHECK.md` and
   `SETUP-CHECK.md`. Video skills load when a job makes a video.
1. Project instructions carry the line "Every thread and the main chat load ay-project-workflow
   first". Project memory has a coordinator checklist that is pasted into every thread's instructions.
2. Skills: load each one the project needs with the Skill tool by its plain name (the repo copy in `.claude/skills/`).
   Not listed means the repo isn't attached or the skill was merged after this session started: read
   `git show origin/main:.claude/skills/<name>/SKILL.md` and say so. Never ask ay to upload a skill.
3. Repo attached and its tools present (the toolkit repo; our own tools live in the repo's `kit/` and the
   `video-project-bootstrap` skill copies them into the shared folder; the live rules are in its `rules/`). Smoke-test
   each tool once and log what fails;
   never assume a tool from an old project works.
4. Shared folder: it is the one home. Check free space and file count (writes are refused silently when full).
5. ay's PC: a new project needs its own folder approval. Day one, the setup thread (video-project-bootstrap, or the
   project-upgrade-pack runbook) calls
   connect_device if it has no remote-devices tools, then, if list_devices shows `%USERPROFILE%\Documents` and
   `%USERPROFILE%\Videos` are not both approved for the project, makes ONE device_request_folder_access (read and
   write) for the ones missing, reason "the handoff pack, voice takes, GPT packs and the archive" (Videos covers
   `Videos\voiceover-takes` and `Videos\claude-archive`). After that Documents and Videos are approved, and no thread
   makes another folder request without ay.
6. Keys: check the needed key NAMES exist in the cloud environment (never print values). Network: test each host the
   work needs (stats sites, model downloads) and tell ay which to allow.
7. Old briefs and handoffs: read them line by line and move every rule into this skill or the project's rules file
   the same day (a brief rule that stayed in a brief was lost for 25 days).

## 1. Start of every thread
1. Load this skill and the project's skills with the Skill tool (never a SKILL.md copy in a folder), then read the
   live rules (`rules/ALL.md` and `rules/<skill>.md` for each skill loaded; commands at the top of this skill).
2. Read the project's map, rules and any HANDOFF.md for this work before doing anything.
3. Re-read ay's messages and memory on the topic; list ay's asks as a checklist and tick each one before reporting done.
4. First reply names the skills really loaded, the rules files read and the files really opened.

## 2. Handoffs and compactions (ay 12 Dec 20:02)
- Threads: after each finished round (draft, study, render, audit) and at every compaction, write or update your
  OWN HANDOFF.md at `<video>/threads/<short-thread-slug>/HANDOFF.md` (setup work: `setup/threads/<slug>/HANDOFF.md`),
  the path on the brief's "Work folder:" line: goal, ay's open asks in ay's words, rules for this job, files, what
  was tried and what failed and why, NEXT. Never write another thread's HANDOFF.md. Add one INDEX.md line per
  HANDOFF.md.
- One job may go through up to 2 compactions, with HANDOFF.md updated at each. After the second, hand off at the
  next clean point (a finished render, study or round): tell the coordinator, which starts a FRESH thread on the same
  work with HANDOFF.md as its brief. Stop Remote Control on the old thread once it hands off.
- Main chat (coordinator): fill every brief's "Work folder:" line with that thread's own HANDOFF.md path. Keep a
  coordinator handoff note in project memory (state, every open ask in ay's words,
  the "Waiting on you" list, live threads and their HANDOFF.md, NEXT), updated after every round, and keep the memory index
  small, so a fresh or compacted main chat loses nothing.
- Every new thread on old work reads the previous HANDOFF.md first.

## 3. Talking to ay
- Lead with the answer or the decision. Short replies, plain English, full sentences, define jargon. Always words,
  never an emoji alone. Anything ay must paste goes in a code block. Send screenshots and files.
- Every question, card, pop-up and approval reaches the MAIN project chat the same turn, shown there or named with a
  link to its thread; one left only in a thread counts as not asked. Only real creative or
  direction choices go to ay, as one decision card (2-4 options, one recommended, with the reason). Never ask "go" on
  a process step; never ask ay to approve uploads of working files. Check memory before asking. Ask once; don't
  repeat the question in a message.
- Every ask carries the thread link and the exact words to paste. Allow/Deny prompts can only be pressed in the thread,
  so the main chat links it and says what the prompt is for. The main chat checks for blocked threads at every wake and
  ends every post with one numbered "Waiting on you" list until each item is answered (`rules/ALL.md`, "Nothing
  waiting on ay gets missed").
- Never say you asked for an OK and then go ahead without waiting. If it needs ay, wait; if it doesn't, don't ask.
- Honest verdict first on ay's ideas (good / weak / wait, and why). Once ay decides, do it and don't argue it back
  down. Pitch your own ideas too, marked clearly as suggestions.
- Shortcuts: take a clearly better route without asking, but say up front what you did differently and why. When ay
  names a method, do exactly that. The coordinator passes ay's asks to threads word for word with ay's message
  attached, never a shorter version.
- ay talks by voice: names get misheard. Check every name against a real source before it reaches a script, screen
  or build.
- Recommend the free or obvious option first; ay refuses paid services and paid assets (exception: music, when the
  track is right, ay 12 Dec).

## 4. Honesty and done
- Never say done, used or studied unless the file is in the project's shared folder and you opened it. Say where
  every input came from.
- An ask is only done when ay confirms. Until then: "fixed, waiting on your check".
- Treat everything ay says as an order: save it to memory the same turn, log ideas and notes in ay's words the same
  day. An idea ay gave goes into the next build by default; if a fact blocks it as said, build the closest true
  version and say so in one line (only a real fork is a question). It stays in until ay says to cut it; a
  recommendation to cut is a question. No question lives only in a report file: it goes to the coordinator the same
  round with a pick and the thread link; unanswered after one round, the pick is applied as a switch, named, and
  kept on the "Waiting on you" list.
- Change only what ay asks. A fix ay asked for never comes back (regression rule).
- Say "the data says" vs "my guess". Never invent stats or quotes. Tag every number with its source and date.
- If footage or a source can't be reached, say so in the first reply and route through ay's PC; never quietly fall
  back to text.
- No self-scores ("7/10"). Compare side by side with the reference and list the differences.
- Judge results the way the end user sees them (phone size, real speed, real play), not only by passing checks.

## 5. How work is done
- Lock the plan before building, so nothing is torn down later. Fix everything you can before a build, then ONE build.
- References first: 8-10+ real references for the thing being made, gathered by you (don't wait for ay), saved as
  images, built with them open. "COPY [the reference] AS A WHOLE FIRST, in totality, THEN add our style." When ay
  names a channel, video or game to copy, study it FIRST and show the findings before building. ay's own knowledge and
  screenshots beat our footage reads; use the newest footage.
- One sample first, then the rest.
- Learning from YouTube, in any field (lifts, basketball, sales, gear, games): load
  `expert-video-study`. Never a transcript-only pull: where the picture carries the knowledge (body
  form, technique, screens, spec sheets, tables) the study takes frames and every claim read off the picture cites
  its frame. GPT-6.3 Astra is an optional first-pass watcher (`gpt-tandem`), checked on frames before it counts.
  rea-video (shot list, palette, stems) is only for how a video is edited, and optional.
- Studies: "just screenshot the important parts": key moments, several frames each, no whole-video dumps. Attach a
  labelled frame sheet (source, upload date, timestamp) to every study. Open at most ~5 sheets per message (more come
  back "media removed" and notes get made up).
- Never sit idle: keep working on the recommended option while a question waits.
- Cap review loops at about 3 rounds. At most 4 working threads.

## 7. Files
- One home: the project's shared folder. Anything made or downloaded on ay's PC is copied there (one folder per
  source) before any thread relies on it. Every new file gets a line in the project's file map. Notes nobody can
  reach don't exist.
- Shared files: re-read just before changing, change only your own paths, keep file names unique.
- Storage: check free space before big writes. Before deleting anything worth keeping, archive it to ay's PC
  `%USERPROFILE%\Videos\claude-archive\<video>\` (uncompressed zip in 24 MB parts + manifest), verify size and MD5
  (decoded stream MD5 for mp4), log it in the project's `ARCHIVE-MANIFEST.md`, then delete. The PC archive stays under
  50 GB. When a video ships, offer ay ONE delete list (keep the final, scripts, notes, ledger, lessons and reference
  studies; drafts, caches and cut footage can go).
- Never write keys, tokens or passwords in chat, files, repos or memory. ay adds keys in the project's environment
  settings.

## 8. ay's PC and browsers
- ay games on the PC: never take focus, no windows, no Start-Process/start, no focus-stealing screenshots. Work runs
  in the background. Use only Documents and Videos (approved once on day one, section 0.5); no other folder request
  without ay.
- Downloads onto the PC need ay's TYPED OK in the thread (a card tap doesn't count), batched into ONE ask per job with
  the exact words to type and the link.
- Never open YouTube, TikTok or any video tab in ay's browsers (one played sound at ay). Download in the background
  with yt-dlp + ffmpeg and delete reference videos after the study. Claude in Chrome: one reused tab per thread, close
  every tab you opened.
- Blender only headless (`blender.exe -b -P script.py`), never ay's open Blender.
- Remotion Studio never opens a browser on ay's PC (`--no-open`, or render stills). Never upgrade Remotion or run
  `npx skills add` without ay's OK.

## 8b. GPT-6.3 Astra (ChatGPT) in tandem (ay 12 Dec)
- Never use, suggest or mention Gemini (ay 12 Dec).
- A project that uses GPT gives it a ChatGPT Project loaded with a brief first (goal and vibe, a domain primer, the
  script, our rules, top-creator reference findings) and keeps it current, so GPT judges against our rules. The how
  (brief template, packs, reading answers) is in the `gpt-tandem` skill.
- Packs: `Documents\astra-inbox\<job>\` on ay's PC, at most 20 files, numbered, plus PROMPT.txt. ay drags the files
  into the chat and pastes the PROMPT.txt text, then says "sent". One ask per job in the main chat, with the folder
  path, file count and thread link. Never a YouTube link (it can't play one).
- Threads may talk to GPT in ay's Chrome any time: always a NEW chat in its own tab, never ay's other chats or unsent
  drafts, never account settings. Files can't be attached from there.
- GPT is a pointer, never proof: every line is checked on a frame, transcript or measurement before it counts.
  Whether it really hears audio is unproven (12 Dec: it said both yes and no); test it once with a question numbers
  can't answer before trusting an ear pass.

## 9. ay away
- When ay says they're going to sleep, heading off or away for hours, load overnight-run and run it.
  Before ay leaves, name any approval a thread will need.
