// Voice lines m54-m55: momentum against Elo. 0-2 down teams come back 7.7% of the time against 6.9% expected; teams that
// blew a 2-0 lead win game 5 50.0% of the time against 48.6% expected. Both lines are nearly flat.
// Reference: Jxmy "The MVP Race Makes No Sense" (eatF7QHwga4) g07, 7:20-7:40, "Expectation vs performance": a slope chart
// from the expected value (left axis) to the actual (right axis), with cards on the right reading expected → actual
// (difference) (video-research/jxmy-graphs/videos/eatF7QHwga4/graphs/g07_line-chart_expectation-vs-performance/).
// Data: analysis/lastpick/momentum_results.json (momentum.py, 1 Dec 20:45): 1,312 best-of-fives, major leagues, Worlds and
// MSI, 2014-2026, Elo as in the last-pick study. 0-2 comebacks: 742 series, 7.7% actual vs 6.9% expected (difference
// -1.0 to +2.7). 2-0 then 2-2: 114 series, the team that blew it wins game 5 50.0% vs 48.6% (-8.1 to +10.7).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, GREY, INK, MUTE, Src, Subs, TEAL, TitleTag, clamp, easeOut, k, voClock } from "./lk";

const IDS = ["m54", "m55"];
const CK = voClock(IDS);
const T = CK.texts;
export const M54_55_DUR = CK.dur + 30;
export const M54_55_STARTS = CK.starts;

const S = [
  { name: "0-2 DOWN, COME BACK TO WIN", n: "742 SERIES", ex: 6.9, ac: 7.7, d: "+0.8", ci: "−1.0 TO +2.7" },
  { name: "2-0 UP, PEGGED BACK TO 2-2: WIN GAME 5", n: "114 SERIES", ex: 48.6, ac: 50.0, d: "+1.4", ci: "−8.1 TO +10.7" },
];
const XL = 380, XR = 1060, YT = 230, YB = 820, VMAX = 60;
const Y = (v: number) => YB - (v / VMAX) * (YB - YT);

export const Momentum: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CK;
  const head = k(f, 0, 10);
  const cue = [
    { ac: wa(0, "seven"), ex: wa(0, "expect"), d: wa(0, "collapse") },
    { name: wa(1, "two"), ac: wa(1, "half") - 4, ex: wa(1, "forty"), d: wa(1, "nine") + 6 },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="DOES MOMENTUM CHANGE WHO WINS?" sub="BEST-OF-FIVES 2014-2026: WHAT ELO EXPECTED VS WHAT HAPPENED" o={head} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[0, 10, 20, 30, 40, 50, 60].map((v) => (
          <g key={v} opacity={head}>
            <line x1={XL} x2={XR} y1={Y(v)} y2={Y(v)} stroke={INK} strokeOpacity={v === 0 ? 0.6 : 0.1} strokeWidth={2} />
            <text x={XL - 20} y={Y(v) + 11} textAnchor="end" fontFamily={BEBAS} fontSize={30} fill={MUTE}>{v}%</text>
            <text x={XR + 20} y={Y(v) + 11} textAnchor="start" fontFamily={BEBAS} fontSize={30} fill={MUTE}>{v}%</text>
          </g>))}
        <line x1={XL} x2={XL} y1={YT - 10} y2={YB} stroke={INK} strokeOpacity={0.5} strokeWidth={3} opacity={head} />
        <line x1={XR} x2={XR} y1={YT - 10} y2={YB} stroke={INK} strokeOpacity={0.5} strokeWidth={3} opacity={head} />
        <text x={XL} y={YB + 50} textAnchor="middle" fontFamily={BEBAS} fontSize={36} letterSpacing={1.5} fill={INK} opacity={head}>ELO EXPECTED</text>
        <text x={XR} y={YB + 50} textAnchor="middle" fontFamily={BEBAS} fontSize={36} letterSpacing={1.5} fill={INK} opacity={head}>ACTUAL</text>
        {S.map((s, i) => {
          const a = k(f, cue[i].ac), e = k(f, cue[i].ex);
          const line = interpolate(f, [cue[i].ex, cue[i].ex + 16], [0, 1], { ...clamp, easing: easeOut });
          const col = i === 0 ? INK : TEAL;
          return (
            <g key={i}>
              <line x1={XR - (XR - XL) * line} y1={Y(s.ac) + (Y(s.ex) - Y(s.ac)) * line} x2={XR} y2={Y(s.ac)} stroke={col} strokeWidth={6} opacity={line > 0 ? 1 : 0} strokeLinecap="round" />
              <circle cx={XR} cy={Y(s.ac)} r={14 * a} fill={col} />
              <circle cx={XL} cy={Y(s.ex)} r={14 * e} fill={col} />
              <text x={XR - 26} y={Y(s.ac) - 22} textAnchor="end" fontFamily={BEBAS} fontSize={46} fill={col} opacity={a}>{s.ac.toFixed(1)}%</text>
              <text x={XL + 26} y={Y(s.ex) - 22} textAnchor="start" fontFamily={BEBAS} fontSize={46} fill={col} opacity={e}>{s.ex.toFixed(1)}%</text>
            </g>
          );
        })}
      </svg>
      {/* cards, as in the reference */}
      {S.map((s, i) => {
        const o = k(f, i === 0 ? cue[0].ac : cue[1].name), e = k(f, cue[i].ex), d = k(f, cue[i].d);
        const col = i === 0 ? INK : TEAL;
        return (
          <div key={i} style={{ position: "absolute", left: 1240, width: 580, top: 250 + i * 290, background: "rgba(242,242,238,0.06)", padding: "18px 26px", opacity: o, transform: `translateX(${(1 - o) * 20}px)` }}>
            <div style={{ fontFamily: BEBAS, fontSize: 34, letterSpacing: 1.5, color: col, lineHeight: 1.05 }}>{s.name}</div>
            <div style={{ fontFamily: BEBAS, fontSize: 26, letterSpacing: 1.5, color: MUTE }}>{s.n} · EXPECTED → ACTUAL</div>
            <div style={{ fontFamily: BEBAS, fontSize: 84, lineHeight: 1, color: INK }}>
              <span style={{ opacity: e }}>{s.ex.toFixed(1)} <span style={{ color: MUTE }}>→</span></span> {s.ac.toFixed(1)}
              <span style={{ fontSize: 50, color: GREY, opacity: d, marginLeft: 12 }}>({s.d})</span>
            </div>
            <div style={{ fontFamily: BEBAS, fontSize: 28, letterSpacing: 1.5, color: MUTE, opacity: d }}>95% RANGE {s.ci} · NO REAL DIFFERENCE</div>
          </div>
        );
      })}
      <Src text="LEAGUEPEDIA · 1,312 BEST-OF-FIVES (MAJOR LEAGUES, WORLDS, MSI) · ELO: OUR MODEL" o={head} top={172} />
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
