// Line 49g: fearless draft, by game five forty champions are gone. The real 40 from T1 vs Anyone's Legend, Worlds 2025
// quarter-final games 1-4 (Leaguepedia PicksAndBansS7), one row per game, greying out row by row.
// Reference: MachineLoLing "The math behind who should pick first" 00:00-00:08, the champ-select champion grid (square
// icons in rows under a gold title with a rule and a big white counter where the timer sits)
// (video-research/chart-refs-2026-11-18/01-machinelol-recent-pick-first-draft/sheet-01.jpg).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { Icon, MLGround } from "../ml";
import { ScratchSub, Source, clamp, pop, prog, wordAt } from "../kit";
import D from "../data/drafts.json";

const LINE = "And fearless draft makes it even harder, because once a champion is played in a series, nobody can pick it again, so by game five forty champions are already gone.";
const SEC = 8.11, N = 30;
export const L49G_DUR = Math.round(SEC * 30) + 30;
const S = 104, G = 18, X0 = (1920 - (10 * S + 9 * G)) / 2 + 60, Y0 = 250, RH = S + 26;

export const FearlessGrid: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = (n: number) => wordAt(SEC, N, n);
  const greyAt = [w(13), w(17), w(20), w(23)];
  const gone = greyAt.reduce((a, t) => a + (f >= t + 4 ? 10 : 0), 0);
  const big = prog(f, w(26), w(26) + 8);
  const g5 = prog(f, w(24), w(24) + 8);
  return (
    <AbsoluteFill>
      <MLGround />
      <div style={{ position: "absolute", left: 0, right: 0, top: 52, textAlign: "center" }}>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 24, letterSpacing: 3, color: C.mlGold }}>FEARLESS DRAFT · T1 vs ANYONE'S LEGEND · WORLDS 2025</div>
        <div style={{ fontFamily: F.mono, fontWeight: 600, fontSize: 64, color: C.mlText, marginTop: 6, transform: `scale(${1 + 0.18 * big * (1 - prog(f, w(26) + 8, w(26) + 20))})` }}>
          {gone}<span style={{ fontFamily: F.body, fontWeight: 600, fontSize: 30, color: gone ? C.mlRed : C.mlMute, marginLeft: 14, letterSpacing: 2 }}>GONE</span>
        </div>
        <div style={{ width: 360, height: 2, background: C.mlGold, margin: "8px auto 0", opacity: 0.8 }} />
      </div>
      {D.fearless.map((g, r) => {
        const gr = prog(f, greyAt[r], greyAt[r] + 10);
        return (
          <React.Fragment key={r}>
            <div style={{ position: "absolute", left: X0 - 170, top: Y0 + r * RH + S / 2 - 16, fontFamily: F.mono, fontWeight: 600, fontSize: 26, color: gr > 0.5 ? C.mlRed : C.mlMute }}>GAME {g.game}</div>
            {g.champs.map((slug, i) => {
              const s = Math.min(1, pop(f, 3 + r * 3 + i));
              return (
                <div key={i} style={{ position: "absolute", left: X0 + i * (S + G), top: Y0 + r * RH, transform: `scale(${s})`, opacity: s }}>
                  <Icon slug={slug} size={S} grey={gr} />
                  <svg width={S} height={S} style={{ position: "absolute", inset: 0, opacity: gr }}>
                    <line x1={10} y1={S - 10} x2={interpolate(gr, [0, 1], [10, S - 10], clamp)} y2={interpolate(gr, [0, 1], [S - 10, 10], clamp)} stroke={C.mlRed} strokeWidth={5} strokeLinecap="round" />
                  </svg>
                </div>
              );
            })}
          </React.Fragment>
        );
      })}
      {/* game 5: empty slots */}
      <div style={{ position: "absolute", left: X0 - 170, top: Y0 + 4 * RH + S / 2 - 16, fontFamily: F.mono, fontWeight: 600, fontSize: 26, color: C.mlGold, opacity: g5 }}>GAME 5</div>
      {Array.from({ length: 10 }).map((_, i) => (
        <div key={i} style={{ position: "absolute", left: X0 + i * (S + G), top: Y0 + 4 * RH, width: S, height: S, borderRadius: 6, border: `2px dashed ${C.mlGold}`, opacity: g5 * 0.8,
          display: "flex", alignItems: "center", justifyContent: "center", fontFamily: F.body, fontWeight: 600, fontSize: 40, color: C.mlGold }}>?</div>
      ))}
      <Source text="Leaguepedia · Worlds 2025 quarter-final, games 1-4 (picks only)" left bottom={118} />
      <ScratchSub text={`[49g] ${LINE}`} show={sub} />
    </AbsoluteFill>
  );
};
