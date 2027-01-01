---
name: "goat-script"
description: "Write or check any Mister Poppins script (stats, GOAT, psych, gear, any topic) in ay's voice against the reference studies (Jxmy, MachineLoLing, voice guide, graph narration, section openers). Use before calling any script final."
---

> Lives in the repo at `.claude/skills/goat-script/`: load it as `goat-script` (the saved `anthropic-skills:goat-script` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/goat-script/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# goat-script: writing and checking a stats video script

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos; the pack carries them at the same paths (refs delta-03). Copy the method, not the content.

## Live rules
What is newer than this file is in `rules/goat-script.md` of this repo and wins over it. Read it with the skill, from `main`:
`git -C <clone> show origin/main:rules/goat-script.md` (no clone: the same path on raw.githubusercontent.com, repo
`aysn2306-crypto/valorant-goat`). If it can't be read, say so in the first reply. New rules go there, not here.

One skill for every script on this channel (League GOAT, Valorant GOAT, anything after). It brings together every
study we did, so a script is written from them and then checked against them with numbers. ay's rule (25 Nov):
**never call a script or graphic final until it has been compared side by side with the reference studies, with
a measured verdict.**


## Files and sources (in `<skill>/references/FILES-AND-SOURCES.md`)
Open `<skill>/references/FILES-AND-SOURCES.md` before step 1: it lists every file bundled in this skill (transcripts,
humanizer, check script) and the sources each step points to. Read the ones a step names; never work from memory.

## 1. Voice: read `<skill>/references/AY-VOICE.md` in full first (30 Dec)
It says how ay really talks, how to write a line ay hasn't said, and how to run the voice check. It is built on
`/mnt/project-files/voice-skill/AY-FREESTYLE.md` (what ay made up, word for word, private): open that too, every time, and the ledger.
**No script is finished without `voice_check.py` at zero FAIL** (step 6.2). The draft gate blocks one that skipped it.
- **ay's own words first.** ay said it in a message or a take they made up: that is the line. Never compare us with the recorded takes: there ay
  reads our script. The old caps built on them (30 words, "actually" twice per 1,000) are gone since 30 Dec.
- Long, joined sentences next to very short ones. Never a run of even ones, never two bare fragments in a row, never a list read
  out as labels. One number pair a sentence, the rest on screen.
- "I" for ay's choices and opinions, "the model" for results, never "AI". Never "honestly" (ay 3 Dec).
- Bring the viewer along: "let's", "we can see", "you guys", one real question every minute or two.
- One plain limit where it matters, then a confident sentence. Don't hedge every number.
- No AI shapes: "same X, same Y", "it isn't X, it's Y" as a habit, two-beat epigrams, pivots that announce
  ("here's the thing", "which raises a question"), clipped recaps, endings that sum up.
- Vary the openers: no three lines in a row starting the same way, no two parts opening with the same words.
- Recurring callbacks to ay's earlier video work better than new jokes ("the Elo system from my last video, the one
  chess uses"; "the model gave DRX a one in five hundred chance").

## 1c. Lessons from ay's 12.8 script pass (12 Dec 16:58)
ay T607: "I want you to be at a level where your scripts you could just pump out and it'll be ... very close to how I
would want it."
- Don't over-explain: if the viewer already knows it, don't say it ("game five" needs no "at two games each"; a pick
  of two players needs one reason, not their records).
- Say the superlative the data gives ("the most impactful the model found"), never a hedged "one of the most".
- Bridge out of every clip with the viewer's question ("Why does [player] look so calm under pressure? Let's
  find out.").
- Name the data source plainly when it isn't ours ("I used Riot's position data").
- Human jokes from the pattern: turn a dry stat into how fans see the team ("it's either [player] getting picked off,
  or them picking someone off").
- Lead into a play, then let it breathe: the line names the moment, then 2-3 s of gameplay and casters before it
  happens. Never narrate over the caster call.
- Say the change, not only the time ("plus thirty one percent in ninety seconds").
- Don't explain an aftermath nobody asked about (the clip is the point).
- Endings say what the research found, in ay's voice (ay's own sign-off words, never a stock line). No blunt one-liners into the closing clip.
- Admit a weak example in ay's voice rather than overselling it ("I know this isn't as much a [player] play as it is a
  [team] play").
- No dated titles that weren't true then (check the date of every "world champions", "MVP", "GOAT" label).

## 2. Flow
- Each line leads into the next: a "so", "but", "because" or a question that the next line answers.
- Open with a relatable truth, a question or one image, and pay it off at the end (callback).
- A part's order: what it is (in fan words) → the problem it solves → how the model does it (one worked example)
  → the graph → the winner → a reaction. Opinion lines react to a result or a moment; they never interrupt a
  method that hasn't finished, and they are not always the second line of a part.
- Opinion lines never add more praise for the obvious #1 (ay 25 Nov: "the video's about second best"); keep them general or about the contenders.
- Opinions are about the game itself: a champion, a series, a role, the eye test ("Chovy looks mechanically
  flawless"; Jxmy: "The eye test would certainly say so"). A real moment beats a general claim.
- **Announced topic = next lines (ay 25 Nov, caught twice).** When a line announces a topic ("let's start with skill", "next up is team impact"), every line straight after it is about that topic. Every problem is fixed before the part that relies on it (data and LPL problems before skill; Elo before titles and clutch).
- The sheet ay reads has ONE plain number per line (1, 2, 3 in reading order), no ids; the ids live in a LINE-MAP.csv for the edit.
- After any reorder, print the sheet in order with numbers and read the joins at every moved line (the builder once kept a stale order).
- Transitions are spoken sign-posts ("Next up is...", "But how sure can we actually be?"), not headings.

## 2b. What ay's psych 12.5 notes added (11 Dec 21:53-22:07, ledger T518-T555)
- **One question the whole video answers.** ay: "We're not answering one question, which is the one weakness with this
  video... they could just click off whenever they want." Before writing, name the one question (Valorant GOAT: who
  is the greatest, decorated or dominant?). Ask it in the first 30 s, come back to it at every part's end ("so does
  that make him the GOAT? Not yet..."), answer it last. A sections format is fine only if each section feeds it.
- **Stakes before a comeback.** Say what was on the line in fan terms before the turn (what the player had never won
  before makes the comeback more dramatic).
- **ay's line, ay's words, ay's rhythm** (30 Dec: a tightened version "just sounds too AI, bro. Like, you do this a lot").
  When ay has said a line, in a message or a recording, that is the line: keep the vivid words, the "right?", the "and yeah",
  the order the thoughts came in. Only cut what is said twice and fix what is wrong, and say which fact changed. Don't
  shorten it into a neat summary. In the check file, put ay's original beside every line that comes from ay and read the
  two aloud one after the other: if a word a friend would remember is gone, put it back.
- **Bridge every switch of subject** ("Now on to [player], the leader of our list, and his big play"), never a cold jump.
- **Never cover a topic twice** (BLG being tested at 3:00 and again at 4:20). Grep the script for each team and claim.
- **A source must back the exact claim.** A training-volume study doesn't prove "training was looser and more fun".
- **Jokes stay jokes.** A throwaway line gets no statistic ("17 of 92" on the fake Baron joke).
- **Don't lean on one explaining word.** ay pushed back on "luck" ("It's not luck... it's mental. In big games,
  players show up, they take risks"). Say what the data says once, in fan words, then give ay's view as ay's opinion.
- **Data channel: every claim gets a beat on screen.** When the lines are talk only for 10 s+ (psych 4:15: "nothing's
  backing it... we're like a data channel"), write the stat or the quick comparison that backs it into the line.

## 3. Talking over a graph (GRAPH-NARRATION)
1. One sentence that says what the graph is.
2. One line on what the measure means, in fan words. ay also wants the axes said when they aren't obvious
   ("going right means..., going up means..."), and the graph must move on those words (arrow along the axis).
3. Walk it bottom → middle → top, 2 or 3 names per region, numbers only for the 1 to 3 players the point is about. ay's own wording for this
   (1 Jan 2027, names taken out): "Some teams don't win very many fights. Some teams are around the middle, like X and Y, which were world
   winners, but still only just won above 50% of their fights. Then we get into some of the best we've ever seen, like Z. But then there's
   [the team], who were a statistical anomaly." The picture follows: only the group being said is lit, and a name appears when it is said.
4. Set a benchmark, then the outlier ("plus 12 is already elite... and then there's Faker at 21"). The outlier opens on "But then there's".
5. End on a one-line verdict, then cut. Faker is not on every graph; vary the side examples.

## 4. Section openers (SECTION-OPENERS)
- A number category opens straight on its graph, on the word that names it.
- An idea or judgement part opens on a word card over footage that shows the idea, then the graph.
- Footage must match the words (the player and the moment the line names).
- An unfamiliar metric gets its definition before the graph appears.

## 4b. Pyramid or tier sections (Jxmy's GOAT pyramid, transcripts/lm5qYTd2Qi8.txt, ay 25 Nov)
- Before filling any tier, say what the pyramid is. Jxmy's is 30 players he places himself ("based on my personal
  opinion"). ay's is different: tiers of greatness, not a 1 to N ranking. Everyone in a tier is on the same level,
  and just making the pyramid makes you elite, even in the bottom tier. Don't call it "N of the greatest players".
- Say what each tier means in words (GOAT; a real case for the throne; all-time greats; defined their era; the
  elite who left their mark), not as rank ranges.
- Then climb bottom to top, giving the reason for each surprising placement.

## 5. Sounding smart (MachineLoLing, checked 25 Nov)
What makes MachineLoLing sound expert is not long words, it's showing the working:
- **Name the method** and say what it does in one plain clause ("a quantile-quantile plot", "the 95% confidence
  interval"; ours: Elo, plus-minus, win shares, Monte Carlo, back-test).
- **Say where the data comes from and how much** ("4 million games across six patches"; ours: Leaguepedia and
  Oracle's Elixir, about 26,000 games, 527 players).
- **Say why a cut-off exists** ("at low sample sizes, it fluctuates a great deal"; ours: 40+ big series because
  fewer is luck).
- **Work one example** with real numbers (a coin flipped 100,000 times; ours: the 1,300 v 1,700 Elo example,
  Chovy with and without Gen.G).
- **State the assumption, then test it** ("this relies on our data being normal, so let's check").
- **Compare to a baseline** ("if you just picked players from the winning teams, you'd get 58%").
- **Admit the data limit and what would fix it** ("my data is a little thin here").
- Don't fake credentials: ay is new to the maths and says so in the outro; the working is the credibility.
- Every part, at least once (12 Dec): the sample said in the line, one plain limit followed by a confident clause, one
  worked example (real numbers from our data, or none), and "let's" or "we can see" while a graph is on screen. Swap
  "what a lot of people call..." for a number from our own models.
- Smart is not dumbed down: keep every method name and number; make it easy by splitting sentences, not by cutting
  the working.

## 5b. Chat humour (ay 12 Dec: "classic", jokes from Twitch chat; the list below is League's, so for another game or topic build its list from a real source first)
- Only memes checked on a real source (12 Dec list in `psych-video/draft-v9/vfinal/SCRIPT-VOICE-PASS.md`): "Classic"
  (deadpan duck emote: something predictable happens again), KEKW and LUL (laughing), the airplane "airport speedrun"
  for teams knocked out, xdd (the laughing rat of Caedrel's chat, fits Los Ratones), DoA's "Faker! What was that?!"
  (2013 Zed outplay). Check any new one first.
- Spoken asides cost nothing ("Classic.", "Faker, what was that?"). On-screen chat must be real messages from that
  moment and copies a pro reference frame. A meme's sound only when ay names it.
- About one joke a minute at most, on a real moment, never instead of the point; a joke gets no statistic.

## 6. The check (run it before calling anything final)
1. Read the studies in the table above that apply (graph lines: GRAPH-NARRATION; openers: SECTION-OPENERS).
2. **Voice, line by line:** `python3 <skill>/scripts/voice_check.py <script.md> --start --ledger <video>/ledger-work/raw-asks.md`, fill
   every row of `<script>.voice.md` as AY-VOICE.md says, run it again without `--start`: zero FAIL. Every version, also after one changed line.
   Then measure: `python3 <skill>/scripts/check.py <sheet.md or .txt> --lines`. If the
   output says WARNING, INCOMPLETE or "n/a" in the Jxmy, MachineLoLing or "ay" columns, the reference
   transcripts aren't there: run the bootstrap's refs step (delta-03 carries them at the shared-folder paths) or set
   `GOAT_REFS=<skill>/references/transcripts`, before trusting the verdict. It prints the script
   next to Jxmy, MachineLoLing, ay unscripted ("ay free") and ay reading our lines ("ay reads", never a target): sentence length and spread, sentences with 3+ numbers,
   "actually", "So" openers, fragments, joins, questions, we/let's, "I", named methods, sample sizes (spelled-out
   numbers count since 12 Dec), worked examples, why-it-matters, limits, baselines and the AI tells. `--lines` lists
   every sentence of 45+ words or 3+ numbers: fix each one or say why it stays.
2b. AI-tell read: go through `<skill>/references/humanizer.md` (blader/humanizer, MIT, built on Wikipedia's
   "Signs of AI writing"), strongest first: not X but Y, one-line closers that explain what the viewer just saw,
   sayings that sound deep, staged run-ups ("Honestly?", "here's the thing"), arguing with no one, forced triads,
   repeated openers, stock AI words, inflated significance, unnamed authority. A spoken script keeps ay's register:
   "let's find out" and "So yeah" are ay, not tells.
3. Cold read, EVERY line, as a viewer who knows the game but not stats (ay 25 Nov, after finding flow mistakes
   while recording). Write a check file with one row per line: what it's about, why it follows the line before, and
   whether it delivers what the last announcement promised. Fix every row that fails before going on. A method part
   must say what the player is measured on (the actual stats) before any adjustment; every adjustment says what it
   changes ("one more thing that changes what your stats are worth"); every "than expected" says expected by what.
   Example: lol-second-goat/polish-v19/CHECK-FLOW-25NOV.md.
   Then for each part also note: opens how, graph walk-through
   (yes/no per beat), opinion placement, method named, sample and baseline said.
4. `uv run tools/copy_lint.py` on every new line (repo root). Names checked on a real source for the field
   (Liquipedia/Leaguepedia, vlr.gg, the maker's page for gear), since ay talks by voice.
5. Check every cue word the graphics wait for still exists in the edited line (grep `W("<id>"`, `WA("<id>"` in
   video/src) or change the cue.
6. Verdict for ay: a short table of numbers (script vs Jxmy vs MachineLoLing vs ay unscripted), where it matches,
   where it falls short, and every changed line in full.
7. ay reads it aloud before the script is locked (12 Dec): one read-aloud sheet, every line numbered in reading order,
   changed lines marked old -> new with one line of why, new lines marked, ay's own lines tagged (from the voice table), the open picks folded
   in where they land (example: `psych-video/draft-v9/vfinal/SCRIPT-VOICE-PASS.md`). Nothing is final, recorded or
   built until ay has read it out loud and said which numbers to change. ay's changes go into AY-FREESTYLE.md the same day.

Targets: sentence spread 8 or more and 12% or more of sentences at 25+ words (voice_check.py fails less); no 3+ stats in a sentence without a
reason; numbers under 35 per 1,000 words; fragments under 1 in 8; we/let's at least 4 per 1,000; a named method, a sample size, one limit and one worked example in
every method part; a baseline for every claim a graph proves; zero "honestly", "AI", dashes, "same X, same Y"; at most one of each other AI shape.
