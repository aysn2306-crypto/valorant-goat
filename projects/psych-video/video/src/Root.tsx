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
];

export const Root: React.FC = () => (
  <>
    {list.map(([id, C, d]) => (
      <Composition key={id} id={id} component={C} durationInFrames={d} fps={30} width={1920} height={1080} defaultProps={{ sub: true }} />
    ))}
  </>
);
