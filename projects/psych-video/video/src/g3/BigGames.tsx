// Line 48: in game 4 or 5 of a playoff or international series, comfort picks and first timers do the same against
// their Elo expectation; the ranges are wide because there are only 595 of those picks.
// Restyled 1 Dec 22:40 to the Jxmy kit (jx.tsx): Oswald type, Jxmy title box, colours by meaning.
// Reference: Jxmy "The MVP Race Makes No Sense" (eatF7QHwga4) g09-g10, 9:10-10:40, "Teams with and without their star":
// two dots per team joined by a stem, the difference written beside it
// (video-research/jxmy-graphs/videos/eatF7QHwga4/graphs/g09_dot-plot_teams-with-without-star-build/). Ours adds the 95%
// range on each dot (ay 19:58: CIs).
// Data: analysis/lastpick/results.json + lastpicks_full.csv, wins above Elo expectation in points, bootstrapped 2,000x.
// All last picks: comfort -2.6 (-3.6 to -1.5, 7,552), first timers -4.8 (-6.0 to -3.7, 6,485), gap +2.3 (0.8 to 3.8).
// Game 4/5 of big series: comfort -1.3 (-6.1 to 3.7, 374), first timers -1.9 (-8.7 to 4.6, 221), gap +0.6 (-7.4 to 8.8).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, GREY, INK, MUTE, Subs, TEAL, TitleTag, clamp, easeOut, k, voClock } from "./lk";
import { JX, OSW } from "./jx";

const IDS = ["48"];
const CK = voClock(IDS);
const T = CK.texts;
export const L48_DUR = CK.dur + 36;

const COLS = [
  { title: "ALL LAST PICKS", sub: "14,037 PICKS", gap: "+2.3", ci: "0.8 TO 3.8", dots: [{ m: -2.6, lo: -3.6, hi: -1.5, n: "7,552" }, { m: -4.8, lo: -6.0, hi: -3.7, n: "6,485" }] },
  { title: "GAME 4 OR 5 OF A BIG SERIES", sub: "PLAYOFFS AND INTERNATIONALS · 595 PICKS", gap: "+0.6", ci: "−7.4 TO +8.8", dots: [{ m: -1.3, lo: -6.1, hi: 3.7, n: "374" }, { m: -1.9, lo: -8.7, hi: 4.6, n: "221" }] },
];
const CX = [640, 1290], DX = 80, YT = 250, PP = 36, VMAX = 6;
const Y = (v: number) => YT + (VMAX - v) * PP;

export const BigGames: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CK;
  const head = k(f, 0, 10);
  const c0 = k(f, 4, 12);
  const c1 = k(f, wa(0, "game"), 12);
  const wide = interpolate(f, [wa(0, "find") - 4, wa(0, "find") + 14], [0, 1], { ...clamp, easing: easeOut });
  const none = k(f, wa(0, "difference"));
  const colK = [c0, c1], wK = [c0, wide];
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="DOES COMFORT MATTER MORE IN BIG GAMES?" sub="WINS ABOVE ELO EXPECTATION, IN POINTS · DOT = AVERAGE, BAR = 95% RANGE" o={head} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[6, 3, 0, -3, -6, -9].map((v) => (
          <g key={v} opacity={head}>
            <line x1={330} x2={1640} y1={Y(v)} y2={Y(v)} stroke={INK} strokeOpacity={v === 0 ? 0.55 : 0.1} strokeWidth={v === 0 ? 3 : 2} strokeDasharray={v === 0 ? "14 10" : undefined} />
            <text x={312} y={Y(v) + 11} textAnchor="end" fontFamily={OSW} fontWeight={700} fontSize={32} fill={MUTE}>{v > 0 ? "+" + v : v === 0 ? "0" : "−" + -v}</text>
          </g>))}
        <text x={1640} y={Y(0) - 14} textAnchor="end" fontFamily={OSW} fontWeight={700} fontSize={30} letterSpacing={1.5} fill={INK} opacity={head}>ELO EXPECTATION</text>
        {COLS.map((c, j) => c.dots.map((d, i) => {
          const x = CX[j] + (i ? DX : -DX), col = i ? GREY : INK, w = wK[j];
          const lo = d.m + (d.lo - d.m) * w, hi = d.m + (d.hi - d.m) * w;
          return (
            <g key={j + "-" + i} opacity={colK[j]}>
              <line x1={x} x2={x} y1={Y(hi)} y2={Y(lo)} stroke={col} strokeOpacity={0.6} strokeWidth={5} />
              <line x1={x - 14} x2={x + 14} y1={Y(hi)} y2={Y(hi)} stroke={col} strokeOpacity={0.6} strokeWidth={5} />
              <line x1={x - 14} x2={x + 14} y1={Y(lo)} y2={Y(lo)} stroke={col} strokeOpacity={0.6} strokeWidth={5} />
              <circle cx={x} cy={Y(d.m)} r={15} fill={col} />
              <text x={x + (i ? 26 : -26)} y={Y(d.m) + 12} textAnchor={i ? "start" : "end"} fontFamily={OSW} fontWeight={700} fontSize={38} fill={col}>{d.m.toFixed(1).replace("-", "−")}</text>
            </g>
          );
        }))}
        {/* the stem between the two dots (Jxmy's with/without stem) */}
        {COLS.map((c, j) => (
          <line key={j} x1={CX[j] - DX} x2={CX[j] + DX} y1={Y(c.dots[0].m)} y2={Y(c.dots[1].m)} stroke={JX.good} strokeWidth={4} opacity={colK[j]} />
        ))}
      </svg>
      {COLS.map((c, j) => (
        <React.Fragment key={j}>
          <div style={{ position: "absolute", left: CX[j] - 300, width: 600, top: Y(-9) + 22, textAlign: "center", opacity: colK[j] }}>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 42, letterSpacing: 1.5, color: INK, lineHeight: 1 }}>{c.title}</div>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 26, letterSpacing: 1.5, color: MUTE }}>{c.sub}</div>
            {j === 1 && <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 2, color: JX.good, marginTop: 4, opacity: none }}>NO DIFFERENCE WE CAN SEE</div>}
          </div>
          <div style={{ position: "absolute", left: CX[j] - 300, width: 600, top: Y(6) - 44, textAlign: "center", opacity: j === 0 ? colK[0] : none }}>
            <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 52, color: JX.good }}>GAP {c.gap}</span>
            <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 32, color: MUTE, marginLeft: 14 }}>({c.ci})</span>
          </div>
        </React.Fragment>
      ))}
      {/* key */}
      <div style={{ position: "absolute", right: 110, top: 182, display: "flex", gap: 30, fontFamily: OSW, fontWeight: 700, fontSize: 28, letterSpacing: 1.5, opacity: head }}>
        <span style={{ color: INK }}>● COMFORT (10+ GAMES)</span><span style={{ color: GREY }}>● FIRST TIMERS (0-2)</span>
      </div>
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
