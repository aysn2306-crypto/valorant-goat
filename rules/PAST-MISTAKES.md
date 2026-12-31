# Past mistakes and red flags

Read before building when the project has no MISTAKES.md of its own. Word for word from the old `ALL.md`.
Section numbers in brackets are the old ones.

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
   one pass, splice; a full render only when the change really touches every scene.
7. Asks lost: notes never split into rows, rows written as summaries, DONE ticked from the plan. Split every ay
   message into rows in ay's words the same day; DONE needs a frame or proof from the current output.
8. Context lost to compaction and rules lost in old briefs. HANDOFF.md every round, at most 2 compactions per job
   (section 2); every new rule into `rules/` (or the project's RULES.md when private) the same turn.
9. ay's ideas dropped and proposed cuts left cut. Ideas log; ideas built by default; never drop one silently, keep the
   version that has it.
10. Decisions mishandled: judgement calls made without a word about it, or re-asked after ay had decided. Make the call, name it
    afterwards, keep the old version (`ALL.md`, "Decide, don't ask"); once ay answers, apply it and never ask again.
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
18. Incomplete drafts with stand-ins, downloads asked one by one, known problems carried forward in a file. Download
    everything the build needs before it starts, no placeholders, and every known open problem named to ay in the delivery.
19. Tools that broke silently between sessions. Smoke-test tools at project start and after any edit.

Added 31 Dec, from the game project (22 to 30 Dec):
20. Built from an old pack: sizes in it had changed since. Refresh what the maker works from, then have it say back the sizes and rules. Wrong answer, no start.
21. Said a tool can't do something without looking it up. Open its official docs before saying no or handing ay the step.
22. Sent a link that still played the old version. Open the link and look at the frames right before sending it.
23. A PR text said "tests pass" while one failed: test, push and merge were one command. Read the result first, write the text from it.
24. Work nobody asked for: five sounds remade on a loose reading of ay's words, with only GPT's marks and our own measuring as proof. ay scrapped all five. Before a
    job of our own, name ay's words that ask for this very thing. None: suggest it, don't build it.
25. A famous name, the wrong clip: a reference that shows something else than what is being built fails every time. The film has to show that very thing.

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
| "ay probably wants this changed too" | Change only what ay asked. A new idea of ours is named as a suggestion, never slipped in. |
| "I need ay's OK to download this" | Get it in the background and say so. Only a prompt from the PC session itself goes to ay. |
| "I'll ask ay to download or upload it" | Claude does the fetching; skills change by a repo PR we merge, never an upload ask. |
| "The checks are slow, ay is waiting" | A draft that skips a gate is not sent. Say it is late rather than send it unchecked. |
