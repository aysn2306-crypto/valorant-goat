// Line 67: since 2023 knight plays a champion for the first time on stage 5.4 times every 100 games, Chovy 2.8, Faker 2.3.
// Restyled 1 Dec 22:40 to the Jxmy kit (jx.tsx): pill bars in team colours with the face on top, as eatF7QHwga4 g08.
// Reference: Jxmy "Is This Team Too Good?" (NKrTSqZXOI8) g04, 4:30-4:50, "Top offensive teams": a vertical bar ranking
// on one axis, the bar that matters in the accent with a short note on it, the rest grey
// (video-research/jxmy-graphs/videos/NKrTSqZXOI8/graphs/g04_vbar-ranking_top-offensive-teams-highlight-bar/).
// Data: script/DRAFT-3.md check note for [67] (Leaguepedia, major leagues, Worlds and MSI, games since 2023):
// knight 19 first-time stage picks in 355 games, Chovy 15 in 534, Faker 14 in 605. EWC and First Stand not counted.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Concrete, Subs, TitleTag, clamp, easeOut, k, voClock } from "./lk";
import { Face, INTER, JX, OSW, PillBar, Tiny } from "./jx";

const IDS = ["67"];
const CK = voClock(IDS);
const T = CK.texts;
export const L67_DUR = CK.dur + 30;

const B = [
  { id: "knight", name: "KNIGHT", team: "BLG", v: 5.4, n: "19 IN 355 GAMES", col: JX.blue },
  { id: "chovy", name: "CHOVY", team: "GEN.G", v: 2.8, n: "15 IN 534 GAMES", col: JX.gold },
  { id: "faker", name: "FAKER", team: "T1", v: 2.3, n: "14 IN 605 GAMES", col: JX.red },
];
const BASE = 830, PP = 92, X0 = 560, BW = 210, GAP = 150;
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
      <TitleTag title="PLAYING IT FOR THE FIRST TIME ON STAGE" sub="FIRST-TIME STAGE PICKS PER 100 GAMES, SINCE 2023" o={head} x={420} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[0, 1, 2, 3, 4, 5, 6].map((v) => (
          <g key={v} opacity={head}>
            <line x1={X0 - 80} x2={bx(2) + BW + 60} y1={Y(v)} y2={Y(v)} stroke="#fff" strokeOpacity={v === 0 ? 0.5 : 0.06} strokeWidth={2} />
            <text x={X0 - 100} y={Y(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v}</text>
          </g>))}
        <text transform={`translate(${X0 - 160} ${Y(3)}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={18} letterSpacing={1} fill={JX.mute} opacity={head}>PER 100 STAGE GAMES</text>
        <g opacity={twice}>
          <line x1={bx(0) + BW + 6} x2={bx(1) - 6} y1={Y(2.8)} y2={Y(2.8)} stroke={JX.ink} strokeWidth={3} strokeDasharray="12 8" />
        </g>
      </svg>
      {B.map((b, i) => {
        const h = b.v * PP * grow[i], top = BASE - h;
        const o = k(f, at[i] + 12, 6);
        return (
          <React.Fragment key={i}>
            <PillBar x={bx(i)} base={BASE} w={BW} h={h} col={b.col} />
            <Face x={bx(i) + BW / 2} y={top + BW / 2} r={BW / 2 - 16} col={b.col} src={`${b.id}.png`} s={o} />
            <div style={{ position: "absolute", left: bx(i), width: BW, top: h >= BW + 110 ? top + BW - 6 : top - 104, textAlign: "center", opacity: o }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 78, lineHeight: 1, color: JX.ink }}>{b.v.toFixed(1)}</div>
              <Tiny size={15}>{b.n}</Tiny>
            </div>
            <div style={{ position: "absolute", left: bx(i) - 40, width: BW + 80, top: BASE + 14, textAlign: "center", opacity: head }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 1.5, color: JX.ink, lineHeight: 1.05 }}>{b.name}</div>
              <Tiny col={b.col} size={16}>{b.team}</Tiny>
            </div>
          </React.Fragment>
        );
      })}
      <div style={{ position: "absolute", left: bx(0) + BW + 24, top: Y(5.4) + 4, opacity: twice }}>
        <span style={{ display: "inline-block", background: JX.blue, color: "#fff", fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 1, padding: "2px 20px", borderRadius: 30 }}>TWICE AS OFTEN AS CHOVY</span>
      </div>
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
