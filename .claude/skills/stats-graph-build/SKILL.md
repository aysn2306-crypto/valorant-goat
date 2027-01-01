---
name: "stats-graph-build"
description: "Use whenever one of ay's videos needs a data graph, chart, stat card, ranking, table or source page (any topic): build it in Remotion from a pro reference picked by the shape of the data, time it from the reference's frames, clock it to the voice, and prove it side by side."
---

> Load it as `stats-graph-build` (the saved `anthropic-skills:` copy is older).
> Changes are PRs we merge ourselves, never uploads. Images, transcripts and audio it names: `/mnt/project-files/
> skills-private/stats-graph-build/`, same paths. `%USERPROFILE%` = ay's Windows home (`~` in the device tools).

# stats-graph-build: one graphic, start to finish

Paths under psych-video/ and lol-second-goat/ are worked examples from the first two videos; the pack carries them at the same paths (refs delta-03). Copy the method, not the content.

## Live rules
What is newer than this file is in `rules/stats-graph-build.md` of this repo and wins over it. Read it with the skill, from `main`:
`git -C <clone> show origin/main:rules/stats-graph-build.md` (no clone: the same path on raw.githubusercontent.com, repo
`aysn2306-crypto/valorant-goat`). If it can't be read, say so in the first reply. New rules go there, not here.

Load first: `ay-video-rules` (the rules), the current video's skill, `video-reference-study` (how to
pull a NEW reference), built-in `dataviz` (before any chart code), and the repo's `remotion` skills. Where the numbers come from and how they
are checked: `stats-data-sources`.
Paths are relative to `/mnt/project-files/`. This skill is the build order; the files it names hold the frames and data.


## Files in this skill (open them: they are part of the skill)

This skill's folder is the "Base directory" shown when it loads; `<skill>` below means that folder. Scripts are also kept in the shared folder (path given), copied there from the repo's `kit/` by the
`video-project-bootstrap` skill. Run the shared-folder copy (from kit); the skill's bundled copy in `scripts/` is
the fallback only when the shared-folder file is missing. The two copies are the same file (synced 13 Dec).

| File | What it is | Open it when |
|---|---|---|
| `<skill>/references/images/styles/<style>.jpg` | first sheet of each of the 33 Jxmy chart styles in step 1 | finding candidates to put through the four checks |
| `<skill>/references/images/good-sbs-8c0k.jpg` | a side-by-side ay liked (BLG vs KOI Elo bars next to Jxmy's wins bars) | before making yours: this is the bar |
| `<skill>/references/images/wrong-vs-right-ref-P1n.jpg` | draft 12's P1n "reference" was basketball gameplay (the folder's last frame, after the graph ended), and the right frame from the same folder | before picking any reference frame |
| `<skill>/references/images/graph-notes-12-5.jpg` | nine graphs ay flagged on psych 12.5 (11 Dec), each frame with ay's words: the rules in step 4b | before building any graph, and in step 7 |
| `<skill>/scripts/refsheet.py` | contact sheet of a reference frame folder with file names (live: `/mnt/project-files/skills/zips-11dec/tools/`) | step 1, to pick the frame where the graph is finished |
| `<skill>/scripts/sbs.py` | ours \| ref side-by-side from the pro's own frame file, with what the ref shows printed on it; refuses old side-by-sides and our own renders | step 7 |
| `<skill>/scripts/flash_scan.py, hold_check.py` | draft checkers (live: `psych-video/overnight-9dec/tools/`, `quality-bar/tools/`) | step 7 |

**Look at the pictures, not the notes.** Every frame you choose, build from or compare against is opened with Read in this thread. A text note about a reference is not the reference. Files opened go in the first reply.

## 1. Write down what the line must show (before looking at any reference)

- The exact script line(s) the graphic sits under, and the words that must trigger each change.
- The ONE point the viewer should get with the sound off. This picks the reference: it has to make the same kind of point (`video-reference-study`, section 1: read
  what is said over it, write its job, four checks, make the card). Same colours, sport or chart type is not enough.
- The data's shape, only to know where to look first:

| Data shape | Reference style to open first (`video-research/jxmy-graphs/style-sheets/<style>_p1.jpg`) |
|---|---|
| One big number or a count | `big-number`, `record-counter`, `unit-chart` |
| Two near-equal numbers, A vs B | `head-to-head`, `vbar-compare`, `poll-bars` (not a percentile meter) |
| A ranking of many players | `hbar-ranking`, `vbar-ranking`, `ranked-list-spotlight`, `player-lineup` |
| Where one player sits among all | `dot-plot`, `scatter` (beeswarm with faces) |
| Above/below an expectation | `diverging-bars` |
| Change over time | `line-chart`, `bump-chart`, `year-list-scroll`, `calendar-grid`, `timeline-list` |
| Several stats for one or a few players (or products) | `web-chart` (radar), `small-multiples`, `stat-table` |
| Price or spec against performance (gear) | `scatter` (one dot per product, the narrated one lit), `hbar-ranking` |
| A definition, method or model input | `text-explainer`, MachineLoLing definition cards (`video-research/machine-lol/`) |
| Elo, plus-minus, probability, luck | `video-research/chart-refs-2/TAGS.md` (j3m Elo towers, Thinking Basketball RAPM, 3Blue1Brown binomial) |
| Live win chance in a game / round | `video-research/win-chance-panel-refs/` (Valorant: round win probability by economy and man advantage uses the same panel) |
| A web page as proof (vlr.gg, Liquipedia) | `tools/real-page-capture/` (works on vlr.gg from the cloud; Liquipedia blocks it, capture on ay's PC) |
| A study, article or quote | `video-research/sources-quotes/STUDY.md` (section 5 below) |

- Every graph is in `video-research/jxmy-graphs/MANIFEST.csv` (style, video, time, frame folder), the words in `transcripts/` beside it. Open the strip of the row you pick.
- Run `python3 /mnt/project-files/skills/zips-11dec/tools/refsheet.py <that row's frames folder> /tmp/refsheet.jpg 1`
  (every frame: the shared copies keep one frame per 2 s; use 4 only on a full 0.5 s set), open the sheet, and pick the
  frame where the graph is FINISHED (folders start and end on gameplay or crowd shots). Open that frame on its own, full size
  (on a contact sheet its numbers can't be read), and write its file name, what is written on each axis and beside each dot or bar,
  and the parts that make its point: a with and without graph needs its second star, or nobody knows if the gap is big.
- Never use our own League or psych video as the reference (ay 6 Dec). Only a deliberate on-screen callback may.
- Before building new, check what exists: `psych-video/graph-lab/README.md` (rebuilds with their refs), the latest
  `ref-sidebyside-*` folders and `quality-bar/REF-REGISTRY.csv`. Reuse the best version ay hasn't rejected.
- Nothing makes the same point: pull a new one with `video-reference-study`, or say "nothing yet" and what kind of clip would help. Never the nearest look-alike. A graph with axes is never built on "nothing yet".
- **Before any code, the graph's row in the video's `GRAPHS.csv`** (columns: top of `quality-bar/tools/graph_check.py`): the name and the first
  and last value of each axis, the one point, whose face or logo, the reference frame. Can't fill it in? Then it isn't a graph yet.

## 2. Time it from the frames

Open the 0.25-0.5 s strips of the reference and write a timing table: element, start, duration, easing, stagger, hold,
camera move. Where they are: the shared folder keeps 0.5 s sets only for the graphs in
`video-research/graphs-0.5s-jxmy-machineloling/`; the 122 MANIFEST graphs keep one frame per 2 s there. The full
0.5 s sets of every Jxmy graph are on ay's PC in `Documents\jxmy-graphs\` (PC-FILES.md, same layout as
`video-research/jxmy-graphs/`): `device_list_dir` that graph's folder and `device_stage_files` its frames (Documents is
approved on day one), then copy them to `video-research/jxmy-graphs/<same path>` with an INDEX.md line. PC off: say so in
the reply and take [F] values from the 2 s frames only where they show the change. Tag numbers [F] frame / [W] written / [P] guess; a [P] never goes into the build.
Measured motion from Jxmy and MachineLoLing (`lol-second-goat/refs/ANIMATION.md`), use when your ref agrees:
- About 60% of graph time is still. One change, then hold while the voice explains it (median hold 3.5 s).
- Enter by a hard cut to the chart; build only the part being talked about.
- Camera climb through an empty axis about 600-700 px/s at 1080p, short ease in, near-hard stop on the outlier; zoom out
  after a reveal over 2.5-5 s, ease in-out. Fall down a list about 1.5 s per screen. Otherwise no drift.
- Highlight by dimming everyone else to about 25% over 0.5-1 s, then light the subject in its colour.
- Labels: tiny UPPERCASE NAME + value only on players being talked about; faces 30-40 px, one bigger face for the outlier.
- After a reveal the frame may be mostly empty; a bracket or short text pops on in the empty side.
From `lol-second-goat/refs/pro-craft-rules.md`: stagger overlapping moves 3-6 frames; never change the axis scale
mid-graph (fix it at the final maximum first); the same kind of change always moves the same way; one new thing at a time.

## 3. The data

- Numbers come from a named model or data file; write its path in your notes. Exact figures, no "about".
- Real data shapes only (never an invented example shape).
- **Both axes say what they measure and carry three or more values** (wins, games, places, %), or every bar and dot carries its own number.
  "Better year" with an arrow is not an axis (ay 1 Jan 2027: "It doesn't have any stats of how much worse the team got"). "Never leak" and "few words" are about the
  order before a reveal and about sentences; they never take the numbers off a graph.
- Fan sanity check: would a fan accept each value and each name on screen? If not, find out why (missing data, wrong method) before it goes on screen.
- Every number on screen means something to a viewer ("more than double anyone else"), not raw points.

## 4. Build in Remotion

- Every frame is a pure function of `useCurrentFrame()` with `interpolate()`; no CSS animation, `Math.random()` only seeded.
- Put this graphic's timings and data in its own props or data file; never edit shared drawing code for one graphic.
- Look (League standard): short title, no text under it; vary title styles between graphs; one accent colour on the
  narrated bar, line or number, other data one neutral step; tiers that must read without a key get clearly different
  colours (medal colours); Jxmy-style good/bad arrows; +N arrows between lines instead of text labels.
- Photos: HD stock/press photos from the right team and era, round, full circles (never cut off), sitting inside the
  plot; never covering data or labels. No empty circles: use an icon or text.
- Text: 28 px+ at 1080p, inside the safe area, nothing overlapping, cut off, crossed by a line or spilling out of a bar.
  No source lines, method lines or internal codes on screen. No error bars. At most three elements at once.
- A zooming graph's title belongs to the graph and moves with the camera.
- Render graphic clips at `--concurrency=1` (concurrency 2 left stale frames that flashed in 9.8).

## 4b. The viewer test (ay's psych 12.5 notes, 11 Dec 21:53; picture: `graph-notes-12-5.jpg`)

Each line below is a graph ay flagged. Check every new graph against all of them before it goes in.
- **Every graph earns its place.** It shows a difference the line is about. A graph that "doesn't really do anything"
  (a ranking that barely moved, said as "it didn't even improve much") is cut or asked about, not built.
- **Every number says what it counts.** A unit on screen or in the line: "5.4 flips per series", not "5.4". A split like
  64 / 36 needs its meaning in words ("blue side's chance to win") and, if it changes from game to game, moves to show it.
- **Quick line draws.** A line draws in about 1-2 s, then holds; never a 20 s crawl while the viewer "just watches it go
  up". Long builds only when the voice walks the line point by point.
- **Overlapping dots show their count.** When many values tie (players of one age), the dot carries the number inside
  (or becomes a stacked unit column), never a pile of empty circles.
- **Show the state the line describes, at that moment.** "T1 were 2-0 up" shows the 2-0 score and the chance AT 2-0
  (about 90-something %), after the pre-series chance, not the pre-series chance alone.
- **Pick the most dramatic true example** for a "flip" or "swing" graphic (a 39 % chance winning isn't impressive;
  a game won from far behind is).
- **Bars.** All stand on one line with one width, the first one at the axis. The one we talk about gets its colour and the player's
  face, never a wider bar. No dials, podiums or stacks of blocks (ay 1 Jan 2027).
- **Geometry check.** Lines and brackets sit centred on the values they join; a difference marker spans exactly the
  difference it's labelled with (R5n: the T1 bracket covered the whole gap and the "being Korean" line was off centre).
  Check every bracket and connector in a still at full size.
- **No decoration nobody asked for** (highlighted borders, glows, boxes on players). If ay didn't ask and the reference
  doesn't have it, it isn't there.
- **Jokes stay light.** A throwaway line (Baus's "fake objective Baron") gets no statistic on screen ("17 of 92").
- **Real comments keep their usernames.** Public YouTube or Reddit comments are shown with the account name and
  avatar as posted ("keep the realism"), never blurred or replaced with a grey circle.

## 5. Sources, studies and quotes (Jxmy method, `video-research/sources-quotes/STUDY.md`)

- The real page or PDF, never a retyped card. No sign-in boxes, cookie bars or menus at reading size (zoom past them).
- About 1 s on the title page, one quick eased scroll (1-1.5 s) to the line, hold, then highlight ONLY the words ay is
  saying, while ay says them (wipe about 0.5 s a row, or already on as it lands). Surrounding text stays visible, dimmed.
- Text big enough to read: 60-75 characters a line across nearly the full width. Soft vignette on the edges.
- ay says who did it in plain words; author and journal names are not read out.
- A study must match the claim exactly (ay 11 Dec T540: a training-VOLUME study doesn't back a line about training
  being looser and more fun). If it doesn't match, find another or drop the source and ask.
- A player quote is the interview clip with subtitles (name plate top left, like our other clips), or the real post
  as a card. Never gameplay under a quote. Fan comments are real, with their source kept.
- One highlight colour for the whole video.

## 6. Clock it to the voice

- Each change lands on the word that names it. Cue words are prefix matches ("six" hits "sixty"): pick a word that
  occurs once in the line and check the frame where it lands. Start an animation early by its own length so it lands
  on the word.
- The graph starts drawing as ay starts the line; never a title over an empty graph for more than ~3 s.
- Stats appear one at a time, top to bottom, on their words. Directional words move the graph ("climbs" = up).
- At the end: the animation finishes, then a short hold (about 0.7 s). Never cut it mid-animation; never run a long
  animation after ay has stopped talking.
- A graph held still 10 s or more gets states on the narrated words (dim the rest, light one).
- When a line is re-voiced, re-clock this graphic to the new take.

## 7. Prove it

1. Render stills at the reference's key times and stack them ours | ref with
   `python3 <skill>/scripts/sbs.py <our clip> <t> <ref frame file> <out.jpg> "<label>" "<what the ref shows>"`.
   The ref is always the pro's own frame file, never the right half of an older side-by-side (draft 12 did that and a
   gameplay frame went through as the P1n reference). Open the output with Read and check both halves match the label.
   Save under the draft's `ref-sidebyside-*` folder and add a row to `quality-bar/REF-REGISTRY.csv`.
2. First: does ours do the job on the card for our line? Then the concrete differences (parts missing, timing, type size). No scores.
3. Make a 0.5 s strip of our clip; check every tile for overlaps, cut-off text and empty states.
4. Run `python3 /mnt/project-files/psych-video/overnight-9dec/tools/flash_scan.py` (bundled `<skill>/scripts/` copy only if missing) on the clip and on the cuts either side of it, and watch it once at full speed.
5. `python3 -I /mnt/project-files/quality-bar/tools/graph_check.py <clip or draft> --graphs <video>/GRAPHS.csv --script <script.md> --out <dir>`: zero FAIL.
   Then open every page it writes, ours beside the reference, and tick its list and step 4b. It reads axes, numbers and bars; an ugly or
   dull graph, a wrong face and a wrong idea only you can see.
6. Repo: `uv run tools/qc.py --layout` for clipped text and the 28 px floor.
7. Hand-off note: clip path, reference (id, graph, time), side-by-side path, cue words, data file.

## Don't

- Don't use ChatGPT for data graphs (it plots with code and gives one flat image that can't animate); it may make icons
  or backgrounds (`psych-video/chatgpt-graph-test/VERDICT.md`).
- Don't change a graph ay liked, or add rows or players ay didn't ask for. A label fix changes only the label.
- Don't show the same fact twice, reuse a graphic, or leak a ranking before its reveal. No Riot or Valorant logos.
