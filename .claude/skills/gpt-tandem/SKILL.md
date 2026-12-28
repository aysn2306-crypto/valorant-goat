---
name: gpt-tandem
description: "How to work with GPT-6.3 Astra (ChatGPT) next to Claude on ay's videos and other projects (sales, health, any study): set up the ChatGPT Project brief, build packs of at most 20 files with PROMPT.txt for ay to drag in, talk to GPT in ay's Chrome in a new chat, read and score its answers, and test whether it really hears audio. Use whenever a job needs GPT to watch or listen (sound, reference shot logs, draft checks) or ay mentions GPT, ChatGPT or Astra."
---

> Lives in the repo at `.claude/skills/gpt-tandem/`: load it as `gpt-tandem` (the saved `anthropic-skills:gpt-tandem` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/gpt-tandem/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# gpt-tandem: GPT-6.3 Astra as a second pair of eyes and ears

The rule is in `ay-project-workflow` section 8b; this skill is the how. Claude can't hear and only
sees the frames it opens, so GPT watches and listens to files and points; Claude checks every point on a frame, a
transcript or a measurement before it counts. GPT is never proof.

## Live rules
What is newer than this file is in `rules/gpt-tandem.md` of this repo and wins over it. Read it with the skill, from `main`:
`git -C <clone> show origin/main:rules/gpt-tandem.md` (no clone: the same path on raw.githubusercontent.com, repo
`aysn2306-crypto/valorant-goat`). If it can't be read, say so in the first reply. New rules go there, not here.

What we know (12-13 Dec 2026):
- It passed a picture test: 15 of 15 picture events in a 42 s clip within 0.5-1 s, screen text word for word, one
  small invention (`video-research/zane-hoyer/ASTRA-VERDICT.md`, if this project has it).
- It needs FILES. A YouTube link doesn't work (it said it couldn't play it). Images (and text sources) CAN be uploaded
  from Claude's side in ay's Chrome (`rules/gpt-tandem.md`, pictures); video and audio packs are what ay drags in, batched, once per job.
- Whether it hears audio is UNPROVEN: on 12 Dec it said "I listened to all eight pairs" in one chat and that it could
  not hear any of 21 files in another. Test it before any ear pass counts (section 4).

## 1. Set up the ChatGPT Project (once per video, before the first pack)
1. ay keeps one ChatGPT Project per video (psych used "Clutch video"), and one per Claude project for non-video work
   (for example "Safe Style sales" or "Health"); `<video>` below then means that project's work folder. Use Work mode, GPT-6.3 Astra; Medium or High
   effort for clips over about 30 s.
2. Write the brief from `<skill>/references/GPT-PROJECT-BRIEF-TEMPLATE.md` (`<skill>` is this skill's folder, the
   "Base directory" shown when it loads): the one question, tone, chapters with times, ay's current rules for this
   video, the domain primer, and the current files. Instructions text from
   `<skill>/references/PROJECT-INSTRUCTIONS-TEMPLATE.txt`.
3. Sources: the brief, the timed script, the music map, the mix plan, top-creator reference numbers, GPT's own earlier
   answer. Text sources can be added from ay's Chrome (section 3). Keep them current: when a draft changes the music
   or the script, replace the old source and say so in the brief.
4. Keep a copy of every source you uploaded in `<video>/gpt-project/` with an INDEX line.

## 2. Packs for ay to drag in (the file route)
Pictures and text that stay the same between jobs live in the Project's Sources instead: `rules/gpt-tandem.md`, "A standing set".
This section is for video, audio and one-off files.
1. Cut what GPT must watch or hear into short files: 30-60 s clips, under about 50 MB each (expert-video-study's
   `astra_clips.py` cuts spans from a video), or audio excerpts levelled to the same loudness so GPT compares music,
   not level. Name each file by what it is for ("MOCH-6-for-D-build-into-payoff.mp3").
2. Write the prompt: what to compare, against which rule or reference, the exact output shape, and "only judge audio
   you actually heard; if a file did not play, say which".
3. Build the pack in the shared folder:
   `python3 <skill>/scripts/make_pack.py /mnt/project-files/<video>/gpt-packs/<job> prompt.txt <files...>`
   It numbers the files, writes PROMPT.txt, refuses more than 20 files, warns on large ones and writes a manifest beside
   the pack.
4. Copy the pack to ay's PC with `device_commit_files` into `%USERPROFILE%\Documents\astra-inbox\<job>\` (an
   Documents is approved once on day one with Videos; no other folder request without ay; never Remote Control for this).
5. ONE ask in the main chat through the coordinator: the folder path, the file count, which chat (a NEW chat, or the
   named chat for a follow-up), "paste the PROMPT.txt text, then say sent", and the thread link. During ay's night,
   packs wait for the one morning post.
6. Threads can't poll ChatGPT: after ay says "sent", schedule a check (send_later) instead of waiting in a loop.

## 3. Talking to GPT in ay's Chrome (ay 12 Dec 22:35: "comm with gpt whenever in browser i dont mind")
- Load the Claude in Chrome tools first (`anthropic-skills:chrome-browser`). Always open a NEW chat in its own tab,
  inside the video's ChatGPT Project. Never touch ay's other chats, ay's unsent drafts or any account setting. Close
  every tab you opened.
- Read answers with `document.querySelector('main').innerText` in slices of about 1,950 characters. Save the raw answer
  as `<video>/gpt/<job>-raw.md`, marked UNCHECKED.
- Text sources can be added in the Project's Sources tab (psych method: open Add sources, set the file input's files
  from a `DataTransfer` of `new File([text], name)` and dispatch `change`; reopen the dialog before each upload).
  Project instructions only save through real typing and the Save button (a JS value change doesn't save).
  Take a fresh screenshot before every click: the layout and coordinates move.
- Never press play on any media in ay's browser (sound on ay's PC). YouTube and TikTok stay closed there too unless ay allowed them in that project; then mute the tab before it plays.
## 4. Test that it hears before an ear pass counts (once per project, cheap)
Send one short audio file whose answer numbers can't give away: "What instrument plays the melody at 0:30? Is the
voice male or female at 0:45? What word is said at 1:10?" Check against the file (your own transcript and band levels).
Only if it gets them right do its sound judgements become leads worth measuring. Write the result in the project's
RULES.md so nobody re-tests.

## 5. Score every answer before it is used
- Each GPT line gets USE (confirmed by a frame, transcript line or measurement, with the file and second) or REJECT
  (with why). Picture claims: frame strip at the time. Sound claims: onset or level check within 0.5 s. Fact claims:
  a real source for the field.
- A GPT pick that breaks ay's rules (an effect ay didn't ask for, a song switch inside a chapter) goes to the
  conflicts list, never into a draft.
- Taste opinions are labelled as GPT's, never as ay's or as a finding. After scoring, put the job's astra-inbox folder
  on the delete list for ay (ay-project-workflow section 7); ay's own files on the PC are never deleted unasked.
