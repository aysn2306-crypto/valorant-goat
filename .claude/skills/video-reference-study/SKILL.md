---
name: "video-reference-study"
description: "Study a YouTube reference (Jxmy or any top creator in the video's niche) for graphs, panels and transitions and rebuild them in our style in Remotion, with measured side-by-sides. Use for any reference pull or new graphic."
---

> Lives in the repo at `.claude/skills/video-reference-study/`: load it as `video-reference-study` (the saved `anthropic-skills:video-reference-study` is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/video-reference-study/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# video-reference-study

Built from our Jxmy pipeline (Documents/jxmy-graphs/tools, reference-video-frame-study) plus six parts of ay's vault skills (copies in /mnt/project-files/skills/vault-refs/, see COMPARISON.md).

## Live rules (read before anything else in this skill)
This skill holds the stable steps. Newer rules for it live in the public repo `aysn2306-crypto/valorant-goat`, folder
`rules/`, on `main` (we merge every change ourselves). At the start of every thread that uses this skill, read `rules/ALL.md`
and `rules/video-reference-study.md` and follow them: where they and this file differ, the repo file wins; ay's newest message and
the project's own RULES.md win over both.
```bash
# with the repo clone (usually /home/user/valorant-goat), latest main even if the clone is older:
git -C /home/user/valorant-goat fetch -q origin main && git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/video-reference-study.md
# no clone in this project:
curl -fsSL https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/ALL.md https://raw.githubusercontent.com/aysn2306-crypto/valorant-goat/main/rules/video-reference-study.md
```
If neither works, say so in your first reply and work from this file; never carry on as if you had read them. Name
the rules files you read in your first reply. New rules go in the repo, not in this file (`rules/README.md` says how).


## Files in this skill (open them: they are part of the skill)

This skill's folder is the "Base directory" shown when it loads; `<skill>` below means that folder. Scripts are also kept in the shared folder (path given), copied there from the repo's `kit/` by the
`video-project-bootstrap` skill. Run the shared-folder copy (from kit); the skill's bundled copy in `scripts/` is
the fallback only when the shared-folder file is missing. The two copies are the same file (synced 13 Dec).

| File | What it is | Open it when |
|---|---|---|
| `<skill>/references/images/example-strip-sheet.jpg` | what a finished strip sheet looks like (Jxmy line chart, time on every tile) | before cutting your own strips |
| `<skill>/references/images/all-jxmy-styles.jpg` | every Jxmy chart style on one sheet | step 1, checking what we already have |
| `<skill>/references/images/good-sbs-8c0k.jpg` | a side-by-side ay liked | step 6 |
| `<skill>/references/images/wrong-vs-right-ref-P1n.jpg` | a "reference" frame that was really gameplay, next to the right frame | before choosing any reference frame |
| `<skill>/scripts/cut.py, scan.py` | frames + strip sheets; 144p skim sheets (live: `video-research/jxmy-graphs/tools/`; PC: `Documents\jxmy-graphs\tools`) | steps 2-3 |
| `<skill>/scripts/yt_storyboard.py, ref_triage.py` | storyboard skim without download; drop near-duplicate frames (live: `skills/vault-refs/tools/`) | steps 2-3 |
| `<skill>/scripts/cuts.py, sheet-filter-3s.txt` | cut rate by scene score; 3 s whole-video sheet filter (live: `video-research/watch-method-test/`) | whole-video study |
| `<skill>/scripts/refsheet.py, sbs.py` | pick the finished-graph frame from a folder; ours \| ref from the pro's own frame file | steps 4 and 6 |

**Look at the pictures, not the notes.** The Read tool shows you an image. A text note about a reference is not the reference: every frame you choose, build from or compare against is opened with Read in this thread, and you write one line of what you saw (chart type, axes, what's lit up) before using it. Files opened go in the first reply.

## Hard rules
- Runs on ay's PC in the background at BelowNormal priority. Never open a browser, window or tab, and never take focus (ay games).
- Frame study is the backbone. An AI watcher (GPT-6.3 Astra, ay-project-workflow 8b) may index moments and read screen text, never prove motion, easing, timings, sound, facts or judgements. Speech comes from captions or Whisper; ay judges sound by ear.
- Downloads go in `%USERPROFILE%\Videos\ref-downloads\<video>\` (an SSD folder only once ay names and approves it); delete every clip once its frames are saved.
- Never say a reference was used unless its frames are in the shared folder and you opened them. Build with the frame FILES open; notes only point to frames.
- No self-scores. Measured differences and a side-by-side only.

## 1. Check what we have
Our own footage first (if this project has indexed any): `tools/footage-eyes/eyes.py search "<what you need>"` over the indexed library finds kinds of
scene (trophy lifts, crying players, webcams) without a download. References: INDEX.md: video-research/jxmy-graphs/ (style-sheets first), jxmy-graphics/, jxmy-cards/, chart-refs-2/, graphs-0.5s-jxmy-machineloling/; best earlier builds in graph-stills/, samples-*/, motion-tests/. Pull new footage only if nothing fits.

## 1b. Astra index (optional, for long videos)
Cut the spans into 30-60 s clips with PROMPT.txt in `Documents\astra-inbox\<job>\` (at most 20 files;
expert-video-study's `astra_clips.py`). ay drags them into a NEW Astra chat and pastes the prompt (how: `gpt-tandem`). Save the answer as
`astra/<slug>-raw.md`, marked UNCHECKED; every line used gets a frame, caption or measurement and a USE / reject verdict.

## 2. Skim without downloading
`python -I <skill>/scripts/yt_storyboard.py <video_id> <out>/sb.jpg 10 1` (storyboard sprites, no download). If that's too coarse, do a 144p skim (`yt-dlp -f 160`) at 1 frame per 2 s on 10x8 labelled sheets (scan.py), then delete it. Open every sheet and write a spans list: gid,start,end,style,what (start about 1 s early). Key moments only.
For a whole-video study (structure, pacing, art styles by act), download the whole video once at 720p with captions and page info in the ONE batched download ask, then make a contact sheet every 3 s of the whole video (6x6 tiles, time on every tile; filter in video-research/watch-method-test/sheet-filter-3s.txt) and open every sheet. Measure the cut rate with ffmpeg scene scores (fps=10, threshold 0.15, cuts.py) and compare with our own last video measured the same way.

## 3. Download only the spans
Run `yt-dlp -f "bv*[height<=1080][ext=mp4]" --download-sections "*m:ss-m:ss" --force-keyframes-at-cuts` per span. Then cut.py: frames every 0.25 s (0.5 s for long holds), strip sheets 8x6 with a time on every tile. For pops, impacts and number ticks, use `-fps_mode passthrough`. Run ref_triage.py to drop near-duplicates. Open the strip sheets with Read: a graph's folder starts and ends on non-graph shots, so note in MANIFEST.csv the first and last frame where the graph is on screen and the frame where it is finished. Delete the clip. Add a MANIFEST.csv row per graph.

## 4. Measure
For each open strip, write `time: what happens`. Make a timing table per graphic: element, start, duration, easing, overshoot, stagger, hold, camera move. Tag every number [F] frame / [W] written source / [P] guess; [P] never goes into a build. Fit easing by tracking one edge per frame, and name the Remotion Easing.
Audio: silences with `silencedetect=n=-40dB:d=0.5` (black + silence on act turns), loudness with ebur128, and a spectrogram (`showspectrumpic`) of any claimed sound effect: a real effect shows as a broadband transient in a speech gap; a music bed shows as a steady low band.

## 4b. Studying how a creator uses footage against the script (the MOCH method, 11 Dec)
When the question is "how does X link clips to the words" (not one graphic): 1 fps sheets of the whole video with the
time on every tile, the captions, ffmpeg scene cuts, and the game clock read from the HUD at each cut. Then measure:
share of runtime that is gameplay, stretch lengths, which line sits over which clip and why (MOCH's three uses), every
cut inside gameplay checked by clock (continuous or a skip between beats). Example and template:
`video-research/moch-gameplay/MOCH-GAMEPLAY-STUDY.md`; its rules live in `gameplay-clip-editing`.
For sound in a reference (drops, beds, handovers), measure as in `stats-video-sound` ("Measuring a new reference").

## 5. Build (one sample first)
Build with `stats-graph-build` (its step 4b lists the graph mistakes ay has flagged). Use Remotion with dataviz loaded before any chart code. Our data, our palette, Jxmy grammar. Keep the frame files open throughout. Follow LOCKED-VISUALS.md and RULES.md.

## 6. Check
- Render our stills at the reference's key times and hstack them, ours | ref, labelled, with `<skill>/scripts/sbs.py` from the reference's own frame file (never the half of an older side-by-side); for motion, stack the strips. Open every side-by-side with Read and check the ref half shows the graph you named.
- Pixel-compare layout, colours, axis and title placement, and list the concrete differences.
- Final drafts: one fresh critic agent per graphic compares our strips with the ref (a list, not a score), max 3 rounds (ay OK 2 Dec).
- Save under compare/vN/ in the shared folder. ay reviews inside the full draft.

## Done when
Frames, strips, MANIFEST and the timing table are in the shared folder with an INDEX line, the clips are deleted, and the first reply names the skills loaded and frame folders opened.
