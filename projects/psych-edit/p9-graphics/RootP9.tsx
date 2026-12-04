// Plan 9 graphs only (draft-v9). Own root so it bundles without the older graphs' local data files.
import React from "react";
import { Composition, staticFile } from "remotion";
import { loadFont } from "@remotion/fonts";
import { LaneSlope, P9_5N_DUR, SurpriseSlope, P9_D3N_DUR, RegionBars, P9_R3_DUR, TeamsWorlds, P9_R5_DUR, LatePicks, P9_H2_DUR, FearlessLength, P9_F2_DUR, SeriesBoard, P9_19NS_DUR, MidsGap, P9_8N_DUR, UnderdogBehind, P9_U2_DUR, ModelMaths, P9_38_DUR, DeciderBoard, P9_F2N_DUR, ScalingDeciders, P9_F3N_DUR, RoamingMid, P9_T2_DUR, Game4Board, P9_18N3_DUR, AboveExpectedP9, P9_8D_DUR, LaneModelBoard, P9_4N_DUR, SurpriseDef, P9_D2N_DUR, BlindableDef, P9_H1_DUR, WorldsSwarm, P9_C6_DUR, WorldsSwarm369, P9_C6B_DUR, MinuteModel, P9_C2N_DUR, SwingGalio, P9_C2O_DUR, SwingBin, P9_C3N_DUR, LanesLost, P9_3N_DUR, EloRegions, P9_R2_DUR, AheadBig, P9_39_DUR, TeamFirst, P9_M2_DUR } from "./g3/P9";
loadFont({ family: "Oswald", url: staticFile("fonts/Oswald.ttf"), weight: "200 700" });
loadFont({ family: "Inter", url: staticFile("fonts/Inter-Variable.ttf"), weight: "100 900" });
import { ClutchListC1, C1_DUR } from "./g/ClutchList";
import { FearlessGrid, L49G_DUR } from "./g2/FearlessGrid";
import { RatonesStrip, L35_40_DUR6 } from "./g3/D6";
import { ChovyCompare, L02_DUR } from "./g3/ChovyCompare";
import { IntroBoard, G92_INTRO_DUR, ChovyVsMid, G92_2_DUR, FinalCs, G92_2B_DUR, AllPlayers, G92_8D_DUR, UnderdogCounts, G92_U1_DUR, OneInFive, G92_U2_DUR, SurpriseDots, G92_D3_DUR, ComfortXY, G92_H2_DUR, PickCards, G92_H3_DUR, SelfishTest, G92_M2_DUR, ZeroTwo, G92_02_DUR, RatonesEver, G92_38B_DUR, RegionsHome, G92_R4_DUR, RatonesRun, G92_LR_DUR, Verdict, G92_V0_DUR } from "./g3/G92";
import { LaneModelLab, LAB_4N_DUR, SurpriseDefLab, LAB_D2N_DUR, BlindableLab, LAB_H1_DUR, MidsGapLab, LAB_8N_DUR, ThreeSixNineLab, LAB_C6B_DUR, ModelMathsLab, LAB_38_DUR, PenaltyCiteLab, LAB_29_DUR, ChangedLab, LAB_21N_DUR, RegretLab, LAB_53W_DUR, DecidersLab, LAB_F2_DUR, WorldsRankLab, LAB_R6A_DUR, Game4Lab, LAB_18N3_DUR, SeriesLab, LAB_19N_DUR, ScalingLab, LAB_F3_DUR } from "./g3/LAB";
// legacy clips (C1 list, fearless grid, Los Ratones strip): their fonts, minus Caveat (no file here, unused by them)
loadFont({ family: "Bebas Neue", url: staticFile("fonts/BebasNeue-Regular.ttf") });
loadFont({ family: "Barlow Condensed SBI", url: staticFile("fonts/BarlowCondensed-SBI.ttf") });
loadFont({ family: "Barlow Condensed", url: staticFile("fonts/BarlowCondensed-Bold.ttf"), weight: "700" });
loadFont({ family: "Archivo Black", url: staticFile("fonts/ArchivoBlack.ttf") });
loadFont({ family: "Playfair Display", url: staticFile("fonts/PlayfairDisplay.ttf"), weight: "400 900" });
const LIST: [string, React.FC<{ sub?: boolean }>, number][] = [
  ["P9-5n-lane-slope", LaneSlope, P9_5N_DUR], ["P9-D3n-surprise-slope", SurpriseSlope, P9_D3N_DUR], ["P9-R3-regions", RegionBars, P9_R3_DUR],
  ["P9-R5-t1-geng-worlds", TeamsWorlds, P9_R5_DUR], ["P9-H2-late-picks", LatePicks, P9_H2_DUR], ["P9-F2-fearless-length", FearlessLength, P9_F2_DUR],
  ["P9-19n-series-board", SeriesBoard, P9_19NS_DUR], ["P9-8n-mids-gap", MidsGap, P9_8N_DUR], ["P9-U2-underdog-behind", UnderdogBehind, P9_U2_DUR], ["P9-38-model-maths", ModelMaths, P9_38_DUR], ["P9-F2n-deciders", DeciderBoard, P9_F2N_DUR], ["P9-F3n-scaling", ScalingDeciders, P9_F3N_DUR], ["P9-T2-roaming-mid", RoamingMid, P9_T2_DUR], ["P9-18n3-game4-board", Game4Board, P9_18N3_DUR], ["P9-8d-above-expected-line", AboveExpectedP9, P9_8D_DUR], ["P9-4n-lane-model", LaneModelBoard, P9_4N_DUR], ["P9-D2n-surprise-def", SurpriseDef, P9_D2N_DUR], ["P9-H1-blindable-def", BlindableDef, P9_H1_DUR], ["P9-C6-worlds-swarm", WorldsSwarm, P9_C6_DUR], ["P9-C6b-worlds-swarm-369", WorldsSwarm369, P9_C6B_DUR], ["P9-C2n-minute-model", MinuteModel, P9_C2N_DUR], ["P9-C2o-swing-galio", SwingGalio, P9_C2O_DUR], ["P9-C3n-swing-bin", SwingBin, P9_C3N_DUR], ["P9-3n-lanes-lost", LanesLost, P9_3N_DUR], ["P9-R2-elo-regions", EloRegions, P9_R2_DUR], ["P9-39-ahead-big", AheadBig, P9_39_DUR], ["P9-M2-team-first", TeamFirst, P9_M2_DUR],
  ["L18-clutch-list-c1", ClutchListC1, C1_DUR], ["L49g-fearless-grid", FearlessGrid, L49G_DUR], ["L35-40-los-ratones", RatonesStrip, L35_40_DUR6], ["L02-chovy-cs-compare", ChovyCompare, L02_DUR],
  ["G92-O-intro-board", IntroBoard, G92_INTRO_DUR], ["G92-2-chovy-vs-mid", ChovyVsMid, G92_2_DUR], ["G92-2b-final-cs", FinalCs, G92_2B_DUR], ["G92-8d-all-players", AllPlayers, G92_8D_DUR], ["G92-V0n-verdict", Verdict, G92_V0_DUR],
  ["G92-U1-underdog-counts", UnderdogCounts, G92_U1_DUR], ["G92-U2-one-in-five", OneInFive, G92_U2_DUR], ["G92-D3n-surprise-dots", SurpriseDots, G92_D3_DUR], ["G92-H2-comfort-xy", ComfortXY, G92_H2_DUR], ["G92-H3-pick-cards", PickCards, G92_H3_DUR], ["G92-M2-selfish", SelfishTest, G92_M2_DUR], ["G92-m54n-zero-two", ZeroTwo, G92_02_DUR], ["G92-38b-ratones-ever", RatonesEver, G92_38B_DUR], ["G92-R4-regions-home", RegionsHome, G92_R4_DUR], ["G92-35-ratones-run", RatonesRun, G92_LR_DUR],
  ["LAB-4n-lane-model", LaneModelLab, LAB_4N_DUR], ["LAB-D2n-surprise-def", SurpriseDefLab, LAB_D2N_DUR], ["LAB-H1-blindable", BlindableLab, LAB_H1_DUR], ["LAB-8n-mids-gap", MidsGapLab, LAB_8N_DUR], ["LAB-C6b-369-vs-bin", ThreeSixNineLab, LAB_C6B_DUR], ["LAB-38-model-maths", ModelMathsLab, LAB_38_DUR], ["LAB-29-penalty-cite", PenaltyCiteLab, LAB_29_DUR], ["LAB-21n-changed", ChangedLab, LAB_21N_DUR], ["LAB-53w-regret", RegretLab, LAB_53W_DUR], ["LAB-F2-deciders", DecidersLab, LAB_F2_DUR], ["LAB-R6a-worlds-rank", WorldsRankLab, LAB_R6A_DUR], ["LAB-18n3-game4", Game4Lab, LAB_18N3_DUR], ["LAB-19n-final", SeriesLab, LAB_19N_DUR], ["LAB-F3-scaling", ScalingLab, LAB_F3_DUR],
];
export const RootP9: React.FC = () => (
  <>{LIST.map(([id, C, d]) => <Composition key={id} id={id} component={C} durationInFrames={d} fps={30} width={1920} height={1080} defaultProps={{ sub: true }} />)}</>
);
