// Line 58: random results are clumpy. 100 games at a 50% win rate as win/loss blocks; the five-loss run is boxed, and the
// chance of one somewhere in 100 games (81%) is written as a formula line.
// Reference: MachineLoLing "The math behind champion blindability" (3t5dEYyLua0) 03:04-03:12, green "win" / red "loss"
// blocks beside formula lines that are added one at a time, top left
// (video-research/chart-refs-2026-11-18/02-machinelol-top-champion-blindability/sheet-04.jpg).
// Data: one seeded random 100-game run at 50% (src/data/streak.json, seed 193, 50 wins, one 5-loss run, games 61-65).
// 81.0% = exact chance of a 5+ loss run in 100 fair games (dynamic programming, checked 1 Dec). PROVISIONAL: Gemini G3,
// ay's call (SHOT-LIST has ay's own match history here).
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { MLGround } from "../ml";
import { ScratchSub, Source, prog, wordAt } from "../kit";
import ST from "../data/streak.json";

const LINE = "Streaks feel real because random stuff is clumpy. If you win half your games, there's about an 81 percent chance of a five game losing streak somewhere in your next hundred.";
const SEC = 8.78, N = 31;
export const L58_DUR = Math.round(SEC * 30) + 30;
const COLS = 25, BW = 58, BH = 40, G = 6, X0 = (1920 - (COLS * BW + (COLS - 1) * G)) / 2, Y0 = 380;
const pos = (i: number) => ({ x: X0 + (i % COLS) * (BW + G), y: Y0 + Math.floor(i / COLS) * (BH + 18) });

export const StreakStrip: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = (n: number) => wordAt(SEC, N, n);
  const l1 = prog(f, w(9), w(9) + 8), l2 = prog(f, w(15), w(15) + 8), l3 = prog(f, w(18), w(18) + 8);
  const box = prog(f, w(23), w(23) + 10);
  const a = pos(ST.runStart), b = pos(ST.runEnd);
  return (
    <AbsoluteFill>
      <MLGround />
      <div style={{ position: "absolute", left: X0, top: 80, fontFamily: F.mono, fontWeight: 500, fontSize: 34, lineHeight: 1.7, color: C.mlText }}>
        <div style={{ opacity: l1 }}>win rate = 50%</div>
        <div style={{ opacity: l2 }}>chance of 5 losses in a row in 100 games</div>
        <div style={{ opacity: l3, paddingLeft: 40 }}>= <span style={{ color: C.mlGold, fontWeight: 600 }}>81%</span></div>
      </div>
      <div style={{ position: "absolute", right: X0, top: 80, display: "flex", gap: 10 }}>
        <div style={{ fontFamily: F.body, fontSize: 22, color: "#0D1112", background: C.mlGreen, padding: "8px 20px", borderRadius: 3 }}>win</div>
        <div style={{ fontFamily: F.body, fontSize: 22, color: "#0D1112", background: C.mlRed, padding: "8px 20px", borderRadius: 3 }}>loss</div>
      </div>
      {ST.games.map((g, i) => {
        const at = 4 + i * 0.6;
        const o = prog(f, at, at + 4);
        const p = pos(i);
        const inRun = i >= ST.runStart && i <= ST.runEnd;
        return <div key={i} style={{ position: "absolute", left: p.x, top: p.y, width: BW, height: BH, borderRadius: 3, background: g ? C.mlGreen : C.mlRed,
          opacity: o * (box > 0 && !inRun ? 1 - 0.55 * box : 1) }} />;
      })}
      <div style={{ position: "absolute", left: a.x - 8, top: a.y - 8, width: b.x + BW - a.x + 16, height: BH + 16, border: "3px solid #fff", borderRadius: 5, opacity: box }} />
      <div style={{ position: "absolute", left: a.x - 8, top: a.y + BH + 16, opacity: box, fontFamily: F.mono, fontWeight: 600, fontSize: 26, color: "#fff", whiteSpace: "nowrap" }}>5 losses in a row</div>
      <div style={{ position: "absolute", left: X0, top: Y0 + 4 * (BH + 18) + 4, fontFamily: F.body, fontSize: 22, color: C.mlMute, opacity: prog(f, 20, 30) }}>one random run of 100 games at a 50% win rate</div>
      <Source text="Simulated games; 81% is the exact chance for 100 games at 50%" left bottom={118} />
      <ScratchSub text={`[58] ${LINE}`} show={sub} />
    </AbsoluteFill>
  );
};
