# ALL: live rules for every project and every thread

Read this first in every thread and main chat of every one of ay's projects (video, Roblox, sales, any other), right
after loading the `ay-project-workflow` skill, then the file named after each skill you load
(`rules/<skill>.md`). Order when two rules differ: ay's newest message, then the project's own RULES.md, then this
folder on `main`, then the skill's text. How rules get here: `README.md`.

## Skills live in this repo, no uploads (ay 20 Dec)
ay 20 Dec: "So why are you talking about uploading skills if we already fixed that problem by merging our repo?"
- Our video skills live in this repo at `.claude/skills/<name>/` (full SKILL.md, scripts, evals). A project with the
  repo attached loads them by their plain name with the Skill tool (`ay-project-workflow`, `ay-video-rules`, ...).
  The saved `anthropic-skills:<name>` copies are older: never load them where the repo skill is listed. Only where
  the repo is not attached (Roblox projects) do the account skills stay in use.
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

## Talking to ay
- ay doesn't read report files (ay 13 Dec 10:38: "why would you put the questions inside a report? Like, I'm not going
  to go through these files"). Reports, WHAT-CHANGED and audit files are for Claude; everything ay must know or answer
  is in the main-chat post itself.
- Code word "update" (ay 14 Dec): one post in the main chat covering everything: every open thread and side study,
  what's done, what needs ay (with links), and the open picks with a recommendation. Check the thread list first.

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
  and gate every shot with `qa_report` plus the el4cteo checks before ay sees it.

## Merging rule and kit PRs (ay 15 Dec)
ay: "Just merge them yourself. You don't have to keep telling me." Small rule and kit PRs (changes under `rules/` and
`kit/`) are merged by Claude once they merge cleanly with main; fix trivial conflicts first. They are reported only in
the next "update" post, never as a separate ask.

## Models and usage (ay-project-workflow section 6)
- **Every thread gets its model and effort from its task (ay 21 Dec 2026, every project; replaces every older tier list,
  including any that names Opus 5.5 or Sonnet 5.5).** Opus or Fable only, the newest of each on offer (today Opus 5.6,
  `claude-opus-5-6`, and Fable 5.2, `claude-fable-5-2`). Go by the hardest part of the job:

  | Model and effort | Use it for |
  |---|---|
  | Opus, low | chores: moving files, downloads, frame grabs, index and memory updates |
  | Opus, medium | research, studies, clip logging, plans, design docs, skills, upload text |
  | Opus, high | code, UI, maps, graphs, edits, renders, audits, tuning, script drafts |
  | Opus, xhigh | hard bugs, networking, data saving, security, stat model maths, final assembly |
  | Fable, high | Blender models and animation, hero graphics, the final script pass |

  Fable weekly limit used up: that work runs on Opus high. Never max.
- **Who sets it:** the main chat (coordinator) picks both when it starts a thread, a worker or a scheduled task, without
  asking ay, and writes them on the brief's first line ("Model: Opus 5.6, high, because ..."). A project's default
  model is Opus 5.6. A thread names its model in its first reply. If the job turns out to need another model or
  effort, it tells the coordinator, which starts a fresh thread from HANDOFF.md at the next clean point; a thread
  changes its own setting only when ay asks for that in the thread.
- No subagents, workflows or deep research without ay's OK. Keep test runs minimal. Warn ay before a job could eat a
  big share of the weekly limit.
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
    one approvals list until answered; once ay answers, apply it and never ask again.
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
