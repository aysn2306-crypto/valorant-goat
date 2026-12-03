// Psych video, graphics v1 (30 Nov 2026). One composition per data graphic, named by script line (DRAFT-2.md).
// Props: sub=false hides the scratch subtitle and placeholder tag (used for the side-by-side stills).
import React from "react";
import { Composition } from "remotion";
import { loadFonts } from "./theme";
import { BigNumber, G1_DUR } from "./g/BigNumber";
import { ClutchList, G2_DUR } from "./g/ClutchList";
import { PercentStack, G3_DUR } from "./g/PercentStack";
import { CountIn, G4A_DUR } from "./g/CountIn";
import { Diverging, G4B_DUR } from "./g/Diverging";
import { RecordCounter, G5_DUR } from "./g/RecordCounter";
import { NumberSlam, G6_DUR } from "./g/NumberSlam";
import { LedBox, G7_DUR } from "./g/LedBox";
import { UnitGrid, G8_DUR } from "./g/UnitGrid";
import { Banner, G9_DUR } from "./g/Banner";
// graphics v2 (1 Dec 2026): MachineLoLing-style draft boards and champion stats
import { LastPickSlot, L49B_DUR } from "./g2/LastPickSlot";
import { GameFiveDrafts, L49EF_DUR } from "./g2/GameFiveDrafts";
import { FearlessGrid, L49G_DUR } from "./g2/FearlessGrid";
import { KeriaPool, L49H_DUR } from "./g2/KeriaPool";
import { LastPickMosaic, L49C_DUR } from "./g2/LastPickMosaic";
import { ComfortVsNew, L49D_DUR } from "./g2/ComfortVsNew";
import { PushOrWalk, L16_DUR } from "./g2/PushOrWalk";
import { StreakStrip, L58_DUR } from "./g2/StreakStrip";

// graphics v3 (1 Dec 2026, draft 3): the League video's look
import { LaneModelLab, LAB_4N_DUR, SurpriseDefLab, LAB_D2N_DUR, BlindableLab, LAB_H1_DUR, MidsGapLab, LAB_8N_DUR, LatePicksLab, LAB_H2_DUR, TeamFirstLab, LAB_M2_DUR, UnderdogBehindLab, LAB_U2_DUR, ThreeSixNineLab, LAB_C6B_DUR, ModelMathsLab, LAB_38_DUR, GamesWallLab, LAB_O3_DUR, PenaltyCiteLab, LAB_29_DUR, ChangedLab, LAB_21N_DUR, RegretLab, LAB_53W_DUR, DecidersLab, LAB_F2_DUR, ChovyUnitLab, LAB_8C_DUR, UnderdogDotLab, LAB_U1_DUR, WorldsRankLab, LAB_R6A_DUR, Game4Lab, LAB_18N3_DUR, SeriesLab, LAB_19N_DUR, ScalingLab, LAB_F3_DUR } from "./g3/LAB";
import { TraitScatter, PressureBars, DrxOdds, L8GH_DUR, L8JK_DUR, L28B_DUR, GapsD8, L8K_D8_DUR } from "./g3/Suspects";
import { ChovySeries, ChovyVsGreats, ChovyLosses, ChovyWhenFavourite, L8C_DUR, L8D_DUR, L8E_DUR, L8F_DUR } from "./g3/ChovyFair";
import { LaneCurve, L47_DUR } from "./g3/LaneCurve";
import { Momentum, M54_55_DUR } from "./g3/Momentum";
import { FirstTimers, L67_DUR } from "./g3/FirstTimers";
import { SixCards, L4_DUR, LaneBars, L6_7_DUR, DamageShare, L7B_DUR, EloExplainer, LE1_DUR, PenaltyGoal, L30_DUR, RatonesStrip, L35_40_DUR6,
  Peaking, PeakingOne, LP2_3_DUR, WorldsRank, LP3B_DUR, AfterWin, LM56_DUR, PickBars, L45_46_DUR6, BigGameComfort, L48_DUR6, Ranking6, LV_DUR6, TwoChovys, L2_DUR, L37_40_DUR6 } from "./g3/D6";
import { ChovyCompare, L02_DUR } from "./g3/ChovyCompare";
import { ComebackRate, L8N_DUR, WhoHolds, L8GH_D7, SimpsonBars, L46B_DUR, LaneDots, L47_D7, SpreadTable, L48B_D7, CiteBeilock, CiteBeres, CiteJordet, L11_D7, L22_D7, L29_D7, KnightCallback, L15_D7, Suspects, L4_D7, WhoHolds8, L8GH_D8 } from "./g3/D8";
import { SeeryPage, L41D_SEERY_DUR } from "./g3/D9";
import { BlueSide, D4_DUR, SurprisePicks, D3_DUR, SeriesHLE, D2_DUR, GenGvsChovy, L8I_DUR, SeriesDRX, M54_DUR, StreakGrid, M58_DUR } from "./g3/D10";
import { WaveMap, L13_DUR, ConesStudy, L11_DUR, RecapGrid, LV1R_DUR } from "./g3/D12";
import { AzirPromo, L23_DUR, DraftHead, L43_DUR } from "./g3/D13";
import { YearToYear, LP3C_DUR } from "./g3/D14";
import { TiltBars, M54C5_DUR, GoldByGame, L8C2_DUR, OwnVsMates, L8N_C1_DUR, KnightBoard, L18C18_DUR, UnderdogCounter, LU1_DUR, AheadColumns, LU2_DUR, FirstTimeFlip, L45C3_DUR, NextGame, L19B_DUR, HostSpikes, LS3_DUR, PaceTracks, LS4_DUR, StreakLine, LM55B_DUR, DebutCount, LS2_DUR } from "./g3/D11";
import { PageAnxiety, L8M_DUR7, PageCs, L10_DUR7, RankingJx, LV_DUR8, PeakingLines, PEAK_DUR, RankingJx7, LV_DUR_D7, PeakingLines7, PEAK_DUR7 } from "./g3/D7";
import { RatonesCalendar, L35_36_DUR, WorldsPath, L41C_DUR, FinalsUnits, L41D_DUR, DrxOneInThree, L28B_DUR6, DamageStack, L7B_DUR6, AfterWinCards, LM56_DUR6, ComfortOptions, L48_DUR7, AboveExpectedLine, L8D_DUR6, LaneTraitScatter, L8GH_DUR6, HotHandFlat, LM56_DUR7, RankingList, LV_DUR7, LaneTable, L6_7_DUR7, FreezeRings, L8JK_DUR7 } from "./g3/D6b";
const Ratones37: React.FC<{ sub?: boolean }> = (p) => <RatonesStrip {...p} from37 />;

loadFonts();

const list: [string, React.FC<{ sub?: boolean }>, number][] = [
  ["L02-cs-per-min", BigNumber, G1_DUR],
  ["L18-clutch-list", ClutchList, G2_DUR],
  ["L30-31-galily", PercentStack, G3_DUR],
  ["L41-winrate-countin", CountIn, G4A_DUR],
  ["L41-42-new-champ-bars", Diverging, G4B_DUR],
  ["L43-pros-first-time", RecordCounter, G5_DUR],
  ["L53-bo5-slam", NumberSlam, G6_DUR],
  ["L54-comeback-box", LedBox, G7_DUR],
  ["L55-2-2-unit-grid", UnitGrid, G8_DUR],
  ["L64-65-excited-banner", Banner, G9_DUR],
  ["L49b-last-pick-slot", LastPickSlot, L49B_DUR],
  ["L49e-f-game5-drafts", GameFiveDrafts, L49EF_DUR],
  ["L49g-fearless-grid", FearlessGrid, L49G_DUR],
  ["L49h-keria-pool", KeriaPool, L49H_DUR],
  ["L49c-716-last-picks", LastPickMosaic, L49C_DUR],
  ["L49d-comfort-vs-barely", ComfortVsNew, L49D_DUR],
  ["L16-push-or-walk", PushOrWalk, L16_DUR],
  ["L58-streak-strip", StreakStrip, L58_DUR],
  ["L47-lane-curve", LaneCurve, L47_DUR],
  ["Lm54-55-momentum-elo", Momentum, M54_55_DUR],
  ["L67-first-time-picks", FirstTimers, L67_DUR],
  ["L08c-chovy-75-series", ChovySeries, L8C_DUR],
  ["L08d-above-expected", ChovyVsGreats, L8D_DUR],
  ["L08d-above-expected-line", AboveExpectedLine, L8D_DUR6],
  ["L08e-chovy-25-losses", ChovyLosses, L8E_DUR],
  ["L08f-favourite-losses", ChovyWhenFavourite, L8F_DUR],
  ["L08g-h-choking-trait", TraitScatter, L8GH_DUR],
  ["L08g-h-lane-trait", LaneTraitScatter, L8GH_DUR6],
  ["L08j-k-favourites-pressure", PressureBars, L8JK_DUR],
  ["L08k-gaps", GapsD8, L8K_D8_DUR],
  ["LAB-4n-lane-model", LaneModelLab, LAB_4N_DUR],
  ["LAB-D2n-surprise-def", SurpriseDefLab, LAB_D2N_DUR],
  ["LAB-H1-blindable", BlindableLab, LAB_H1_DUR],
  ["LAB-8n-mids-gap", MidsGapLab, LAB_8N_DUR],
  ["LAB-H2-late-picks", LatePicksLab, LAB_H2_DUR],
  ["LAB-M2-record", TeamFirstLab, LAB_M2_DUR],
  ["LAB-U2-one-in-five", UnderdogBehindLab, LAB_U2_DUR],
  ["LAB-C6b-369-vs-bin", ThreeSixNineLab, LAB_C6B_DUR],
  ["LAB-38-model-maths", ModelMathsLab, LAB_38_DUR],
  ["LAB-O3-games-wall", GamesWallLab, LAB_O3_DUR],
  ["LAB-29-penalty-cite", PenaltyCiteLab, LAB_29_DUR],
  ["LAB-21n-changed", ChangedLab, LAB_21N_DUR],
  ["LAB-53w-regret", RegretLab, LAB_53W_DUR],
  ["LAB-F2-deciders", DecidersLab, LAB_F2_DUR],
  ["LAB-8c-every-series", ChovyUnitLab, LAB_8C_DUR],
  ["LAB-U1-underdog-dots", UnderdogDotLab, LAB_U1_DUR],
  ["LAB-R6a-worlds-rank", WorldsRankLab, LAB_R6A_DUR],
  ["LAB-18n3-game4", Game4Lab, LAB_18N3_DUR],
  ["LAB-19n-final", SeriesLab, LAB_19N_DUR],
  ["LAB-F3-scaling", ScalingLab, LAB_F3_DUR],
  ["L28b-drx-odds", DrxOdds, L28B_DUR],
  ["L28b-drx-one-in-three", DrxOneInThree, L28B_DUR6],
  // draft 6 (2 Dec)
  ["L02-two-chovys", TwoChovys, L2_DUR],
  ["L02-chovy-cs-compare", ChovyCompare, L02_DUR],
  ["L08m-page-anxiety", PageAnxiety, L8M_DUR7],
  ["L10-page-cs", PageCs, L10_DUR7],
  ["LV1-3b-ranking-jx", RankingJx, LV_DUR8],
  ["LP-peaking-lines-draft", PeakingLines, PEAK_DUR],
  ["LV1-3b-ranking-d7", RankingJx7, LV_DUR_D7],
  ["LP-peaking-lines", PeakingLines7, PEAK_DUR7],
  ["L08n-comeback-rate", ComebackRate, L8N_DUR],
  ["L08gh-who-holds", WhoHolds, L8GH_D7],
  ["L46b-simpsons", SimpsonBars, L46B_DUR],
  ["L47-lane-d7", LaneDots, L47_D7],
  ["L48b-spread-early-late", SpreadTable, L48B_D7],
  ["L41d-seery-page", SeeryPage, L41D_SEERY_DUR],
  ["LP2-3-peaking-one", PeakingOne, LP2_3_DUR],
  ["D4-blue-side", BlueSide, D4_DUR],
  ["D3-surprise-picks", SurprisePicks, D3_DUR],
  ["D2-t1-hle-series", SeriesHLE, D2_DUR],
  ["L08i-geng-vs-chovy", GenGvsChovy, L8I_DUR],
  ["Lm52-drx-series", SeriesDRX, M54_DUR],
  ["Lm58-streak-grid", StreakGrid, M58_DUR],
  ["Lm54-55-tilt-bars", TiltBars, M54C5_DUR],
  ["L08-41c-gold-by-game", GoldByGame, L8C2_DUR],
  ["L08n-own-vs-mates", OwnVsMates, L8N_C1_DUR],
  ["L18-knight-board", KnightBoard, L18C18_DUR],
  ["LU1-underdog-counter", UnderdogCounter, LU1_DUR],
  ["LU2-ahead-columns", AheadColumns, LU2_DUR],
  ["L45-46b-first-time-flip", FirstTimeFlip, L45C3_DUR],
  ["L19b-next-game", NextGame, L19B_DUR],
  ["LS2-debut-count", DebutCount, LS2_DUR],
  ["L13-wave-to-map", WaveMap, L13_DUR],
  ["L11-cones-study", ConesStudy, L11_DUR],
  ["LV1-recap-grid", RecapGrid, LV1R_DUR],
  ["L23-azir-promo", AzirPromo, L23_DUR],
  ["L43-draft-head", DraftHead, L43_DUR],
  ["LP3c-year-to-year", YearToYear, LP3C_DUR],
  ["LS3-host-spikes", HostSpikes, LS3_DUR],
  ["LS4-pace-tracks", PaceTracks, LS4_DUR],
  ["Lm55b-streak-line", StreakLine, LM55B_DUR],
  ["L08gh-who-holds-d8", WhoHolds8, L8GH_D8],
  ["L11-beilock-cite", CiteBeilock, L11_D7],
  ["L15-knight-callback", KnightCallback, L15_D7],
  ["L04-suspects-d7", Suspects, L4_D7],
  ["L22-beres-cite", CiteBeres, L22_D7],
  ["L29-jordet-cite", CiteJordet, L29_D7],
  ["L04-six-reasons", SixCards, L4_DUR],
  ["L06-07-lane-gold-15", LaneBars, L6_7_DUR],
  ["L06-07-lane-table", LaneTable, L6_7_DUR7],
  ["L08j-k-freeze-rings", FreezeRings, L8JK_DUR7],
  ["L07b-damage-stack", DamageStack, L7B_DUR6],
  ["Lm56-after-a-win-cards", AfterWinCards, LM56_DUR6],
  ["Lm56-hot-hand", HotHandFlat, LM56_DUR7],
  ["L48-comfort-options", ComfortOptions, L48_DUR7],
  ["L07b-damage-share", DamageShare, L7B_DUR],
  ["LE1-elo-explainer", EloExplainer, LE1_DUR],
  ["L30-penalty-goal", PenaltyGoal, L30_DUR],
  ["L35-40-los-ratones", RatonesStrip, L35_40_DUR6],
  ["L35-36-ratones-calendar", RatonesCalendar, L35_36_DUR],
  ["L37-40-los-ratones", Ratones37, L37_40_DUR6],
  ["L41c-worlds-path", WorldsPath, L41C_DUR],
  ["L41d-already-lost", FinalsUnits, L41D_DUR],
  ["LP2-3-peaking", Peaking, LP2_3_DUR],
  ["LP3b-worlds-rank", WorldsRank, LP3B_DUR],
  ["Lm56-after-a-win", AfterWin, LM56_DUR],
  ["L45-46-comfort-first-time", PickBars, L45_46_DUR6],
  ["L48-game-4-5-comfort", BigGameComfort, L48_DUR6],
  ["LV1-3b-ranking", Ranking6, LV_DUR6],
  ["LV1-3b-ranking-list", RankingList, LV_DUR7],
];

export const Root: React.FC = () => (
  <>
    {list.map(([id, C, d]) => (
      <Composition key={id} id={id} component={C} durationInFrames={d} fps={30} width={1920} height={1080} defaultProps={{ sub: true }} />
    ))}
  </>
);
