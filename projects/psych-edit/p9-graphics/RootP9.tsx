// Plan 9 graphs only (draft-v9). Own root so it bundles without the older graphs' local data files.
import React from "react";
import { Composition, staticFile } from "remotion";
import { loadFont } from "@remotion/fonts";
import { LaneSlope, P9_5N_DUR, SurpriseSlope, P9_D3N_DUR, RegionBars, P9_R3_DUR, TeamsWorlds, P9_R5_DUR, LatePicks, P9_H2_DUR, FearlessLength, P9_F2_DUR, CsShare, P9_19N_DUR, RoamingMid, P9_T2_DUR, Game4Board, P9_18N3_DUR, AboveExpectedP9, P9_8D_DUR, LaneModelBoard, P9_4N_DUR, SurpriseDef, P9_D2N_DUR, BlindableDef, P9_H1_DUR, WorldsSwarm, P9_C6_DUR } from "./g3/P9";
loadFont({ family: "Oswald", url: staticFile("fonts/Oswald.ttf"), weight: "200 700" });
loadFont({ family: "Inter", url: staticFile("fonts/Inter-Variable.ttf"), weight: "100 900" });
const LIST: [string, React.FC<{ sub?: boolean }>, number][] = [
  ["P9-5n-lane-slope", LaneSlope, P9_5N_DUR], ["P9-D3n-surprise-slope", SurpriseSlope, P9_D3N_DUR], ["P9-R3-regions", RegionBars, P9_R3_DUR],
  ["P9-R5-t1-geng-worlds", TeamsWorlds, P9_R5_DUR], ["P9-H2-late-picks", LatePicks, P9_H2_DUR], ["P9-F2-fearless-length", FearlessLength, P9_F2_DUR],
  ["P9-19n-cs-share", CsShare, P9_19N_DUR], ["P9-T2-roaming-mid", RoamingMid, P9_T2_DUR], ["P9-18n3-game4-board", Game4Board, P9_18N3_DUR], ["P9-8d-above-expected-line", AboveExpectedP9, P9_8D_DUR], ["P9-4n-lane-model", LaneModelBoard, P9_4N_DUR], ["P9-D2n-surprise-def", SurpriseDef, P9_D2N_DUR], ["P9-H1-blindable-def", BlindableDef, P9_H1_DUR], ["P9-C6-worlds-swarm", WorldsSwarm, P9_C6_DUR],
];
export const RootP9: React.FC = () => (
  <>{LIST.map(([id, C, d]) => <Composition key={id} id={id} component={C} durationInFrames={d} fps={30} width={1920} height={1080} defaultProps={{ sub: true }} />)}</>
);
