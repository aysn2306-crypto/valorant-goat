// Lines 45-46: win rate says comfort picks are 8.1 points better than first timers; once each game's Elo win chance
// is taken out, the gap is 2.3 points.
// Reference: Jxmy "The MVP Race Makes No Sense" (eatF7QHwga4) g06, 6:30-6:45 (tall bars on a dark ground with the value
// on each bar) for the bars, and g07, 7:20-7:40 "Expectation vs performance" for the right-hand cards
// (projected → actual, difference in brackets) (video-research/jxmy-graphs/videos/eatF7QHwga4/graphs/).
// Data: analysis/lastpick/results.json, all last picks: comfort (10+ games on the champion before) 7,552 picks win 50.5%,
// Elo expected 53.1%; first timers (0-2 games) 6,485 picks win 42.4%, expected 47.3%. Raw gap 8.1 points (6.5 to 9.7);
// wins above expected, comfort minus first timer, +2.3 points (0.8 to 3.8). Elo: K 28, 25% pulled back each year.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, GREY, INK, MUTE, RED, Src, Subs, TEAL, TitleTag, clamp, easeOut, k, voClock } from "./lk";

const IDS = ["45", "46"];
const CK = voClock(IDS);
const T = CK.texts;
export const L45_46_DUR = CK.dur + 24;
export const L45_46_STARTS = CK.starts;

const B = [
  { name: "COMFORT PICKS", sub: "10+ GAMES ON IT BEFORE", n: "7,552", wr: 50.5, ex: 53.1, d: "−2.6", col: INK },
  { name: "FIRST TIMERS", sub: "0-2 GAMES ON IT BEFORE", n: "6,485", wr: 42.4, ex: 47.3, d: "−4.8", col: GREY },
];
const BASE = 815, PP = 8.8, AX = 250, BX = [400, 760], BW = 250;
const Y = (v: number) => BASE - v * PP;

export const EloGap: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CK;
  const head = k(f, 0, 10);
  const axis = k(f, wa(0, "win"), 10);
  const grow = [wa(0, "comfort"), wa(0, "first")].map((a) => interpolate(f, [a, a + 18], [0, 1], { ...clamp, easing: easeOut }));
  const gap1 = k(f, wa(0, "forty") + 10);
  const elo = k(f, wa(1, "elo"));
  const exAt = wa(1, "worked");
  const ex = [k(f, exAt, 14), k(f, exAt + 8, 14)];
  const card = [k(f, wa(1, "only")), k(f, wa(1, "only") + 8)];
  const shrink = interpolate(f, [wa(1, "eight"), wa(1, "two") + 4], [0, 1], { ...clamp, easing: easeOut });
  const gap = 8.1 - (8.1 - 2.3) * shrink;
  const ci = k(f, wa(1, "two") + 8);
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="COMFORT PICKS VS FIRST TIMERS" sub="ALL LAST PICKS 2017-2026, BY GAMES ON THE CHAMPION BEFORE" o={head} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g opacity={axis}>
          {[0, 10, 20, 30, 40, 50, 60].map((v) => (
            <g key={v}>
              <line x1={AX} x2={BX[1] + BW + 40} y1={Y(v)} y2={Y(v)} stroke={INK} strokeOpacity={v === 0 ? 0.8 : 0.1} strokeWidth={v === 0 ? 3 : 2} />
              <text x={AX - 16} y={Y(v) + 11} textAnchor="end" fontFamily={BEBAS} fontSize={32} fill={MUTE}>{v}%</text>
            </g>))}
          <text transform={`translate(${AX - 92} ${Y(30)}) rotate(-90)`} textAnchor="middle" fontFamily={BEBAS} fontSize={34} letterSpacing={2} fill={MUTE}>WIN RATE</text>
        </g>
        {B.map((b, i) => {
          const h = b.wr * PP * grow[i];
          return (
            <g key={i}>
              {/* Elo expectation: a dashed outline to the expected win rate, the shortfall hatched */}
              <rect x={BX[i] - 6} y={Y(b.ex)} width={BW + 12} height={b.ex * PP} fill="none" stroke={TEAL} strokeWidth={3} strokeDasharray="12 8" opacity={ex[i]} />
              <rect x={BX[i]} y={BASE - h} width={BW} height={h} fill={b.col} />
              <rect x={BX[i]} y={Y(b.ex)} width={BW} height={(b.ex - b.wr) * PP} fill={RED} opacity={0.55 * card[i]} />
            </g>
          );
        })}
      </svg>
      {B.map((b, i) => (
        <React.Fragment key={i}>
          <div style={{ position: "absolute", left: BX[i], width: BW, top: Y(b.wr) + 18, textAlign: "center", fontFamily: BEBAS, fontSize: 84, color: "#1B1E25", opacity: k(f, (i ? wa(0, "first") : wa(0, "comfort")) + 12, 6) }}>{b.wr.toFixed(1)}%</div>
          <div style={{ position: "absolute", left: BX[i] - 40, width: BW + 80, top: BASE + 14, textAlign: "center", opacity: axis }}>
            <div style={{ fontFamily: BEBAS, fontSize: 40, letterSpacing: 1.5, color: INK, lineHeight: 1 }}>{b.name}</div>
            <div style={{ fontFamily: BEBAS, fontSize: 26, letterSpacing: 1.5, color: MUTE }}>{b.sub} · {b.n}</div>
          </div>
          <div style={{ position: "absolute", left: BX[i] - 40, width: BW + 80, top: Y(b.ex) - 48, textAlign: "center", fontFamily: BEBAS, fontSize: 34, letterSpacing: 1, color: TEAL, opacity: ex[i] }}>ELO EXPECTED {b.ex.toFixed(1)}%</div>
        </React.Fragment>
      ))}
      {/* right: Jxmy's expectation-vs-performance cards, then the gap */}
      <div style={{ position: "absolute", left: 1170, width: 640, top: 210, opacity: elo }}>
        <div style={{ fontFamily: BEBAS, fontSize: 30, letterSpacing: 2, color: MUTE, marginBottom: 14 }}>ELO: EACH TEAM'S WIN CHANCE BEFORE THE GAME</div>
        {B.map((b, i) => (
          <div key={i} style={{ background: "rgba(242,242,238,0.06)", padding: "14px 24px", marginBottom: 16, opacity: card[i], transform: `translateX(${(1 - card[i]) * 20}px)` }}>
            <div style={{ fontFamily: BEBAS, fontSize: 30, letterSpacing: 1.5, color: MUTE }}>{b.name} · EXPECTED → ACTUAL</div>
            <div style={{ fontFamily: BEBAS, fontSize: 72, lineHeight: 1, color: INK }}>
              {b.ex.toFixed(1)} <span style={{ color: MUTE }}>→</span> {b.wr.toFixed(1)} <span style={{ fontSize: 48, color: RED }}>({b.d})</span>
            </div>
          </div>
        ))}
      </div>
      <div style={{ position: "absolute", left: 1170, width: 640, top: 600, opacity: gap1 }}>
        <div style={{ fontFamily: BEBAS, fontSize: 34, letterSpacing: 2, color: MUTE }}>{shrink > 0.5 ? "GAP AFTER TEAM STRENGTH" : "WIN RATE GAP"}</div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 20 }}>
          <div style={{ fontFamily: BEBAS, fontSize: 170, lineHeight: 0.95, color: shrink > 0.98 ? TEAL : INK }}>{gap.toFixed(1)}</div>
          <div style={{ fontFamily: BEBAS, fontSize: 54, color: shrink > 0.98 ? TEAL : INK }}>POINTS</div>
          {shrink > 0 && <div style={{ fontFamily: BEBAS, fontSize: 54, color: MUTE, textDecoration: "line-through", opacity: Math.min(1, shrink * 3) }}>8.1</div>}
        </div>
        <div style={{ fontFamily: BEBAS, fontSize: 30, letterSpacing: 1.5, color: MUTE, opacity: ci }}>95% RANGE 0.8 TO 3.8 POINTS</div>
      </div>
      <Src text="LEAGUEPEDIA · 19,499 LAST PICKS · ELO: OUR MODEL (K 28)" o={head} top={172} />
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
