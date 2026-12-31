---
name: "video-reference-study"
description: "Choose, study and rebuild a reference (Jxmy, MOCH or any top creator): what is said over it, why the picture is used there, whether our line needs the same thing, then measured side-by-sides. Use for any reference pull, any reference put beside a script line, and any new graphic."
---

> Load it as `video-reference-study` (the saved `anthropic-skills:` copy is older).
> Changes are PRs we merge ourselves, never uploads. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# video-reference-study

What is newer than this file is in `rules/video-reference-study.md` on `main` and wins: `git -C <clone> show origin/main:rules/video-reference-study.md`.
`<skill>` is this skill's folder (the "Base directory" shown when it loads).

## 1. Why is it there? (before a reference is picked, copied or sent)
ay, 31 Dec 2026: "All you were looking at in the references was the image, this color and layout. That's it. You weren't actually understanding why it was used in the
scenario itself and applying it to our situation." Take the picture's job first, its look second.

1. **Our line first.** Write what it means in one plain sentence, before opening any reference.
2. **Open the finished picture** full size, not the first frame or one still moving. Name every part that makes it work.
3. **Read what is being said there,** from the sentence before to the sentence after: `<skill>/scripts/ref_card.py words <captions> <start> <end>`. No captions: add
   them to the next download. The words turn verdicts round: a glowing line leaving the rest behind was the pace of the best scoring games ever, not one team ahead of the others;
   a ranking that looked right for three separate years was one race, week by week: out. None saved: say "words not read", don't guess, and build nothing on it until they are.
4. **Write the job:** what is set against what, and what the viewer thinks when it's done. No names, sport or colours, but not so loose that it fits any line. Then the same for our line.
5. **Four checks. One no and it's out, even if ay sent it:**
   - the same type of graphic: our line can truly be shown that way (a Blender short is no reference for a bar chart);
   - the same job: the two sentences match. Dropping a label or adding a player is fine, losing the comparison is not. Half a match is a no: at most take how it moves, and say so;
   - the finished frame, and we can get every part it needs (name the numbers or clips still missing);
   - not already used by us: not the same scene or chart in a published video. A detail we once borrowed from it is fine.
6. **Make the card:** `ref_card.py card` puts the pictures, the words, why it's there and what our line says on one sheet. ay sees it before the build; don't wait for a yes.

**No match means no reference.** That's normal: say "nothing yet" and what kind of clip would help. Never fill the hole with the nearest thing, or because ay sent it or nobody has used it.

| ay's own examples | Its job there | Our line | Verdict |
|---|---|---|---|
| Chess Short | pieces moving on a board, right for our chessboard scene | how Elo points move | **Out.** "How would it have anything to do with showing elo?" |
| Reel, "What if you could stop time?" | the world freezes and one person walks through it | Faker then and now | **Out.** A shared word (time), not a shared job |
| Jxmy, with and without a star | the wins drop without him, then a second star the same way, so you know if that's a lot | T1 without Faker | **In,** from its last frame: several stars, not only the first |
| Jxmy, score over the footage | the same stamp on real footage, game after game: it keeps happening | five lost finals | **In:** series score over T1 packing up or shaking hands. His team won, that's fine |
| Jxmy, trading cards | one card for each player's face and role | a player swap | **Out:** right job, but we have used it |
| MOCH, wires over a face | they cross it as he says this was his ceiling, and let go before the next act | someone held back | **In:** the picture acts out the line |

It goes wrong both ways: a shared word, subject or colour is not a match, and another sport or a winner where we lost is no reason to drop one.

**Look here first:** `best-scenes/REFERENCES.md`, `video-research/jxmy-graphs/` (`MANIFEST.csv`, words in `graph-spans-with-narration.txt` and `transcripts/`), `chart-refs-2/`,
`moch-23h0pZjZxRg/TECHNIQUES.md`, then INDEX-FULL.md.

## Hard rules
- Runs on ay's PC in the background at BelowNormal priority. Never open a browser, window or tab, and never take focus (ay games).
- An AI watcher (GPT-6.3 Astra) may index moments and read screen text, never prove motion, easing, timings, sound, facts or judgements. Speech comes from captions or Whisper.
- Downloads go in `%USERPROFILE%\Videos\ref-downloads\<video>\` (an SSD folder only once ay names it). Deleted the same day, once what we need is saved and checked (`rules/ALL.md`, "ay's PC").
- Never say a reference was used unless its frames are in the shared folder and you opened them with Read in this thread. Build with the frame FILES open; notes only point to them.

## 1b. GPT watches the motion (a fixed step since 26 Dec)
Give GPT a frame sheet of the span with the time on every frame (`gpt-tandem`, section 1) and ask how it moves: what appears when, easing, holds.
Claude sends and reads it, not ay. Save the answer marked UNCHECKED; every line used gets a frame, caption or measurement.

## 2. Skim without downloading
`python -I <skill>/scripts/yt_storyboard.py <video_id> <out>/sb.jpg 10 1` (no download). Too coarse? A 144p skim (`yt-dlp -f 160`) at 1 frame per 2 s on 10x8 labelled sheets (scan.py), then delete it. Open every sheet and write a spans list: gid,start,end,style,what (start about 1 s early). Key moments only.
Whole-video study (structure, pacing, art styles by act): download it once at 720p with captions (no OK needed), a contact sheet every 3 s (sheet-filter-3s.txt), open every sheet. Measure the cut rate (cuts.py, fps=10, threshold 0.15) beside our own last video.

## 3. Download only the spans
Run `yt-dlp -f "bv*[height<=1080][ext=mp4]" --download-sections "*m:ss-m:ss" --force-keyframes-at-cuts` per span. Then cut.py: frames every 0.25 s (0.5 s for long holds), strip sheets 8x6 with a time on every tile. For pops, impacts and number ticks, use `-fps_mode passthrough`. Run ref_triage.py to drop near-duplicates. Save the captions with the frames. Open the strip sheets with Read: a folder starts and ends on non-graph shots, so the graph's MANIFEST.csv row names its first, last and FINISHED frame, and its job. Delete the clip.

## 4. Measure
For each open strip, write `time: what happens`. Make a timing table per graphic: element, start, duration, easing, overshoot, stagger, hold, camera move. Tag every number [F] frame / [W] written source / [P] guess; [P] never goes into a build. Fit easing by tracking one edge per frame.
Sound: `stats-video-sound`, "Measuring a new reference". A claimed sound effect has to show on a spectrogram as a short burst in a speech gap.

## 4b. Studying how a creator uses footage against the script (the MOCH method, 11 Dec)
For "how does X link clips to the words" (not one graphic): 1 fps sheets of the whole video with the time on every tile, the captions, scene cuts, and the game clock at each
cut. Measure the share of gameplay, stretch lengths, which line sits over which clip and why, and every cut inside gameplay by clock. Template:
`video-research/moch-gameplay/MOCH-GAMEPLAY-STUDY.md`; its rules live in `gameplay-clip-editing`.

## 5. Build (one sample first)
Build with `stats-graph-build` (its step 4b lists the graph mistakes ay has flagged), dataviz loaded before any chart code. Our data, our palette, the reference's way of making its point.

## 6. Check
- First read our line beside our still: does it do the job on the card? If not, the layout doesn't matter yet.
- Then stills at the reference's key times, ours | ref, with `<skill>/scripts/sbs.py` from the reference's own finished frame file (never the half of an older side-by-side); for motion, stack
  the strips. Open every one and list the concrete differences.
- Final drafts: one fresh critic agent per graphic, a list, not a score, max 3 rounds (ay OK 2 Dec).
- Save under compare/vN/ in the shared folder, the card beside it. ay reviews inside the full draft.

## Files
Scripts in `<skill>/scripts/`: `ref_card.py` (step 1), `refsheet.py` (find the finished frame in a folder), `yt_storyboard.py`, `scan.py`, `cut.py`, `ref_triage.py`, `cuts.py`, `sheet-filter-3s.txt`, `sbs.py`.
Pictures in `/mnt/project-files/skills-private/video-reference-study/references/images/`: `good-sbs-8c0k.jpg` (a side-by-side ay liked), `wrong-vs-right-ref-P1n.jpg` (gameplay taken for a graph), `all-jxmy-styles.jpg`, `example-strip-sheet.jpg`.

## Done when
Frames, strips, the card, MANIFEST and the timing table are in the shared folder with an INDEX line, and the clips are deleted.
