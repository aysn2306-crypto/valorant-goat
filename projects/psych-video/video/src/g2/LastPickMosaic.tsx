// Line 49c: every last pick in a game 4 or 5 at Worlds, MSI and the big league playoffs since 2017, all 716, raining in as
// champion icons in date order while the sample counter climbs.
// Reference: MachineLoLing "The math behind who should pick first" (j7tOMY-HAsk) 05:22, live sample counter in a legend box
// top right ("games sampled 20% 60,364") while champion icons fill the chart
// (video-research/machineloling-frames/05m22-live-sample-counter.png), and 05:50-07:15 for the filter label top left.
// Data: psych-video/data/draft/last_picks.csv (Leaguepedia, 716 rows).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, Easing } from "remotion";
import { C, F } from "../theme";
import { Icon, MLGround } from "../ml";
import { ScratchSub, Source, clamp, prog, wordAt } from "../kit";
import LP from "../data/lastpicks.json";

const LINE = "But in a game four or five, players still spend that slot on their comfort champion, so I went through every last pick in a game four or five at Worlds, MSI and the big league playoffs since 2017, all 716 of them.";
const SEC = 11.62, N = 43;
export const L49C_DUR = Math.round(SEC * 30) + 30;
const M = LP.mosaic as [string, string][];
const COLS = 44, P = 38, S = 34, X0 = (1920 - COLS * P) / 2, Y0 = 236;

export const LastPickMosaic: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = (n: number) => wordAt(SEC, N, n);
  const t0 = 6, t1 = w(40);
  // how many icons have landed: slow at first, then a downpour (the reference's rain)
  const landed = interpolate(f, [t0, t1], [0, M.length], { ...clamp, easing: Easing.in(Easing.quad) });
  const n = Math.floor(landed);
  const filt = [
    { text: "Game 4 or 5", at: 0 },
    { text: "Worlds · MSI", at: w(30) },
    { text: "LCK · LPL · LEC · LCS playoffs", at: w(34) },
    { text: "2017-2026", at: w(38) },
  ];
  const done = prog(f, w(41), w(41) + 8);
  return (
    <AbsoluteFill>
      <MLGround />
      <div style={{ position: "absolute", left: X0, top: 62, fontFamily: F.body, fontWeight: 600, fontSize: 40, color: C.mlText }}>Every last pick in a game 4 or 5</div>
      <div style={{ position: "absolute", left: X0, top: 120, display: "flex", gap: 12 }}>
        {filt.map((x) => {
          const o = prog(f, x.at, x.at + 8);
          return <div key={x.text} style={{ fontFamily: F.body, fontWeight: 500, fontSize: 24, color: C.mlCyan, background: C.mlPanel, padding: "5px 12px", borderRadius: 4, opacity: o, transform: `translateY(${(1 - o) * 8}px)` }}>{x.text}</div>;
        })}
      </div>
      <div style={{ position: "absolute", right: X0, top: 52, background: C.mlPanel, padding: "14px 24px", borderRadius: 6, fontFamily: F.body, fontSize: 24, color: C.mlMute, textAlign: "right" }}>
        last picks sampled
        <div style={{ fontFamily: F.mono, fontWeight: 600, fontSize: 54 + 10 * done * (1 - prog(f, w(41) + 8, w(41) + 20)), lineHeight: 1.1, color: done > 0.5 ? C.mlGold : C.mlText }}>{n.toLocaleString("en-US")}</div>
      </div>
      {M.slice(0, Math.min(M.length, n + 6)).map(([slug], i) => {
        const p = Math.min(1, Math.max(0, landed - i + 1) / 1);
        const drop = interpolate(Math.min(1, Math.max(0, (landed - i) / 6)), [0, 1], [-30, 0]);
        return (
          <div key={i} style={{ position: "absolute", left: X0 + (i % COLS) * P, top: Y0 + Math.floor(i / COLS) * P + drop, opacity: Math.min(1, p * 1.5) }}>
            <Icon slug={slug} size={S} />
          </div>
        );
      })}
      <Source text="Leaguepedia · red-side pick 5 in games 4 and 5, 2017-2026" left bottom={118} />
      <ScratchSub text={`[49c] ${LINE}`} show={sub} />
    </AbsoluteFill>
  );
};
