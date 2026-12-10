// Line 52: a real counter pick wins the lane (+53 gold at 15) but not the game (-0.3 points against Elo expectation).
// Restyled 1 Dec 22:40 to the Jxmy kit (jx.tsx): Oswald type, Jxmy title box, colours by meaning.
// Reference: Jxmy "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I) g04 and g06, 4:30-5:26: big
// record numbers with small labels under them, counting up, two side by side
// (video-research/jxmy-graphs/videos/4lbvnNVGd-I/graphs/g06_record-counter_as-scaled-to-82-games/). Ours puts the 95%
// range under each number as a short bar against zero, so "no change" can be seen, not just read.
// Data: analysis/lastpick/results.json and REPORT.md. Counter = matchup edge +5 points or more (the champion's record into
// that exact enemy champion in other pro games, shrunk toward 50%); countered = -5 or worse. Lane: gold vs own usual at
// 15, counter minus countered, +53 (9 to 99), 2,868 vs 2,354 picks. Game: wins above Elo expectation, -0.3 points
// (-2.7 to +1.7), 3,801 vs 3,090 picks.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, DARK, GREY, INK, MUTE, Subs, TEAL, TitleTag, clamp, easeOut, k, voClock } from "./lk";
import { JX, OSW } from "./jx";

const IDS = ["52"];
const CK = voClock(IDS);
const T = CK.texts;
export const L52_DUR = CK.dur + 24;

const Range: React.FC<{ m: number; lo: number; hi: number; min: number; max: number; col: string; o: number; unit: string }> = ({ m, lo, hi, min, max, col, o, unit }) => {
  const W = 560, x = (v: number) => ((v - min) / (max - min)) * W;
  return (
    <svg width={W + 40} height={150} style={{ display: "block", margin: "26px auto 0", opacity: o, overflow: "visible" }}>
      <g transform="translate(20 0)">
        <line x1={0} x2={W} y1={44} y2={44} stroke={INK} strokeOpacity={0.15} strokeWidth={2} />
        <line x1={x(0)} x2={x(0)} y1={10} y2={78} stroke={INK} strokeOpacity={0.7} strokeWidth={3} strokeDasharray="8 6" />
        <text x={x(0)} y={104} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={26} fill={MUTE}>0 = NO EFFECT</text>
        <rect x={x(lo)} y={32} width={x(hi) - x(lo)} height={24} rx={12} fill={col} opacity={0.45} />
        <circle cx={x(m)} cy={44} r={13} fill={col} />
        <text x={x(lo)} y={22} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={26} fill={MUTE}>{lo > 0 ? "+" : "−"}{Math.abs(lo)}</text>
        <text x={x(hi)} y={22} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={26} fill={MUTE}>{hi > 0 ? "+" : "−"}{Math.abs(hi)}</text>
        <text x={W / 2} y={140} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={24} fill={MUTE}>LIKELY RANGE, {unit}</text>
      </g>
    </svg>
  );
};

export const CounterPick: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CK;
  const head = k(f, 0, 10);
  const a0 = wa(0, "fifty") - 4;
  const lane = interpolate(f, [a0, a0 + 24], [0, 53], { ...clamp, easing: easeOut });
  const l = k(f, a0 - 4);
  const g = k(f, wa(0, "change"));
  const game = interpolate(f, [wa(0, "change"), wa(0, "change") + 18], [0, -0.3], { ...clamp, easing: easeOut });
  const none = k(f, wa(0, "all"));
  const Panel: React.FC<{ x: number; o: number; label: string; value: string; unit: string; col: string; sub: string; children?: React.ReactNode }> = ({ x, o, label, value, unit, col, sub: s, children }) => (
    <div style={{ position: "absolute", left: x, width: 760, top: 250, textAlign: "center", opacity: o, transform: `translateY(${(1 - o) * 14}px)` }}>
      <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 2, color: MUTE }}>{label}</div>
      <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 250, lineHeight: 0.92, color: col }}>{value}<span style={{ fontSize: 80, marginLeft: 16 }}>{unit}</span></div>
      <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 30, letterSpacing: 1.5, color: MUTE }}>{s}</div>
      {children}
    </div>
  );
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="COUNTER PICKS" sub="LAST PICKS INTO A MATCHUP THEY USUALLY WIN, VS ONE THEY USUALLY LOSE" o={head} />
      <Panel x={160} o={l} label="IN LANE, AT 15 MINUTES" value={"+" + Math.round(lane)} unit="GOLD" col={JX.good} sub="AGAINST THE ENEMY LANER · 2,868 VS 2,354 PICKS">
        <Range m={53} lo={9} hi={99} min={-40} max={120} col={JX.good} o={k(f, a0 + 20)} unit="GOLD" />
      </Panel>
      <div style={{ position: "absolute", left: 958, top: 280, width: 3, height: 470, background: INK, opacity: 0.15 * g }} />
      <Panel x={1000} o={g} label="WHO WINS THE GAME" value={(game < -0.05 ? "−" : "") + Math.abs(game).toFixed(1)} unit="POINTS" col={GREY} sub="WINS ABOVE ELO EXPECTATION · 3,801 VS 3,090 PICKS">
        <Range m={-0.3} lo={-2.7} hi={1.7} min={-6} max={6} col={GREY} o={k(f, wa(0, "change") + 16)} unit="POINTS" />
      </Panel>
      <div style={{ position: "absolute", left: 1000, width: 760, top: 770, textAlign: "center", opacity: none }}>
        <span style={{ background: INK, color: DARK, fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 2, padding: "2px 16px" }}>NO CHANGE</span>
      </div>
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
