---
name: "overnight-run"
description: "Use when ay says \"overnight\" or is going to sleep, heading off or away for hours and wants the project to keep moving without them. Not for questions that only mention what happened overnight."
---

> Lives in the repo at `.claude/skills/overnight-run/`: load it as `overnight-run` (the saved `anthropic-skills:overnight-run` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/overnight-run/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# Overnight run

When ay says "overnight" (or is leaving for hours):

## Live rules
What is newer than this file is in `rules/overnight-run.md` of this repo and wins over it. Read it with the skill, from `main`:
`git -C <clone> show origin/main:rules/overnight-run.md` (no clone: the same path on raw.githubusercontent.com, repo
`aysn2306-crypto/valorant-goat`). If it can't be read, say so in the first reply. New rules go there, not here.

1. Take the current goal from the latest chat and project memory. Don't ask ay to restate it.
2. Tell every working thread to go as far as it can without ay: do all work that needs no new recording, and make the judgement calls themselves (`rules/ALL.md`, "Decide, don't ask"); build scratch drafts on the existing voiceover; write any lines ay must record onto one recording sheet.
3. ay's ideas and clear asks are applied by default (ay 12 Dec): if a fact blocks one as said, build the closest true version and say so in one line. A real fork (two directions, a model weight, a look, a cut) is decided the same round with your best pick, built so it is easy to undo, and written on a "calls I made" list for the morning post: what, why, how to go back. Only the three things in that rule (money, publishing, ay's own files) and permission prompts wait for ay.
4. Follow every standing rule as normal: Opus 5.6 with effort by task, partial renders where they do the job, never take focus on ay's PC, everything in the shared folder and INDEX.md. Each thread writes or updates HANDOFF.md after each round and at every compaction; after its second compaction it hands off to a fresh thread at the next clean point.
5. Hold all updates until ay is back. Then send ONE morning post that opens with the "Waiting on you"
   list (only what really needs ay, with links: `rules/ALL.md`), then the calls we made (what, why, how to undo), then every open ledger row and every GPT
   pack waiting for ay (folder, file count, prompt), then what's done (with files and the thread link for each),
   and the recording sheet. Skill updates are repo PRs we merge
   ourselves; name them once in the post, never as a card or zip for ay.
6. If a thread runs out of ay-free work, it moves to upkeep: re-run every checker on the latest
   draft and log what it finds, bring skills and tools up to date with the newest lessons (as repo PRs we merge
   ourselves), study references for the next video. Never start a creative direction ay hasn't asked for (ay's ideas and picks
   applied under step 3 are fine).
7. Every ay message that arrives during the night (ay often adds notes before sleeping) becomes ledger rows the same
   turn, in ay's words. A later message from ay wins over an earlier one; if ay reverses a step, stop it and say so.
8. Before ay leaves, name any permission prompt, folder request or typed OK the app or the PC will want, in one go, so nothing stalls.
   Only ay can answer those; nobody works around one.
