---
name: "short-scripts"
description: "Write, rewrite or check the script of any Short (vertical video under about 90 seconds): hook, middle, numbers and last line, from a word by word study of 48 narrated Shorts with 1M+ views. Use for every Shorts script or line, before ay reads it. Long videos use goat-script."
---

# short-scripts: writing and checking a Short's script

Newer rules, if there are any, are in `rules/short-scripts.md` on `main` and win over this file.

ay, 23 Dec 2026: study how Shorts with 1M+ views talk, find their intro, middle and ending, and use it for ours.

**Order when things differ:** ay's own line, word for word. Then a true number. Then the patterns here. For ay's voice use
`goat-script`, sections 1 and 1b. Its sections on long videos (chapters, conclusion, named methods, limits) don't apply to a Short.

## What the study can and can't say
48 narrated Shorts over 1M views from 14 channels, 18 under 1M from the same channels, 21 small ones from 12 other channels
(views read 23 Dec 2026, transcripts by Whisper; skits, interviews and Shorts with no narrator left out).
- The same channels' weaker Shorts are written almost the same way. So this gets a script to the professional standard. It
  doesn't make a video go viral: the subject, the picture and the size of the channel are not measured here.
- The clear gap is between the big narrators and the small channels, and it is mostly choppiness.

| Median | 1M+ | Under 1M, same channels | Small channels |
|---|---|---|---|
| Words in a sentence | 18 | 18 | 8 |
| Sentences of 5 words or fewer | 7% | 9% | 37% |
| First sentence over at | 3.2 s | 3.0 s | 2.6 s |
| Words in the last sentence | 21.5 | 15 | 7 |
| Numbers in the script (written as digits) | 1 | 4 | 5 |
| Words a second | 3.2 | 3.6 | 2.4 |

Coach Clank and Why Guy, the closest basketball narrators, talk at about 4 words a second and finish the first sentence by about 2.5 s.

## Write it in this order
### 1. Find the last line first
Pick the strongest true thing in the material and keep it for the end. What the 48 end on:

| Ending | Count | Example |
|---|---|---|
| The result, or the last thing that happens | 14 | "...the toucan could pick up fruit again." (zackdfilms) |
| The reason, or what it leads to | 10 | "...they would always be one step behind him." (zackdfilms) |
| The strongest fact, saved for last | 8 | "...one of the few people in the world who can dunk without jumping." (Coach Clank) |
| A twist or a joke that is also a fact in the story | 6 | "...hire him as Shohei Otani's translator." (What If Bagel) |
| "Subscribe" or "see the full video" | 4 | only Cleo Abram and HowTown, to sell a long video |
| Something else (advice, a quote, a cut from a long video) | 6 | |

- Never "So yeah" (ay, 23 Dec). None of the 48 does it.
- No recap and no verdict on what the viewer just saw. The last line carries something new.
- A full sentence, not a clever closer. "That math rewrote basketball" is how the small channels end.
- Stop talking and cut: about 0.4 s after the last word. Gameplay may run on when it is the play just described.

### 2. The first line
One sentence, 7 to 12 words, naming the player and the odd thing about them. Four ways the 48 open:
- **A claim about the subject (22):** "This player is so big he makes everything look small."
- **Inside the action (12):** "He swallowed a tiny button battery and it got stuck in his throat."
- **A question (10):** "Could Michael Jordan play in today's NBA?"
- **You, in a situation (4):** "If you get close to a mantis, you might notice a small black spot on its eye..."

No greeting, no "in this video", nothing about how the video was made. The second line starts the explanation or shows the first proof.

### 3. The middle
- **One thread.** Every line is caused by the line before it, or beats it. If two lines can swap places and nobody notices, it is a list.
- **Two shapes work.** *How it works:* odd thing, "You see," the reason, what that leads to, the result. *Ranking:* each fact
  odder than the last, with the oddest at the end.
- **Join the sentences.** About 1 in 5 opens with But, And or So. Inside a sentence use "so", "because", "which", "meaning", "as".
  To go up a step: "But even weirder", "And on top of that", "What's even more impressive", "But I think the craziest thing".
- **Mostly 12 to 25 words a sentence.** A very short one is a rare punch. Over 30 words, split it if ay would run out of breath.
- **Say what happens, not what it is called.** Present tense, everyday words, "he" and "you".
- The deadpan What If Bagel style (8 words a sentence) works because every sentence is a new event. Don't use it for an explanation.

### 4. Numbers (the ESPN science style ay wants)
- Few. A science Short can hold more than a story, but each number has to change what the viewer pictures.
- **Number, then a thing they know, then what it does to somebody.** ESPN Sport Science on Wembanyama: an 8 foot wingspan, "about the
  length of a cargo van", then the extra foot of space a shooter needs because of it. (A style reference: that Short has few views.)
- **One yardstick for the whole script.** Cleo Abram weighs three clouds in elephants. Veritasium (400k views) runs a bee,
  a mouse and a whale on the same AA battery. Changing the unit each time makes the viewer start again.
- **Clear on one listen.** Say what happens first and the count second. Not "65 of them turned into possessions". Instead: "When he
  blocks it, his own team usually gets the ball back." Then the count, if it is still needed.
- At most two numbers in one sentence. A comparison needs both sides said: him, and the average player.
- The evidence is a measurement or a season. Never a video game rating, and not one game as proof (ay, 23 Dec). One play is fine as the picture.
- The evidence suits the player. Force for a strong one, reach for a long one.

### 5. Read it as a viewer
1. Cover the script and say what each line told you. A line you can't repeat gets rewritten.
2. For every line: what does it add that the line before didn't?
3. Read it out loud at the narrator's pace. ay reads it out loud before it is locked.

## Check it
Put only the spoken lines in a text file, one per row:
```
python3 .claude/skills/short-scripts/scripts/short_check.py script.txt --wps 3.3
```
`--wps` is the narrator's measured pace. Fix every FAIL. Read every LOOK again, then fix it or say why it stays: professional
scripts trip a few too. Then do the names, facts and AI-tell steps of `goat-script` section 6 (steps 2b, 3 and 4).

Send ay the script as numbered lines, with ay's own lines marked, what changed, and one recommended ending.

## Where the evidence is
Project folder `threads/short-scripts-study/`: `STUDY.md`, `data/scripts.json` (every measured script) and `scripts/an.py` (the
measuring). Full transcripts stay there and never go in this public repo.
