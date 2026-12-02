// Line 47: judge the pick in its own lane. Gold at 15 minutes against the enemy laner, compared with that player's own
// usual, by how many stage games he had on the champion before the last pick.
// Restyled 1 Dec 22:40 to the Jxmy kit (jx.tsx): Oswald type, Jxmy title box, colours by meaning.
// Reference: Jxmy "NBA Myths We All Believed Were True" (E-F0qcmdWRA) g05, 7:04-7:14, "The hot hand effect": a line drawn
// point by point across a few categories on the x axis, each point labelled with its value
// (video-research/jxmy-graphs/videos/E-F0qcmdWRA/graphs/g05_line-chart_hot-hand-effect-lines/). Ours adds a 95% range
// on every point (ay 19:58: real methods, CIs). Line build as in the League video's KillsLine.
// Data: analysis/lastpick/curve_all.csv and lastpicks_full.csv (14,678 last picks with 15-minute numbers; ranges
// bootstrapped, 1,000 resamples): 0 games -111 (-146 to -79), 1-2 -87, 3-5 -30, 6-10 -73, 11-20 -59, 21-40 -34, 41+ +6.
// All picks with 3+ games before: -45 (9,761 picks), the "about half" of line 47.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, INK, MUTE, Subs, TEAL, TitleTag, clamp, easeOut, k, voClock } from "./lk";
import { Face, JX, OSW, Tiny } from "./jx";

const IDS = ["47"];
const CK = voClock(IDS);
const T = CK.texts;
export const L47_DUR = CK.dur + 30;

const P = [
  { x: "0", n: 2425, m: -110.6, lo: -145.5, hi: -78.7 },
  { x: "1-2", n: 2492, m: -86.8, lo: -118.9, hi: -54.2 },
  { x: "3-5", n: 2211, m: -30.1, lo: -63.1, hi: 5.6 },
  { x: "6-10", n: 2341, m: -73.4, lo: -104.0, hi: -41.0 },
  { x: "11-20", n: 2506, m: -58.9, lo: -90.6, hi: -28.1 },
  { x: "21-40", n: 1843, m: -34.0, lo: -68.6, hi: 1.1 },
  { x: "41+", n: 860, m: 6.4, lo: -45.1, hi: 53.5 },
];
const L = 330, R = 1640, TOPV = 60, BOTV = -160, YT = 250, YB = 790;
const X = (i: number) => L + 60 + (i * (R - L - 120)) / (P.length - 1);
const Y = (v: number) => YT + ((TOPV - v) / (TOPV - BOTV)) * (YB - YT);

export const LaneCurve: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa, end } = CK;
  const head = k(f, 0, 10);
  const lane = k(f, wa(0, "lane"));
  const a0 = wa(0, "few");
  const ptAt = [wa(0, "first"), a0 - 8, a0, a0 + 5, a0 + 10, a0 + 15, a0 + 20];
  const ptK = ptAt.map((a) => k(f, a, 10));
  // the line grows from point to point as each lands
  const seg = (i: number) => interpolate(f, [ptAt[i + 1] - 8, ptAt[i + 1]], [0, 1], { ...clamp, easing: easeOut });
  const lab0 = k(f, wa(0, "hundred"));
  const half = k(f, wa(0, "half"));
  const zero = k(f, wa(0, "normally"));
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="WHAT A FIRST TIME COSTS IN LANE" sub="GOLD AT 15 MIN AGAINST THE ENEMY LANER, VS THAT PLAYER'S OWN USUAL" o={head} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[50, 0, -50, -100, -150].map((v) => (
          <g key={v} opacity={head}>
            <line x1={L} x2={R} y1={Y(v)} y2={Y(v)} stroke={INK} strokeOpacity={v === 0 ? 0 : 0.1} strokeWidth={2} />
            <text x={L - 18} y={Y(v) + 11} textAnchor="end" fontFamily={OSW} fontWeight={700} fontSize={32} fill={MUTE}>{v > 0 ? "+" + v : v}</text>
          </g>))}
        <text transform={`translate(${L - 110} ${Y(-50)}) rotate(-90)`} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={32} letterSpacing={2} fill={MUTE} opacity={head}>GOLD VS OWN USUAL</text>
        {/* the player's own usual */}
        <line x1={L} x2={R} y1={Y(0)} y2={Y(0)} stroke={INK} strokeOpacity={0.35 + 0.45 * zero} strokeWidth={3} strokeDasharray="14 10" />
        <text x={L + 6} y={Y(0) - 14} textAnchor="start" fontFamily={OSW} fontWeight={700} fontSize={34} letterSpacing={1.5} fill={INK} opacity={zero}>THE PLAYER'S OWN USUAL</text>
        {/* x axis */}
        {P.map((p, i) => (
          <g key={i} opacity={head}>
            <text x={X(i)} y={YB + 50} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={40} fill={INK}>{p.x}</text>
            <text x={X(i)} y={YB + 82} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={24} fill={MUTE}>{p.n.toLocaleString("en-US")} PICKS</text>
          </g>))}
        <text x={(L + R) / 2} y={YB + 128} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={32} letterSpacing={2} fill={MUTE} opacity={head}>STAGE GAMES ON THE CHAMPION BEFORE THE LAST PICK</text>
        {/* after a few games: the average of every last pick with 3+ games on the champion before (9,761 picks): -45 */}
        <g opacity={half}>
          <line x1={X(2) - 30} x2={X(6) + 30} y1={Y(-45.4)} y2={Y(-45.4)} stroke={JX.blue} strokeWidth={4} strokeDasharray="16 10" />
          <text x={X(0) - 20} y={Y(30)} fontFamily={OSW} fontWeight={700} fontSize={40} fill={JX.blue}>3+ GAMES ON IT: ABOUT HALF THE GAP</text>
        </g>
        {/* line segments */}
        {P.slice(0, -1).map((p, i) => {
          const t = seg(i);
          return <line key={i} x1={X(i)} y1={Y(p.m)} x2={X(i) + (X(i + 1) - X(i)) * t} y2={Y(p.m) + (Y(P[i + 1].m) - Y(p.m)) * t} stroke={INK} strokeWidth={6} strokeLinecap="round" opacity={t > 0 ? 1 : 0} />;
        })}
        {/* points with their 95% range */}
        {P.map((p, i) => {
          const o = ptK[i];
          const lit = i === 0;
          return (
            <g key={i} opacity={o}>
              <circle cx={X(i)} cy={Y(p.m)} r={(lit ? 14 : 10) * (0.6 + 0.4 * o)} fill={lit ? JX.bad : INK} />
              {!lit && <text x={X(i) + 22} y={Y(p.m) + (i < P.length - 1 && P[i + 1].m < p.m ? -16 : i === P.length - 1 ? 12 : 44)} fontFamily={OSW} fontWeight={700} fontSize={lit ? 44 : 34} fill={lit ? JX.good : INK}>{p.m > 0 ? "+" : "−"}{Math.abs(Math.round(p.m))}</text>}
            </g>
          );
        })}
      </svg>
      {/* notes on the two narrated points */}
      <div style={{ position: "absolute", left: X(0) + 30, top: Y(-111) + 8, fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.bad, opacity: lab0, letterSpacing: 1 }}>FIRST TIME: −111 GOLD</div>
      {/* draft 6 (ay n35): no whiskers; two real first times on the curve */}
      {[{ i: 0, src: "knight.png", col: JX.blue, t: "KNIGHT · MEL" }, { i: 1, src: "chovy.png", col: JX.gold, t: "CHOVY · CASSIOPEIA" }].map((q, j) => {
        const o = k(f, ptAt[q.i] + 12, 10), cy = Y(P[q.i].m) - (q.i ? 84 : 100);
        return (
          <React.Fragment key={j}>
            <Face x={X(q.i)} y={cy} r={40} col={q.col} src={q.src} s={o} />
            <div style={{ position: "absolute", left: q.i ? X(q.i) - 130 : X(q.i) - 50, width: 260, textAlign: q.i ? "center" : "left", top: cy - 74, opacity: o }}><Tiny size={18}>{q.t}</Tiny></div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
