# The recipe: how the League GOAT video reached its bar, as steps for any new video

Written 14 Dec 2026 from the files that made the League video (opened, not remembered): `lol-second-goat/LOCKED-VISUALS.md`
(about 100 dated decisions from ay over 26 drafts), `lol-second-goat/refs/ANIMATION.md`, `lol-second-goat/refs/pro-craft-rules.md`,
`lol-second-goat/footage/FOOTAGE-MAP.md`, `quality-bar/QA-GATE.md`, `quality-bar/LEAGUE-VS-DRAFT9.md`, the League final's frames
(one every 4 s; in a new project at `quality-bar/floor/`, from the private recipe pack), and the League Remotion code.

The League video was not good at draft 1. It got there through 26 drafts, and every note ay gave became a rule. This recipe puts
those rules before draft 1, so a new video starts where League ended, not where it started.

**League is the quality bar, never the template (ay 23 Dec).** Every video gets its own look, its own graphics and its own lines. Until
23 Dec this file said to copy League's components and swap the data. Valorant draft 2 did that: ten of its graphics were League's with new
names, and it still passed every check.

## 0. Take the machinery from the builds that run, never the scenes

- Both past videos' Remotion projects are in the shared folder, ready to run: `quality-bar/league-build/` and
  `quality-bar/psych-build/` (private zips delta-12 and delta-13 of the handoff pack). Open `GALLERY.jpg` in each first: that is
  the level draft 1 has to match. Then follow `RUN.md`: copy the build to the container's disk, `npm ci`, draw a few stills.
- **Take:** voice cue timing, camera moves, easing, photo rings, label fitting, footage and sound handling, render settings.
  `LEAGUE-CODE-MAP.md` and `PSYCH-CODE-MAP.md` say which file holds what.
- **Never take:** a whole scene, its title, its layout, the order of the chapters or a line of the script. If a viewer of the last video would
  say "I've seen this one", it is a copy. A graph type can come back (a line chart is a line chart) when it is built from a new pro reference.
- **List what is used up before the beat sheet.** Open each `GALLERY.jpg` and the past scripts and write down every set piece the channel has
  shown: quote bubbles, the parts cards, trophy value bars, one trophy split five ways, the trophy cabinet climb, roll the dice, the
  pyramid, what it takes. None of them goes in the new beat sheet unless ay asks for it or it is a deliberate callback.
- The code alone is not enough. A bare checkout of the League branch does not compile (its voice timing, faces and logos were
  never public); found 21 Dec by running it. If the builds are missing, get the delta-12 and delta-13 zips from the pack.
- **Give the video its own look:** ground, type, colours and one signature shot that belongs to this subject, from pro references. Make one
  10 s sample, hold it beside the references, send it to ay and carry on with the rest. The League look (near-black ground, teal and gold, condensed titles) stays League's.
- Draw with the reference frame open (step 2), never "in the League style" from memory.
- Why this comes first: Valorant draft 1 (14 Dec) had the references and the rules but built its graphs from nothing. It came out
  at 2% of frames with footage or photos (League final 12%, psych final 35%) and a median frame use of 0.054 (League 0.116, psych
  0.224), with no player faces and 4 to 7 second near-empty screens.

## 1. Plan: a beat sheet where every line has a picture

One table, one row per script line: line id, words, what is on screen, the reference frame it copies (path), the source of the
picture (clip file and in/out, photo file, data file). No row may say "text card" unless ay asked for one. Fill it before building.

What sits under each kind of line (League final, measured):
| Line is about | On screen |
|---|---|
| A real event (a final, a trophy lift, a famous play) | that event's footage, uncut with casters, 2-3 s lead-in before the action (`gameplay-clip-editing`) |
| A player's mood, career, legacy | B-roll of that player: walking out, at the desk, lifting the cup, from the right era |
| A section opening (skill, trophies, big games, team impact) | word card over blurred footage, then about 10 s of clips that show the idea, cut on the words, then the first graph |
| A number, a method, a ranking | a graph copied from a named pro reference frame, with round player photos on it |
| A fan opinion or a quote | the real quote (page capture or interview clip), the line highlighted |

The League final was a graph channel, but about 12% of its frames are filled edge to edge with footage, photos or pages, and
almost every graph carries faces. The intro, every section opener and every named event had footage.

## 2. References first: no reference image, no build

1. For each graph row, pick the reference by its job: it makes the same kind of point where it was used as our line does here (`video-reference-study`, section 1):
   `video-research/jxmy-graphs/00-ALL-STYLES.jpg`, `graphs-0.5s-jxmy-machineloling/`, `chart-refs-2/`, `machineloling-frames/`.
2. Open the finished frame with Read, make its card, build with it open. No reference passes: the row says "nothing yet", never the nearest look-alike.
3. Save ours | ref with `sbs.py`, register it in `quality-bar/REF-REGISTRY.csv`, open the side-by-side, list the differences.
4. Vary the shapes, inside the video and against the last ones. League used, so these are taken: spider diagrams side by side, a tug-of-war split bar (Elo), the trophy cabinet climb with a camera,
   a hemicycle of seats, the Monte Carlo article page, a dice graph with live % bars, a clutch scatter walked bottom, middle, top,
   a medal-colour longevity timeline, a diverging "where the lead comes from" bar, the photo pyramid. Valorant draft 1 was mostly plain
   bars and text cards on a flat ground.

## 3. Motion: one change, then hold (ANIMATION.md)

- Jxmy graph time is 64% still. One change, then hold while the voice explains. Each move about 1 s, eased, at most two stages.
- The camera moves: climb up an axis to the leader, cut in on outliers then ease out, fall down a ranked wall to one bar. The title
  moves with the camera.
- Elements appear on the word that names them. Walks light 3-4 players and the voice names about 2, earlier groups dim to 40%.
- One set piece per chapter at its key reveal (League: the Faker trophy cabinet climb with the music cut and the boss track, the most
  liked moment). Hero balance rule in `rules/ay-video-rules.md`.

## 4. Fill the frame, readable on a phone

- Never a title over an empty graph while ay talks (over 3 s is a FAIL). Never a near-empty frame.
- The graph fills the frame. Labels 28 px or more at 1080p, inside the chart, never overlapping.
- No source lines, method lines or codes on screen (they go in the description).
- Player names always come with their photo: a name alone can read as a placeholder (Valorant draft 1: "something" is a real
  Paper Rex player, but in a text chip it looks unfinished).
- Photos: sharp press or stock photos from the right team and era, never frames from match video (`rules/VIDEO.md` real people rule).

## 5. Sound

- GPT's listening study picks the music from ay's Epidemic Sound account (ay 13 and 22 Dec, no by-ear options for ay) and ay can veto it in the draft; songs change
  only at chapter turns; one or two full drops in the whole video (`rules/stats-video-sound.md`).
- Voice 13-21 dB over the bed; no music under any clip; casters about +2 LU over ay's voice. `stats-video-sound`.

## 6. The gate before ay sees anything (all of it, every draft)

1. `python3 -I quality-bar/tools/bar_check.py <render> --out <dir> --floor-frames <league bar frames>`: zero FAIL. It catches what
   made Valorant draft 1 read as a slideshow (near-empty screens, a small block on a big empty ground, no footage or photos,
   placeholders, a blank ending) and writes the draft next to the League final on one sheet. Look at the sheet.
2. `quality-bar/tools/qa_gate.py` with the timeline: zero FAIL, a reason beside every WARN (`quality-bar/QA-GATE.md`).
3. `python3 -I quality-bar/tools/graph_check.py <render> --graphs <video>/GRAPHS.csv --script <script.md> --out <dir>`: zero FAIL, every page opened. Plus a
   side-by-side in `REF-REGISTRY.csv` for every graph in the draft.
4. Clock proof for every named play (`gameplay-clip-editing`).
5. The pre-delivery checklist in `ay-video-rules`, written into the draft's report.
6. Floor check: the draft's sheet next to the channel's last published video; nothing may look worse.
7. `python3 -I quality-bar/tools/cheap_look.py <render> --out <dir> --past quality-bar/titles/*.json`: zero FAIL. It finds what `bar_check.py`
   can't: a graphic title an earlier video used, a graphic cut while it is still moving, plus clip cuts to listen to. Then tick the list it
   prints, by eye. It gives Valorant draft 2 seven FAILs, the League final none, and the clutch video one (it used League's "Clutch or luck" title again).
8. Sameness check by eye: the draft and the last two videos side by side. No shared set piece, layout or line. The tool only reads titles.
9. After a video is published: `cheap_look.py <final> --out <dir> --save-titles quality-bar/titles/<video>.json`, and add the file by PR.

A draft that fails any of these does not go to ay. Fix and re-run first.

## 7. After ay's notes

Every note goes into the video's ledger in ay's words the same day, and every "never / always / don't" goes into the video's
`LOCKED-VISUALS.md` with the date. Only flagged scenes change; the rest are locked and frame-diffed (`ay-draft-fix-gate`).
League's `LOCKED-VISUALS.md` is worth reading in full before draft 1 of any video: most rows apply to every video.
