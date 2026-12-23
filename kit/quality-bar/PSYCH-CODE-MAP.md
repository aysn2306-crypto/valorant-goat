# Psych video: which code draws which graph

The build that runs is `quality-bar/psych-build/` in the project's shared folder (private: photos and logos; it comes from the
handoff pack's `next-refs-delta-13*` zips). Read its `RUN.md`, open its `GALLERY.jpg`, then take the machinery you
need (timing, camera, labels), not the scenes (RECIPE.md step 0). Entry `src/indexP9.ts`, registry `src/RootP9.tsx`, shared look in `src/g3/jx.tsx` and `src/g3/lk.tsx`.
Each component's header comment names the reference frames it copies and its data: open those frames too.

| The line needs | Component (`src/g3/` unless noted) | Composition to look at |
|---|---|---|
| One match minute by minute, with notes on the line | G10.tsx WinLine | G10-P1n-winline |
| Gains and losses from a zero line, faces on the bars | G10.tsx WpaBars | G10-P2n-wpa-bars |
| Two players, stat by stat, ticks for the winner | G97.tsx (lane board), G10.tsx Board | G97-LN1-lane-board |
| Few out of many | G124.tsx UnitZeroTwo | G124-m54n-unit-742 |
| Two or three samples side by side in unit grids | G912.tsx ChovyThree | in RootP9.tsx, G912 |
| Everyone on one number line, then luck taken out | G912b.tsx ClutchShrink, G92.tsx AllPlayers | G912-CL1-clutch-shrink, G92-8d-all-players |
| A swarm of players with one lit | P9.tsx | P9-C6-worlds-swarm |
| A long ranked list the camera runs down | src/g/ClutchList.tsx | L18-clutch-list-c1 |
| Tall pill bars with the face on top | G911.tsx LaneDamage, FirstTimers.tsx | G911-LP1-lane-damage |
| A scatter with one player named | G98.tsx (mid ages) | G98-C6-mid-ages |
| Old version against new version of a player | G99.tsx (two Chovys) | G99-TC-two-chovys |
| A study page with the spoken line highlighted | G10.tsx Study, D7.tsx PageHighlight | G10-PSY-study |
| Real comments piling up | G11.tsx ChovyComments | G11-O4-comments |
| A simple drawing of an experiment | G98.tsx (golf) | G98-17b-golf |
| A mystery player, then the reveal | G92.tsx IntroBoard | G92-O-intro-board |
| Champion or agent picks being used up | src/g2/FearlessGrid.tsx, src/g2/DraftBoard.tsx | L49g-fearless-grid |

Render stills with the build's `gallery.mjs` (`ENTRY=src/indexP9.ts node gallery.mjs <composition>:<frame>`). It prints ERR and
the reason for a still it can't draw; a scene that plays match footage needs the new video's own clip.
