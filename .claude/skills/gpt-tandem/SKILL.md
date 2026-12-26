---
name: gpt-tandem
description: "How to work with GPT-6.3 Astra (ChatGPT) next to Claude on ay's videos, games and other projects, with ay never in the middle: put the files in the private gpt-library repo, open a new chat in ay's Chrome, let GPT fetch them, read and check its answer. Use at every fixed GPT step in the workflow (sound, draft checks, references, motion, pictures), whenever a job needs something watched or listened to, or when ay mentions GPT, ChatGPT or Astra."
---

> Lives in the repo at `.claude/skills/gpt-tandem/`: load it as `gpt-tandem` (the saved `anthropic-skills:gpt-tandem` is older).
> Changes are PRs we merge ourselves, never uploads.

# gpt-tandem: GPT as our eyes, ears and second opinion

Claude can't hear and sees only the frames it opens. GPT-6.3 Astra watches video, listens to sound and makes pictures. ay pays for it and
wants it used far more, and does not want to be the messenger (26 Dec: "can you not make me be the middleman? Just do it yourself").
So Claude does every step: files, prompt, sending, reading. GPT is never proof: each point it makes is checked before it counts.

Which jobs go to GPT every time is the table in `rules/gpt-tandem.md`. Read that file with this one; where they differ, it wins.

## 1. The library
A private repo, `aysn2306-crypto/gpt-library`. ChatGPT's own GitHub connection reads it. `START-HERE.md` tells GPT how to work, `taste/` holds what ay
likes and hates with pictures of both, and there is one folder per video plus `jobs/`. Tested 26 Dec: a picture, two sound files and two videos
came through whole (hashes matched), and it repeated a spoken line word for word.

- Get it: attach the repo with `add_repo` (access "push"), then clone. No access? Say so; don't go back to asking ay to drag files.
- `python3 kit/tools/gpt_library.py` (this repo) does the bookkeeping: `job` makes the ask, `note` describes a file, `index` rewrites `FILES.md`, `check` must say ok before a push.
- Files under 20 MB each. Cut video in 2 minute parts at 540p with sound (`-f segment -segment_time 120 -reset_timestamps 1`, key frame at each cut), and put each part's
  start in its note.
- Nothing but material GPT needs: no keys, no private life, no analytics that ay hasn't agreed to share.
- **Keep it true.** A new draft replaces the old draft's parts in the same push. A new taste rule from ay goes in `taste/AY-TASTE.md` the same turn it goes in the project's RULES.md,
  with a good or bad picture when there is one. Old drafts leave the current folder; git keeps them.

## 2. One job, start to finish
1. `gpt_library.py job <clone> <slug>` and fill in `ASK.md`: what we need, ay's own words about it, the files in order, reference first and ours after, then numbered questions.
   A judging job without the reference next to ours isn't sent.
2. Add the files, `note`, `index`, `check`, commit, push to main.
3. In ay's Chrome (`anthropic-skills:chrome-browser`): a NEW chat, model 6.3 Astra, effort High for anything watched or heard. Type one short line:
   `Use the GitHub connection. In aysn2306-crypto/gpt-library (main) read START-HERE.md and jobs/<job>/ASK.md, open the files it names, and do the job.`
4. Don't wait in a loop. Carry on with other work and look again in a few minutes, or set `send_later`. A job with several videos takes 5 to 15 minutes.
5. Read the answer with `get_page_text`. JavaScript results stop at 1,000 characters, so use slices of 950 if you need them.
6. Check it (section 3), save `ANSWER.md` (raw) and `CHECK.md` beside `ASK.md`, push, close the tab. CHECK.md is how GPT learns: the next ask points to it.

In ay's Chrome: never touch ay's other chats, unsent drafts or settings, never play media, close the tabs you opened. Take a fresh screenshot before a click, the layout moves.

## 3. Check every answer before it is used
- The `Opened:` line names every file asked for. A file that isn't there was not looked at, so nothing said about it counts.
- Each point gets USE (seen on the frame, in the transcript, or measured, with file and second) or REJECT (why). Picture: frame strip at that time.
  Sound: onset or level within 0.5 s. Fact: a real source.
- A point that breaks one of ay's rules goes on the conflicts list, never into a draft. Taste is labelled as GPT's.
- What we know: its times are reliable; its general taste is ordinary and about half its level advice failed our own measurements (12 Dec). Ask it what happens and
  where it differs from the reference, more than what it would like.

## 4. Pictures from GPT
- Never a words-only ask. The reference pictures are in the library: tell it to fetch them and to hand those files to its image tool as references, and to say if the tool really got them.
- Real people come only from sharp real photos, and the result is compared with the photo before ay sees it.
- Getting the picture back: open it large in ay's Chrome, zoom screenshot with `save_to_disk`, copy the saved file. Ask for a flat background if it must be cut out.

## 5. When the library route fails
Say what failed, then use the next one down:
1. Pictures and text: the composer's or the Project's file input in ay's Chrome (`rules/gpt-tandem.md`, 2b).
2. Video and sound: `scripts/make_pack.py` and ay drags the pack in. This is the last resort, once per job, with one line on why the library didn't work.

A separate ChatGPT Project is only needed for ay's own chats about a video. Its templates are in `references/`.
