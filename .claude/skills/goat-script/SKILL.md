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
**never call a script or graphic final until it has been compared side by side with the reference studies.**


## Files and sources (in `<skill>/references/FILES-AND-SOURCES.md`)
It lists every file bundled in this skill and the studies each step points to. Open the ones a step names; never work from memory.

## 1. The story comes first: read `<skill>/references/WRITE-A-PART.md` before every part (1 Jan 2027)
One page: what the viewer should think after the part, the beats, what to cut, facts last. It replaces the old voice guide. ay, 1 Jan 2027: "I feel like we have bad
rules in place or something." We did: the old check scored sentence lengths and made each of our lines borrow three words of ay's, so we wrote lists of stats with ay's phrases stuck on.
- **ay's own words first.** ay said it in a message or a take they made up, or turned our line into it: that is the line, without the fillers.
  Passages: `/mnt/project-files/voice-skill/AY-FREESTYLE.md` (private), and the video's ledger. Never learn ay's voice from the recorded takes: there ay reads our script.
- Everything else is ours to rewrite, also when it holds a phrase of ay's. Don't paste ay's phrases into our lines.
- "I" for ay's choices and opinions, "the model" for results, never "AI". No fillers: "you know", a loose "like", "honestly".
- No AI shapes: "same X, same Y", "it isn't X, it's Y" as a habit, two-beat epigrams, pivots that announce
  ("here's the thing", "which raises a question"), clipped recaps, endings that sum up.
- Callbacks to ay's earlier video work better than new jokes ("the Elo system from my last video, the one chess uses").

## 1c. Lessons from ay's 12.8 script pass (12 Dec 16:58)
- Don't over-explain: if the viewer already knows it, don't say it ("game five" needs no "at two games each"; a pick
  of two players needs one reason, not their records).
- Say the superlative the data gives ("the most impactful the model found"), never a hedged "one of the most".
- Bridge out of a clip with the question the viewer has right then ("Why does [player] look so calm under pressure?").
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
- Parts hang together because each one shows what the last one couldn't answer (WRITE-A-PART.md, step 1). A "so" or "but" that joins two unrelated facts is not a link.
- Open with a relatable truth, a question or one image, and pay it off at the end (callback).
- Opinion lines react to a result or a moment; they never interrupt a method that hasn't finished.
- Opinion lines never add more praise for the obvious #1 (ay 25 Nov: "the video's about second best"); keep them general or about the contenders.
- Opinions are about the game itself: a champion, a series, a role, the eye test ("Chovy looks mechanically
  flawless"; Jxmy: "The eye test would certainly say so"). A real moment beats a general claim.
- **Announced topic = next lines (ay 25 Nov, caught twice).** When a line announces a topic ("let's start with skill", "next up is team impact"), every line straight after it is about that topic. Every problem is fixed before the part that relies on it (data and LPL problems before skill; Elo before titles and clutch).
- The sheet ay reads has ONE plain number per line (1, 2, 3 in reading order), no ids; the ids live in a LINE-MAP.csv for the edit.
- After any reorder, print the sheet in order with numbers and read the joins at every moved line (the builder once kept a stale order).

## 2b. What ay's psych 12.5 notes added (11 Dec 21:53-22:07, ledger T518-T555)
- **One question the whole video answers.** ay: "We're not answering one question, which is the one weakness with this
  video... they could just click off whenever they want." Before writing, name the one question (Valorant GOAT: who
  is the greatest, decorated or dominant?). Ask it in the first 30 s, come back to it at every part's end ("so does
  that make him the GOAT? Not yet..."), answer it last. A sections format is fine only if each section feeds it.
- **Stakes before a comeback.** Say what was on the line in fan terms before the turn (what the player had never won
  before makes the comeback more dramatic).
- **ay's line, ay's words** (30 Dec: a tightened version "just sounds too AI, bro. Like, you do this a lot").
  Keep the vivid words and the order the thoughts came in. Cut what is said twice and the fillers, fix what is wrong and say which fact changed. Don't
  shorten it into a neat summary: if a word a friend would remember is gone, put it back.
- **Never a cold jump** to a new subject: the line before says why we go there.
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
   Use those exact openers on one graph a video. The order is the rule; on every other graph find new words, or the script sounds like a form (it was in four lines of one script).
4. Set a benchmark, then the outlier ("plus 12 is already elite... and then there's Faker at 21").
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

## 5. Showing the working (MachineLoLing, checked 25 Nov; ay 2 Jan 2027)
The details of our model are what viewers come for, so a part that uses it shows how it works: the five steps are in WRITE-A-PART.md, step 3. They are an order, not a quota for every part.
On 1 Jan 2027 this section said to show the working only where a fan would doubt the result. That was wrong: ay missed "the nitty-gritty, the details of the algorithms" the next day.
- The pieces: the method in one plain clause, where the data is from and how much, why a cut-off exists, one worked example with real numbers, or a baseline
  ("if you just picked players from the winning teams, you'd get 58%").
- A real limit is said once, plainly, and the next clause is confident. No hedging, and no "a model made this, so it's not perfect" (ay 1 Jan 2027).
- Don't fake credentials: ay is new to the maths and says so in the outro.

## 5b. Chat humour (ay 12 Dec: "classic", jokes from Twitch chat; the list below is League's, so for another game or topic build its list from a real source first)
- Only memes checked on a real source (12 Dec list in `psych-video/draft-v9/vfinal/SCRIPT-VOICE-PASS.md`): "Classic"
  (deadpan duck emote: something predictable happens again), KEKW and LUL (laughing), the airplane "airport speedrun"
  for teams knocked out, xdd (the laughing rat of Caedrel's chat, fits Los Ratones), DoA's "Faker! What was that?!"
  (2013 Zed outplay). Check any new one first.
- Spoken asides cost nothing ("Classic.", "Faker, what was that?"). On-screen chat must be real messages from that
  moment and copies a pro reference frame. A meme's sound only when ay names it.
- About one joke a minute at most, on a real moment, never instead of the point; a joke gets no statistic.

## 6. The check (every version)
A pass here means the facts hold and ay's words are still ay's. It doesn't mean the script is good: only the reads can say that.
1. **The reads** of WRITE-A-PART.md step 6: each part next to the one before, out loud, then a fresh reader.
2. **Facts, fillers, ay's lines:** `python3 <skill>/scripts/voice_check.py <script.md> --start --ledger <video>/ledger-work/raw-asks.md`, fill the part rows (step 1 of the
   page) and the line rows (AY: where ay said it; NEW: the file its facts come from), run it again without `--start`: zero FAIL. The draft gate runs it as V1.
   `python3 <skill>/scripts/check.py <sheet.md> --lines` prints numbers beside Jxmy, MachineLoLing and ay. Read them if something feels off; **none of them is a target.**
2b. AI-tell read: go through `<skill>/references/humanizer.md` (blader/humanizer, MIT, built on Wikipedia's
   "Signs of AI writing"), strongest first: not X but Y, one-line closers that explain what the viewer just saw,
   sayings that sound deep, staged run-ups ("Honestly?", "here's the thing"), arguing with no one, forced triads,
   repeated openers, stock AI words, inflated significance, unnamed authority. A spoken script keeps ay's register:
   "let's find out" and "So yeah" are ay, not tells.
3. Cold read, EVERY line, as a viewer who knows the game but not stats (ay 25 Nov). One row per line: what it's about, why it follows the line before, whether it
   delivers what was promised. Fix every row that fails. A method part says what the player is measured on before any adjustment; every "than expected" says expected by what.
4. `uv run tools/copy_lint.py` on every new line (repo root). Names checked on a real source for the field
   (Liquipedia/Leaguepedia, vlr.gg, the maker's page for gear), since ay talks by voice.
5. Check every cue word the graphics wait for still exists in the edited line (grep `W("<id>"`, `WA("<id>"` in
   video/src) or change the cue.
6. ay doesn't read scripts to approve them (1 Jan 2027) and hears the words in the draft. Changed lines go in the draft's message in full, old next to new, when there are
   only a few. What ay changes goes into AY-FREESTYLE.md the same day, with our line beside it: those pairs are what this skill is built on.

Limits that are ay's: zero "honestly", "AI", dashes, "same X, same Y".
