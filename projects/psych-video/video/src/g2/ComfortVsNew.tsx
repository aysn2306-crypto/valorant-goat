// Line 49d: when the last pick was one of the player's three most played champions (20+ games on it) their team won 47.5%
// of 118; when it was one they had barely played (under 5 games) it was 48.3% of 180. Basically no difference.
// Reference: MachineLoLing "The math behind champion blindability" (3t5dEYyLua0) 07:48-07:57, two icon rows, each with
// small mono count tags under the icons, a label at the left, a big figure with a one-line caption on the right, and a
// legend box top right (video-research/chart-refs-2026-11-18/02-machinelol-top-champion-blindability/graphs/02_stacked-panels-icon-rows_07m56s.jpg).
// Data: psych-video/data/draft/last_picks.csv; groups as in script/CHECK-DRAFT2.1.md (comfort = rank 1-3 in the player's
// pool with 20+ prior games; barely played = under 5 prior games). Icons are each group's 10 most common last picks.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { Icon, MLGround, Tag } from "../ml";
import { ScratchSub, Source, pop, prog, wordAt } from "../kit";
import LP from "../data/lastpicks.json";

const LINE = "When that last pick was one of the player's three most played champions, their team won 47.5 percent of the time, and when it was a champion they'd barely played, it was 48 percent, so there's basically no difference.";
const SEC = 10.54, N = 39;
export const L49D_DUR = Math.round(SEC * 30) + 30;
const S = 88, GAP = 14, IX = 470;

const Row: React.FC<{ y: number; label: string; note: string; g: typeof LP.comfort; at: number; numAt: number; col: string; f: number }> = ({ y, label, note, g, at, numAt, col, f }) => {
  const o = prog(f, at, at + 8);
  const no = prog(f, numAt, numAt + 8);
  return (
    <>
      <div style={{ position: "absolute", left: 90, top: y + 6, width: 300, opacity: o }}>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 34, color: C.mlText }}>{label}</div>
        <div style={{ fontFamily: F.body, fontSize: 22, color: C.mlMute, marginTop: 4 }}>{note}</div>
      </div>
      <div style={{ position: "absolute", left: IX - 120, top: y + S + 10, width: 100, textAlign: "right", fontFamily: F.body, fontSize: 22, color: C.mlMute, opacity: o, lineHeight: "36px" }}>picks</div>
      {g.top.map(([slug, , n], i) => {
        const s = Math.min(1, pop(f, at + i * 2));
        return (
          <div key={slug} style={{ position: "absolute", left: IX + i * (S + GAP), top: y, display: "flex", flexDirection: "column", alignItems: "center", gap: 10, opacity: s, transform: `scale(${s})` }}>
            <Icon slug={slug as string} size={S} />
            <Tag text={String(n)} bg={C.mlCyan} size={22} style={{ minWidth: 44, textAlign: "center" }} />
          </div>
        );
      })}
      <div style={{ position: "absolute", right: 100, top: y - 8, textAlign: "right", opacity: no }}>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 96, lineHeight: 1, color: col, fontVariantNumeric: "tabular-nums" }}>{g.pct.toFixed(1)}%</div>
        <div style={{ fontFamily: F.body, fontSize: 25, color: C.mlMute, marginTop: 8 }}>team win rate · {g.n} last picks</div>
      </div>
    </>
  );
};

export const ComfortVsNew: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = (n: number) => wordAt(SEC, N, n);
  const head = prog(f, 0, 10);
  const same = prog(f, w(37), w(37) + 10);
  const Y1 = 280, Y2 = 620;
  return (
    <AbsoluteFill>
      <MLGround />
      <div style={{ position: "absolute", left: 90, top: 70, fontFamily: F.body, fontWeight: 600, fontSize: 36, color: C.mlText, opacity: head }}>Last pick in a game 4 or 5: comfort or not?</div>
      <div style={{ position: "absolute", right: 70, top: 52, background: C.mlPanel, padding: "14px 22px", borderRadius: 6, fontFamily: F.body, fontWeight: 500, fontSize: 24, lineHeight: 1.6, opacity: head }}>
        <div style={{ color: C.mlCyan }}>times picked last</div>
        <div style={{ color: C.mlText }}>team win rate</div>
      </div>
      <Row y={Y1} label="Comfort" note="one of their 3 most played" g={LP.comfort} at={w(8)} numAt={w(17)} col={C.mlText} f={f} />
      <Row y={Y2} label="Barely played" note="under 5 pro games on it" g={LP.barely} at={w(26)} numAt={w(33)} col={C.mlText} f={f} />
      {/* bracket: the two numbers are basically the same */}
      <div style={{ position: "absolute", right: 60, top: Y1 + 40, width: 18, height: Y2 - Y1, borderTop: `3px solid ${C.mlGold}`, borderRight: `3px solid ${C.mlGold}`, borderBottom: `3px solid ${C.mlGold}`, opacity: same }} />
      <div style={{ position: "absolute", right: 100, top: (Y1 + Y2) / 2 + 26, opacity: same, transform: `translateX(${(1 - same) * 12}px)` }}>
        <Tag text="LESS THAN 1 POINT APART" bg={C.mlGold} size={26} />
      </div>
      <Source text="Leaguepedia · 716 last picks, Worlds, MSI and major league playoffs, 2017-2026 (118 + 180 shown)" left bottom={118} />
      <ScratchSub text={`[49d] ${LINE}`} show={sub} />
    </AbsoluteFill>
  );
};
