// Line 67: since 2023 knight plays a champion for the first time on stage 5.4 times every 100 games, Chovy 2.8, Faker 2.3.
// Reference: Jxmy "Is This Team Too Good?" (NKrTSqZXOI8) g04, 4:30-4:50, "Top offensive teams": a vertical bar ranking
// on one axis, the bar that matters in the accent with a short note on it, the rest grey
// (video-research/jxmy-graphs/videos/NKrTSqZXOI8/graphs/g04_vbar-ranking_top-offensive-teams-highlight-bar/).
// Data: script/DRAFT-3.md check note for [67] (Leaguepedia, major leagues, Worlds and MSI, games since 2023):
// knight 19 first-time stage picks in 355 games, Chovy 15 in 534, Faker 14 in 605. EWC and First Stand not counted.
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, DARK, GREY, INK, MUTE, Src, Subs, TEAL, TitleTag, clamp, easeOut, k, voClock } from "./lk";

const IDS = ["67"];
const CK = voClock(IDS);
const T = CK.texts;
export const L67_DUR = CK.dur + 30;

const B = [
  { id: "knight", name: "KNIGHT", v: 5.4, n: "19 IN 355 GAMES", col: TEAL },
  { id: "chovy", name: "CHOVY", v: 2.8, n: "15 IN 534 GAMES", col: GREY },
  { id: "faker", name: "FAKER", v: 2.3, n: "14 IN 605 GAMES", col: GREY },
];
const BASE = 760, PP = 80, X0 = 560, BW = 220, GAP = 120;
const Y = (v: number) => BASE - v * PP;
const bx = (i: number) => X0 + i * (BW + GAP);

export const FirstTimers: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CK;
  const head = k(f, 0, 10);
  const at = [wa(0, "knight") - 2, wa(0, "chovy") - 4, wa(0, "chovy") + 4];
  const grow = at.map((a) => interpolate(f, [a, a + 18], [0, 1], { ...clamp, easing: easeOut }));
  const twice = k(f, wa(0, "twice"));
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="PLAYING IT FOR THE FIRST TIME ON STAGE" sub="FIRST-TIME STAGE PICKS PER 100 GAMES, SINCE 2023" o={head} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[0, 1, 2, 3, 4, 5, 6].map((v) => (
          <g key={v} opacity={head}>
            <line x1={X0 - 80} x2={bx(2) + BW + 60} y1={Y(v)} y2={Y(v)} stroke={INK} strokeOpacity={v === 0 ? 0.8 : 0.1} strokeWidth={v === 0 ? 3 : 2} />
            <text x={X0 - 100} y={Y(v) + 11} textAnchor="end" fontFamily={BEBAS} fontSize={34} fill={MUTE}>{v}</text>
          </g>))}
        <text transform={`translate(${X0 - 180} ${Y(3)}) rotate(-90)`} textAnchor="middle" fontFamily={BEBAS} fontSize={32} letterSpacing={2} fill={MUTE} opacity={head}>PER 100 STAGE GAMES</text>
        {B.map((b, i) => <rect key={i} x={bx(i)} y={BASE - b.v * PP * grow[i]} width={BW} height={b.v * PP * grow[i]} fill={b.col} opacity={i ? 0.85 : 1} />)}
        {/* twice as often: a dashed line at Chovy's height carried over to knight's bar */}
        <g opacity={twice}>
          <line x1={bx(0) - 20} x2={bx(1) + BW} y1={Y(2.8)} y2={Y(2.8)} stroke={INK} strokeWidth={3} strokeDasharray="12 8" />
</g>
      </svg>
      {B.map((b, i) => (
        <React.Fragment key={i}>
          <div style={{ position: "absolute", left: bx(i), width: BW, top: Y(b.v) - 82, textAlign: "center", fontFamily: BEBAS, fontSize: 76, color: b.col === TEAL ? TEAL : INK, opacity: k(f, at[i] + 12, 6) }}>{b.v.toFixed(1)}</div>
          <div style={{ position: "absolute", left: bx(i), width: BW, top: Y(b.v) + 14, textAlign: "center", fontFamily: BEBAS, fontSize: 26, letterSpacing: 1, color: DARK, opacity: k(f, at[i] + 14, 6) }}>{b.n}</div>
          <div style={{ position: "absolute", left: bx(i) - 30, width: BW + 60, top: BASE + 14, display: "flex", alignItems: "center", justifyContent: "center", gap: 14, opacity: head }}>
            <div style={{ width: 64, height: 64, borderRadius: "50%", overflow: "hidden", border: `3px solid ${b.col === TEAL ? TEAL : INK}`, background: "#2E333C" }}>
              <Img src={staticFile(`players/${b.id}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 15%" }} />
            </div>
            <div style={{ fontFamily: BEBAS, fontSize: 52, letterSpacing: 1.5, color: b.col === TEAL ? TEAL : INK }}>{b.name}</div>
          </div>
        </React.Fragment>
      ))}
      <div style={{ position: "absolute", left: bx(0) + BW + 30, top: Y(5.4) - 10, fontFamily: BEBAS, fontSize: 40, color: TEAL, opacity: twice, letterSpacing: 1 }}>TWICE AS OFTEN AS CHOVY</div>
      <Src text="LEAGUEPEDIA · MAJOR LEAGUES, WORLDS, MSI · EWC AND FIRST STAND NOT COUNTED" o={head} top={172} />
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
