// Line 55: every best-of-five as one dot; the 2-0 leads light, everything but the 106 pegged back to 2-2 greys out,
// those 106 gather in the middle and split into who won game 5 (55 vs 51 = 52%).
// Reference: Jxmy "NBA Myths We All Believed Were True" (E-F0qcmdWRA) g08, unit chart that greys out to the few that
// fit (video-research/jxmy-graphs/videos/E-F0qcmdWRA/graphs/g08_unit-chart_7-footers-faces-grid-greyout-to-icons/),
// with the dot grid of Secret Base "Every NFL Score Ever" (video-research/refs-1127/secretbase_unitgrid_1422.jpg).
// Data: psych-video/data/bo5_series_2014_2026.csv; 789 went 2-0, 106 of those went to 2-2, the 2-0 team won 55 (51.9%).
// [CHECK] against Liquipedia still owed (EDIT-PLAN graphic 5).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { ScratchSub, Source, clamp, ease, prog, wordAt } from "../kit";
import types from "../data/bo5.json";

const T = types as number[]; // 0 other, 1 led 2-0, 2 led 2-0 -> 2-2 lost game 5, 3 led 2-0 -> 2-2 won game 5
const LINE = "Teams that were two nil up and got pegged back to two all, which is the series that feels completely lost, still won game five 52 percent of the time.";
const SEC = 8.51, N = 30;
export const G8_DUR = Math.round(SEC * 30) + 40;

const COLS = 62, ROWS = 22, P = 26, D = 18; // 62 x 22 = 1,364
const GX = (1920 - COLS * P) / 2, GY = 250;
// Target grid for the 106: 106 dots in rows of 18, winners first.
const idx106 = T.map((t, i) => [t, i]).filter(([t]) => t >= 2).sort((a, b) => b[0] - a[0]).map(([, i]) => i);
const P2 = 46, C2 = 18;

export const UnitGrid: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tUp = wordAt(SEC, N, 4); // "two nil up"
  const tAll = wordAt(SEC, N, 12); // "two all"
  const tWon = wordAt(SEC, N, 22); // "still won"
  const t52 = wordAt(SEC, N, 26);
  const build = (i: number) => prog(f, 2 + (i % COLS) * 0.25 + Math.floor(i / COLS) * 0.5, 10 + (i % COLS) * 0.25 + Math.floor(i / COLS) * 0.5);
  const lead = prog(f, tUp, tUp + 8);
  const grey = prog(f, tAll, tAll + 8);
  const gather = prog(f, tAll + 14, tAll + 44);
  const split = prog(f, tWon, tWon + 10);
  const big = prog(f, t52, t52 + 8);
  const title = f < tAll + 14 ? "EVERY BEST-OF-FIVE, 2014-2026" : "UP 2-0, PEGGED BACK TO 2-2";
  const titleCount = f < tUp ? "1,364" : f < tAll ? "789 WENT 2-0" : "106 WENT FROM 2-0 TO 2-2";
  const pos106 = new Map(idx106.map((i, k) => [i, k]));
  return (
    <AbsoluteFill style={{ background: "#050505" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(30,26,12,0.25) 0%, rgba(0,0,0,0) 70%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 78, textAlign: "center", fontFamily: F.serif, fontVariantNumeric: "lining-nums tabular-nums", fontWeight: 800, fontSize: 62, color: C.jxGold, textShadow: "0 0 18px rgba(242,194,48,0.35)" }}>{title}</div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 160, textAlign: "center", fontFamily: F.serif, fontVariantNumeric: "lining-nums tabular-nums", fontWeight: 700, fontSize: 32, color: "rgba(242,194,48,0.75)" }}>{titleCount}</div>
      {T.map((t, i) => {
        const x0 = GX + (i % COLS) * P, y0 = GY + Math.floor(i / COLS) * P;
        const k = pos106.get(i);
        const isLead = t >= 1, is106 = t >= 2;
        let x = x0, y = y0, size = D;
        let col = "#D9D4C4";
        let op = build(i);
        if (lead > 0) col = isLead ? `rgba(242,194,48,${0.55 + 0.45 * lead})` : `rgba(217,212,196,${1 - 0.75 * lead})`;
        if (grey > 0 && !is106) op *= 1 - 0.85 * grey - 0.07 * gather;
        if (k !== undefined) {
          const r = Math.floor(k / C2), c = k % C2;
          const ncol = Math.min(C2, 106 - r * C2);
          const tx = (1920 - (ncol - 1) * P2) / 2 + c * P2, ty = 330 + r * P2;
          x = interpolate(gather, [0, 1], [x0, tx - (P2 - D) / 2 + 2]);
          y = interpolate(gather, [0, 1], [y0, ty]);
          size = interpolate(gather, [0, 1], [D, 36]);
          if (split > 0) col = t === 3 ? C.jxGold : `rgba(224,106,90,${split})`;
        }
        if (op <= 0.01) return null;
        return <div key={i} style={{ position: "absolute", left: x, top: y, width: size, height: size, borderRadius: size / 2, background: col, opacity: op }} />;
      })}
      {/* legend for the split, then the 52% */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, display: "flex", justifyContent: "center", gap: 90, opacity: split * (1 - 0.0 * big) }}>
        <div style={{ fontFamily: F.serif, fontVariantNumeric: "lining-nums tabular-nums", fontWeight: 700, fontSize: 34, color: C.jxGold }}>● 55 WON GAME 5</div>
        <div style={{ fontFamily: F.serif, fontVariantNumeric: "lining-nums tabular-nums", fontWeight: 700, fontSize: 34, color: C.coral }}>● 51 LOST GAME 5</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 730, textAlign: "center", opacity: big, transform: `scale(${interpolate(big, [0, 1], [1.15, 1], { ...clamp, easing: ease })})` }}>
        <div style={{ fontFamily: F.serif, fontVariantNumeric: "lining-nums tabular-nums", fontWeight: 800, fontSize: 170, lineHeight: 0.95, color: C.jxGold }}>52%</div>
        <div style={{ fontFamily: F.serif, fontVariantNumeric: "lining-nums tabular-nums", fontWeight: 700, fontSize: 30, color: C.jxGold, letterSpacing: 1 }}>STILL WON GAME 5</div>
      </div>
      <Source text="Data: Oracle's Elixir, 1,364 best-of-fives in the major leagues and internationals, 2014-2026" />
      <ScratchSub text={`[55] ${LINE}`} show={sub} sec={SEC} />
    </AbsoluteFill>
  );
};
