---
name: "overnight-run"
description: "Use when ay says \"overnight\" or is going to sleep, heading off or away for hours and wants the project to keep moving without them. Not for questions that only mention what happened overnight."
---

> Lives in the repo at `.claude/skills/overnight-run/`: load it as `overnight-run` (the saved `anthropic-skills:overnight-run` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/overnight-run/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# Overnight run

When ay says "overnight" (or is leaving for hours):

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/overnight-run.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/overnight-run.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/overnight-run.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).

1. Take the current goal from the latest chat and project memory. Don't ask ay to restate it.
2. Tell every working thread to go as far as it can without ay: do all work that needs no judgement call and no new recording; build scratch drafts on the existing voiceover; write any lines ay must record onto one recording sheet.
3. ay's ideas and clear asks are applied by default (ay 12 Dec): if a fact blocks one as said, build the closest true version and say so in one line. Only a real fork (two directions ay hasn't chosen between, a rule change, a model weight) becomes a question, with a pick and the thread link, sent to the coordinator the same round. A question still unanswered after one round is applied as a switch (easy to undo) and stays on the "Waiting on you" list in the morning post.
4. Follow every standing rule as normal: Opus 5.6 with effort by task, partial renders only (no full render), never take focus on ay's PC, everything in the shared folder and INDEX.md. Each thread writes or updates HANDOFF.md after each round and at every compaction; after its second compaction it hands off to a fresh thread at the next clean point.
5. Hold all updates until ay is back. Then send ONE morning post that opens with the "Waiting on you"
   list (every open question and approval, with links: `rules/ALL.md`), then every open ledger row and every GPT
   pack waiting for ay (folder, file count, prompt), then what's done (with files and the thread link for each),
   the recording sheet, and the questions as decision cards, each with a recommendation. Skill updates are repo PRs we merge
   ourselves; name them once in the post, never as a card or zip for ay.
6. If a thread runs out of ay-free work, it moves to upkeep that needs no judgement: re-run every checker on the latest
   draft and log what it finds, bring skills and tools up to date with the newest lessons (as repo PRs we merge
   ourselves), study references for the next video. Never start a creative direction ay hasn't asked for (ay's ideas and picks
   applied under step 3 are fine).
7. Every ay message that arrives during the night (ay often adds notes before sleeping) becomes ledger rows the same
   turn, in ay's words. A later message from ay wins over an earlier one; if ay reverses a step, stop it and say so.
8. Before ay leaves, tell them about any permission or folder approval a thread will need, so nothing stalls.
