# Graph lab (overnight 3 Dec 2026)

ay asked (3 Dec, before sleeping) for the graphs to be pushed to a much higher level overnight: check the flow frame by
frame, try graph types we have never built, and compare everything with the Jxmy references. This folder holds that
work. The draft files are untouched: the draft thread decides what goes in.

Code: `src/g3/LAB.tsx` on branch `claude/project-thread-792tw8`, compositions `LAB-*` in `src/Root.tsx`. Every clip is
clocked with `voClock9` (vo_p9.json, re-clocked to the audited lines at commit bf70915 on 3 Dec), so it drops into the same
slot as the graph it replaces.

## Folders
- `before/` strips of every draft 9 graph (a tile every 0.5 s), cut from "Psych draft 9 - half size.mp4" using timeline-9.json.
- `after/` strips of the lab versions (same layout).
- `sbs/` ours | reference, one still each.
- `clips/` the lab versions, half size, no captions (`*-clean.mp4`).

## The six rebuilds

| Line | Replaces | New shape | Reference (frames opened) | Data |
|---|---|---|---|---|
| 4n | P9 lane model text card | GOLD alone, then the inputs slam into a word block that feeds CHANCE TO WIN; hard cut to 2,843 dots that sweep gold to 73% | kkp terms 01:40; secretbase unit grid 14:22 | c10_lane_wp_full.json |
| D2n | P9 surprise pick text card | empty pick slot "?", six league chips with 0 GAMES, a 60 day strip, cut to a 1,824 count up | MachineLoLing 01m08 definition card; Jxmy l38 g04 count up | c12 item 4 |
| H1 | P9 definition board | 27 bot laners as a portrait histogram by matchup spread, BLINDABLE and HIGH SPREAD zones lit on their words | MachineLoLing 13m40-13m50 portrait histogram | c14_graph_bot_champion_spread.csv |
| 8n | P9 bars (16 s with an empty plot) | ten red L tiles, then the 15 mids as a lineup (names lit as said), then faces fly into diverging bars, 1.6x on "half" | Jxmy Rlyp8PLqFS0 g07 diverging bars; GPH4nK5sQ-8 g02 lineup | c7b csv |
| H2 | P9 dot plot with error bars on a gradient | two ladders: raw numbers (the new pick sits at −2.1%, COMFORT WINS?) and same player, same month (climbs to +2.9%, then +7.8% since fearless, NEW WINS) | Jxmy GPH4nK5sQ-8 g13 ceiling vs floor ladders | c19 grid, same numbers as P9 |
| M2 | P9 pill bars (the 8th pill graph) | record counter: Gen.G logo, 168 - 39 and 81.2% type in, then Elo's 147 - 60 and 71.0% under it | Jxmy 4lbvnNVGd-I g06 record counter | PLAN9-DATA.md line 135 (207 games; W-L derived from the two %) |

The M2 clip starts at "In the games" (frame `LAB_M2_START` of the line); the first half of M2 stays on Chovy footage as in draft 9.
The editor's 9.1 timing fixes hold in the lab versions: 8n lineup on "mid"; H1's labels land after "know".

## Flags for the draft thread and the models thread
- 4n: the full lane model calls 73.2% of games, gold alone 72.7%. It is better on log loss, not on accuracy, so a line that implies the inputs add a lot is weak.
- D2n/D3n: +3.9% exists only in the 60 day window (30 days: −1.1, 90 days: +0.2).
- Keria's Blitzcrank (LCK 2026 playoffs) is not in the surprise pick list.
- 8n: Chovy's ten lost series include pre Gen.G teams, so the title is neutral; the script says "Gen.G lost". c7b real_sd = 0.0 (the spread between players is all luck).
- H2: the voice says "about three percent"; c12 gives 2.4 (high spread) and 3.0 (blind safe); the graph uses c19's +2.9.

## Not rebuilt, and why
- R3 and R4: ay asked for region logos (draft 8 note, 12:48). The LCK, LPL, LEC and LCS logos are Riot league marks, which the Riot rule keeps off screen, so this is ay's call (question in the morning post). R4's dotted line is already gone.
- O3: the counter is built to sit over footage; in draft 9 it played on a plain ground and was clocked to the old voice, so it showed 7 s of nothing. Fix in the edit: put it over footage and start the count on "went".
- Other pill graphs (T2, U2, F3, 3n, R2, 39): still pills; M2 is the first one moved to a new shape.

## Critic round 1 (fresh agent, list only) and what changed
- Fixed: H2's climb now starts on "won" and lands on "three percent" (it was 4 s early); LOW-PLAYED HIGH SPREAD lands on "spread". M2 types with no caret (it read as a slash). D2n: 1,824 is gold, the label white with more gap; NOBODY and NOT ONE GAME gold, 0 GAMES grey (no red); WORLDS chip smaller. 8n: the L tiles are grey (one accent). 4n: CHANCE TO WIN holds 12 frames longer before the cut.
- Left as is, with the reason: H1's green and orange zones (two categories, not a data accent); 8n Yagao's positive bar is the longest on screen (that is the data; clamping it would distort it); 8n Faker lights about 1 s early on the scratch clock (word times are spread evenly, so ay's real take will move it anyway); M2's block slides up when the second row arrives (copied from the reference); 0 to 3 s of M2 and 8n hold a logo or face and a title only.
- Missing photos in 8n: Jojopyun, Humanoid, Creme and Yagao show initials.

## Batch 2 and 3 (3 Dec, after the coordinator asked for every graph)

| Line | Clip | Replaces | New shape | Reference (frames opened) |
|---|---|---|---|---|
| U2 | LAB-U2-one-in-five | P9 empty 13 s | split bar AHEAD 7,254 / BEHIND 10,333 games, then 1 IN 5 with a big games row and a normal games row | Jxmy l38FEWdJnhg g04 big number |
| C6b | LAB-C6b-369-vs-bin | P9 swarm, 10 s empty | ten month grids (no pro games April to September), then a 369 vs Bin head to head at Worlds | Jxmy 4lbvnNVGd-I g07 calendar grid; GPH4nK5sQ-8 g01 head to head |
| 38 | LAB-38-model-maths | P9, 9.8 s empty | dots flow into THE LANE MODEL, chips light on their words and turn into points, then the S-curve | MachineLoLing 01m08 definition card; Jxmy E-F0qcmdWRA g05 |
| O3 | LAB-O3-games-wall | L03 counter, 7.2 s empty | CLUTCH? CHOKER?, then a wall of 24,455 cells fills as the count runs | Jxmy l38FEWdJnhg g04 big number count up (the picture splits into a wall of tiles) |
| 29 | LAB-29-penalty-cite | L29, 6.2 s empty | drawn goal, THE PENALTY SHOOTOUT, Jordet's paper slides up | Jxmy style sheet court-diagram_p1 (WyYOm44eQyI g08); the paper keeps the draft's E-F0qcmdWRA x02 citation push |
| 21n | LAB-21n-changed | missing in 9.1 | CHANGED TOO MUCH?, LCK vs Worlds/MSI columns, mids' gold bars, Chovy's line 2022-26 | Jxmy Rlyp8PLqFS0 g07 diverging bars with faces; WyYOm44eQyI g06 line by year |
| 53w | LAB-53w-regret | missing in 9.1 | WHY GO COMFORT?, two investors (STAYED / SWITCHED), then COMFORT PICK / NEW PICK | Jxmy GPH4nK5sQ-8 g13 two sides |

Not built: O2 comment cards (no real comments with sources are collected; none are invented).

## Batch 4: the empty openings (QA-REPORT T4)

| Line | Clip | Before | Now | Reference (frames opened) |
|---|---|---|---|---|
| F2 | LAB-F2-deciders | a table, 3.5 s empty then one row for 20 s | THE MYTH ABOUT DECIDING GAMES with SAFER / LONGER / BARELY KNOW written on their words, TRUE SINCE FEARLESS; ten silhouettes per game (3.0 lit in game 5, 1.8 in game 1); three bar pairs game 1 vs game 5 | NKrTSqZXOI8 g02 text explainer; Rlyp8PLqFS0 g08 silhouettes |
| 8c | LAB-8c-every-series | 5.2 s empty, green/red squares with scores (84 text blocks) | A CHOKER? by his face; 75 cells pop in full, drain to their Elo chance, then wins stay lit and losses grey out; 50.7 expected, 50 won (gold) | E-F0qcmdWRA g08 unit chart greyout |
| U1 | LAB-U1-underdog-dots | 5 s title alone, typed rows | DO UNDERDOGS PLAY BETTER WITH NOTHING TO LOSE?, then a 30-50% dot plot: the underdog dot slides from the flat line to its value, Elo's ring lands on it | eatF7QHwga4 g09 dot plot build |
| R6a | LAB-R6a-worlds-rank | 5.5 s empty grid (draft 6 clock) | T1 and Gen.G big at frame 0, rows sweep in on "ranked", logos on their words, flip to placings on "still" | eatF7QHwga4 g14 bump chart |
| 18n3 | LAB-18n3-game4 | portraits and title for 4.5 s | the same board plus four game chips (GAME 4 lit on "four"); first row label on "fifteen" | GPH4nK5sQ-8 g01 head to head |
| 19n | LAB-19n-final | portraits and title for 4.5 s | same, all four games light on "whole final" | GPH4nK5sQ-8 g01 |
| F3 | LAB-F3-scaling | pill bars, 4 s empty axes, source line on screen | SCALING CHAMPIONS over a late-rising curve, IN A DECIDER?; OTHER GAMES +1.6 down to DECIDERS −3.5, −5 bracket; the Mundo card (Zeus, last pick, game 5 MSI final 2026, Hanwha won as the underdog) | eatF7QHwga4 g07; Rlyp8PLqFS0 g06 photo card |

Data for batch 4: c18_deciders.json (F2 and F3, fearless best of fives 85 series; scaling +1.6 / −5.1), c18_examples_late_scaler_won_decider.csv (Mundo row 2026-07-12), chovy_series.json (8c), c4_underdogs.json (U1), c18_final_chovy_knight_by_game.csv (game winners).
Measured differences from the refs: R6a keeps filled row bands where g14 uses thin lines and round faces; F2's silhouettes are plain shapes, g08 uses real player cut-outs; U1 has 3 rows where g09 has 30 teams.

## Corrections
- BLG did win Worlds 2026: the line is right and PLAN9-DATA section 15 is wrong (the editor checked).
- Draft 9.1 already removed the source lines on T2, 19n, F1 and F3, and C2n has its own minute-model graphic (the editor, 3 Dec).
