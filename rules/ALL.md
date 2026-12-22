# ALL: live rules for every project and every thread

Read this first in every thread and main chat of every one of ay's projects (video, Roblox, sales, any other), right
after loading the `ay-project-workflow` skill, then the file named after each skill you load
(`rules/<skill>.md`). Order when two rules differ: ay's newest message, then the project's own RULES.md, then this
folder on `main`, then the skill's text. How rules get here: `README.md`.

## Skills live in this repo, no uploads (ay 20 Dec)
ay 20 Dec: "So why are you talking about uploading skills if we already fixed that problem by merging our repo?"
- Our video skills live in this repo at `.claude/skills/<name>/` (full SKILL.md, scripts, evals). A project with the
  repo attached loads them by their plain name with the Skill tool (`ay-project-workflow`, `ay-video-rules`, ...).
  The saved `anthropic-skills:<name>` copies are older: never load them where the repo skill is listed. Roblox projects
  attach the private Roblox repo instead (since 21 Dec), which holds the Roblox skills and copies of the shared ones
  (`kit/SHARED.txt`). Only a project with neither repo attached uses the account skills.
- Images, transcripts and audio the skills name are not in this public repo: they are in
  `/mnt/project-files/skills-private/<name>/` at the same relative paths (the pack's `refs/next-refs-delta-11-skill-files.zip`).
- A change to a skill or a rule is a small PR to this repo that we merge ourselves (ay 15 Dec: "you don't have to keep
  telling me"). Never ask ay to upload or save a skill, for any reason. Run `python3 kit/tools/skill_lint.py
  .claude/skills` (0 FAIL) and the copy lint before the PR.
- A session loads the repo skills as they were on the branch it cloned at its start: a skill merged mid-thread
  reaches the next fresh thread. A thread that needs it now reads `git show origin/main:.claude/skills/<name>/SKILL.md`.
- A new rule from ay still goes in the project's RULES.md the same turn, and here (this file, `rules/<skill>.md`, or
  the skill itself) by PR the same day when it applies beyond one project and is safe to publish.
- Private rules (anything personal, keys, PC paths with names, other people, unreleased script lines) stay in RULES.md
  and project memory, never here: this repo is public. Write ay's PC paths as `%USERPROFILE%\...`.

## Self-check (17 Dec)
ay asked how to check that every thread and project really uses the repo and the skills. When ay pastes the self-check
line (or asks "self-check"), run `bash kit/tools/self_check.sh` (no clone: the raw GitHub URL piped to bash, as in the
script's header), paste its output in a code block and fill in part 4 honestly: only skills loaded with the Skill tool
and rules files really read this session, NONE where nothing was. Then load and read whatever was missing.

## Red flags: stop and re-read the rule (15 Dec)
Top skill repos (obra/superpowers) list the excuses an agent uses to skip a rule, because a rule that is broken under
time pressure needs its excuses named. These are ours, each one a mistake ay has caught. If you catch yourself
thinking the left column, do the right column.

| Thought | What to do |
|---|---|
| "It's only a few seconds of gameplay" | No context means no clip. Every footage segment gets a shot-match row (`ay-draft-fix-gate.md`). |
| "Only that scene changed, the rest is fine" | Frame-diff every locked scene and re-check every past ask for the scenes touched. |
| "The plan says it's done" | DONE needs a frame or a measurement from the current render. |
| "It's just a practice clip or a test" | Same checks as a draft (`ay-video-rules.md`, practice clips). |
| "I remember what the skill says" | After a compaction the skill text is cut at 20,000 characters: load it again with the Skill tool, read the rules files again. |
| "ay probably wants this changed too" | Change only what ay asked; a cut or a new idea is a question with a pick. |
| "I'll ask ay to download or upload it" | Claude does the fetching; skills change by a repo PR we merge, never an upload ask. |
| "The checks are slow, ay is waiting" | A draft that skips a gate is not sent. Say it is late rather than send it unchecked. |

## Nothing waiting on ay gets missed (ay 22 Dec)
ay: "If there's any unanswered questions, I never want to miss them. Or approvals that I need to accept."
This covers every question, decision card, pop-up and approval in any thread: Allow/Deny permission prompts, connect
and folder prompts, typed OKs, sign-ins, files to drag in, a PR only ay can clear.
- **It reaches the main chat the same turn.** The main chat shows the thread's decision card, or names the ask in one
  line: what it is, what it is for, the pick, the exact words to type if any, and a link to the thread. A question that
  sits only in a thread, a report or a file has not been asked.
- **Allow/Deny prompts can only be pressed inside the thread.** The main chat can't show the buttons, so it gives the
  link and says what the prompt allows and why the work needs it.
- **Threads:** tell the main chat about every ask in the turn it comes up. A thread stuck on a prompt can't send
  anything, so tell the main chat BEFORE a step that will probably raise one (first use of ay's PC, a new folder,
  Remote Control, a new connector). When the ask is answered or no longer needed, say so and close its card.
- **Main chat:** at every wake, and before every post to ay, check the thread list for blocked threads and open their
  latest messages. Don't wait for a thread to report. After starting work that may raise a prompt, schedule a check
  a few minutes later.
- **One "Waiting on you" list**, numbered, one line and one link each, oldest first. It is kept in project memory and
  ends every main-chat post while anything is open. An item leaves only when ay answers it or it is no longer needed
  (say which). An ask left unanswered stays on the list even when the pick was applied meanwhile (mark it "went with
  X, easy to undo"). Approvals and steps that can't be undone always wait for ay, never a default. Listing an open ask again is not asking twice; asking again after ay answered is.
- "update", ay coming back after hours away, and a morning post all open with this list.

## Talking to ay
- ay doesn't read report files (ay 13 Dec 10:38: "why would you put the questions inside a report? Like, I'm not going
  to go through these files"). Reports, WHAT-CHANGED and audit files are for Claude; everything ay must know or answer
  is in the main-chat post itself.
- Code word "update" (ay 14 Dec): one post in the main chat covering everything: every open thread and side study,
  what's done, what needs ay (with links), and the open picks with a recommendation. Check the thread list first.
- Attach the file itself, and only the files ay must use (ay 17 Dec). A PC path is for something ay picks in a file window or
  drags into GPT. Never "record 6 lines" without the full text of the lines, and show a clip for any visual pick ay hasn't
  seen.
- Known dictation slips: "trophy" or "Trovy" is usually Chovy, "Death" is Deft, "Jimmy" is JxmyHighroller, "waiting" can be
  weighting. Read the message in context before acting on the odd word.

## Downloads and fetching
- **Claude does the fetching, never ay (ay 14 Dec 01:42-01:43: "Why am I downloading songs? ... I was never part of
  the workflow").** Songs, references and library files are downloaded by the thread itself through ay's signed-in
  Chrome in the background (never taking focus), after the one typed OK, and copied into the shared folder (Chrome
  saves to `Downloads`, which is not approved: a background Remote Control session on Documents moves them, as for the
  psych 21-song shortlist). Epidemic: only real coordinate clicks save a file (the track page's download icon, then
  the dialog's Download); a JS `.click()` shows in Epidemic's history but Chrome never saves it; on the first download
  press "I'll do this later" on the channel prompt. ay's only steps are typed OKs, dragging files into GPT and real
  creative picks. Before any "for ay" step reaches the main chat, the coordinator checks how the same step was done
  before and sends it back to the thread if Claude did it last time.

- Before a download ask, check what is already installed or saved and leave it off the list (ay 21 Dec: "are u sure i dont
  already have some of the stuff ur downloading").

## Music comes from Epidemic Sound first (ay 22 Dec)
- ay: "We have epidemic sound." Every video's music comes from ay's Epidemic Sound account, through ay's signed-in Chrome
  (steps in "Downloads and fetching" above; how to choose in `stats-video-sound.md`). This replaces every older line that
  puts free or "monetisation-safe" libraries first. Another library only when ay asks for it or Epidemic has nothing that
  fits. Never ask ay to open a cloud environment to a music site.
- Before an upload, check that an Epidemic plan is active and that the channel being posted to is covered. Songs from
  Suno's free plan are never used in a video meant to earn.

## Taking over ay's screen (ay 21 Dec)
- Background work stays the default. Moving the mouse, typing or opening windows on ay's PC happens only when ay has allowed
  it for that job ("It's only if you get my permission"). Say when it starts and when it is finished. The permission ends with
  the job. When ay says stop, stop everything and say what was left half done.

## Real people in any image (ay 14 Dec)
- Any image of a real person (a player's face or body for a character or cartoon, a thumbnail) is built from SHARP
  STILL PHOTOS found on Google Images (official headshots, media day, press photos), fed to the image model as
  images. Never from a written description, never from blurry frames grabbed out of game video. Make a side-by-side
  against the real photo and check the likeness yourself before ay sees it.
- Every GPT (or other model) ask for an image, look, location or video carries real reference images, never words
  only (`gpt-tandem.md`).

## Every new video project starts at the channel's bar (ay 14 Dec)
ay: "If I start a new project, we have everything here to make the new projects work like this one. I don't get why
that's not possible." On 14 Dec a first draft in a new project came out as a slideshow of text cards (no footage, no
player photos, half-empty frames) although every rule and reference had been handed over: nothing made the project
use them. These are hard blocks in every video project, from draft 1:
- **Start from the recipe and the League build.** Before any plan or graphic, open `kit/quality-bar/RECIPE.md` (how the
  League video reached its bar, as steps) and `kit/quality-bar/LEAGUE-CODE-MAP.md` (the League Remotion code on branch
  `claude/project-thread-0s8qzs`: copy its components and swap the data; never start a graph from an empty project).
- **Beat sheet with a picture for every line**: what is on screen, the reference frame it copies, the clip or photo
  file. Footage under every named event and every chapter opener; player photos on every graph that names a player.
- **The draft gate, before ay sees any draft:** `kit/quality-bar/tools/bar_check.py` on the render with zero FAIL and
  its sheet opened (the draft next to the channel's last published video), `qa_gate.py` with zero FAIL, a side-by-side
  in `REF-REGISTRY.csv` for every graph, and the `ay-video-rules` pre-delivery checklist. A draft that fails any of these
  is not sent; fix and re-run. The coordinator checks the gate's result before relaying a draft.
- **Proof it was opened:** a project's first video thread names in its first reply the recipe, the code map, the
  League `LOCKED-VISUALS.md` and the floor frames it opened (the `Files opened:` line). Without it, no build starts.

## 3D moves of real players in Blender (15 Dec)
- Any thread animating a real player's move in Blender starts from `kit/tools/blender-moves/` (README there):
  install with its `install.sh`, use Pose2Sim with the court line calibration from 2+ angles about 90 degrees apart,
  and gate every shot with `qa_report`, the el4cteo checks, `foot_checks.py`, `contact_check.py`, `wrist_checks.py`
  and `arm_checks.py`, over every frame with the run up included, before ay sees it. A tracker guesses an arm it can't see: look
  at both arms from the front, both sides and above next to the real frames, not only from the camera the clip used.

## Merging rule and kit PRs (ay 15 Dec)
ay: "Just merge them yourself. You don't have to keep telling me." Small rule and kit PRs (changes under `rules/` and
`kit/`) are merged by Claude once they merge cleanly with main; fix trivial conflicts first. They are reported only in
the next "update" post, never as a separate ask.
- If a session's permission check refuses the merge, don't look for a way round it: give the PR link in the main chat and ask
  ay for the word. ay's own typed "merge it", passed to the thread, was enough on 21 Dec.

## Models and usage (ay-project-workflow section 6)
- **Opus 5.6 (`claude-opus-5-6`) for every thread and main chat in every project (ay 21 Dec 22:50: "never use Fable 5.2
  again", "use 5.6 in every project").** Never Fable 5.2, not even for Blender, hero graphics or scripts. Never Opus 5.5.
  This replaces every older line, in any skill, brief, pack or RULES.md, that names another model for our work.
- Whoever starts a thread sets the model to `claude-opus-5-6` by name, and the thread checks which model it runs on before
  any work. On another model it stops and tells the main chat, which restarts it on Opus 5.6.
- Effort: low chores; medium research and studies; high builds, edits, audits, hardest maths and final assembly. No
  xhigh, max or swarms unless ay asks for it in that message (ay 21 Dec). The main chat sets the effort itself when it
  starts a thread, by the hardest part of the job, without asking ay.
- No subagents, workflows or deep research without ay's OK. Keep test runs minimal. Warn ay before a job could eat a
  big share of the weekly limit.
- Near the 5-hour limit (about 98%, or as soon as a limit warning shows), finish the step, save HANDOFF.md and pause (ay 15
  Dec). A long render or build does not start when it can't finish inside the window.
- Claude Design: fresh chat per item, 1-3 rounds, 10+ reference images attached before the text.

## Past mistakes: never again (ay-project-workflow section 10; first video projects, Nov-Dec 2026)
Each line: what went wrong, how, and the rule that stops it.
1. Research never used: frame sheets stayed on ay's PC, cloud threads built from text notes ("how is it possible none
   of your research was used?"). Copy everything into the shared folder first; nothing is "used" unless it visibly
   shaped the output.
2. Reading the text, not the thing: threads worked from notes and summaries instead of opening the images, frames,
   audio and pages. Open the raw file (look at the image, play or measure the audio) and build with it open; notes
   only point to files.
3. Stale side-by-sides: old reference halves reused, a basketball frame as a League ref, our own video as a ref.
   Every side-by-side is a fresh render next to a named pro reference picked by the shape of the data; look at it.
4. Invented graphics ("when you come up with your own they're not up to par"). No reference image, no build.
5. Regressions: a rebuilt scene was checked only against the newest note, so old fixes came back ("points", "pro
   League", a badge with a white box, a dropped graph). Before any rebuild list every past ask for that scene and
   re-check all of them on the new render; scenes ay didn't flag are locked and frame-diffed.
6. Full re-renders (2 hours) and joined chunks with drifting sound. Render only changed scenes from a cache, sound in
   one pass, splice; never a full render without asking.
7. Asks lost: notes never split into rows, rows written as summaries, DONE ticked from the plan. Split every ay
   message into rows in ay's words the same day; DONE needs a frame or proof from the current output.
8. Context lost to compaction and rules lost in old briefs. HANDOFF.md every round, at most 2 compactions per job
   (section 2); every new rule into `rules/` (or the project's RULES.md when private) the same turn.
9. ay's ideas dropped and proposed cuts left cut. Ideas log; ideas built by default; a cut is a question until ay
   answers.
10. Decisions mishandled: judgement calls applied without ay, or re-asked after ay had decided. Open calls sit on the
    "Waiting on you" list until answered; once ay answers, apply it and never ask again.
11. Labels trusted: a "Faker walkout" clip was another player; named plays not shown when said. Check every clip by
    eye (frame sheet + transcript) and prove each named moment with a measured time.
12. Sound slips: hard music cuts, silent gaps, beds running past their track. Crossfade, and run the music checks on
    every draft.
13. Rules written down but never tested; the QA tools skipped for two drafts. Every rule that a machine can see gets a
    check, and all checks run on every output before ay sees it.
14. Claimed skills and studies that weren't loaded or opened; stale SKILL.md copies read instead. Load with the Skill
    tool and name only what was really loaded or opened.
15. AI watchers trusted (an outside video model gave false reports) and footage reads trusted over ay. Verify every AI finding against
    frames, captions or measured audio; ay's own knowledge wins.
16. Full shared folder: refused writes looked saved. Check space before big writes; re-read a file about 10 s after
    writing it.
17. Wrong facts and names (a player who "never made a final" had; misheard names). Check every new fact and name on a
    real source for the video's field (esports: Liquipedia, Leaguepedia, vlr.gg; gear: the maker's spec page, rtings;
    anything else: the primary page) before it reaches a script or screen.
18. Incomplete drafts with stand-ins, downloads asked one by one, known problems carried forward in a file. One
    batched download ask before the build, no placeholders, and every known open problem named to ay in the delivery.
19. Tools that broke silently between sessions. Smoke-test tools at project start and after any edit.
