// Lines 45-46: win rate says comfort picks are 8.1 points better than first timers; once each game's Elo win chance
// is taken out, the gap is 2.3 points.
// Rebuilt 1 Dec 21:55 after ay's note (crossed-out 8.1, red fill and four things on one screen looked cheap and unclear).
// Two panels, never on screen together:
//  A (line 45) two win-rate bars with an 8.1-point bracket. Reference: Jxmy "This MVP Race Makes No Sense" (eatF7QHwga4)
//    g08, 8:28-8:41 "Wins contributed" (tall bars, value on top, one idea per screen).
//  B (line 46) Jxmy's "Expectation vs performance" slope, same video g07, 6:44-7:47: left axis = expected, right axis =
//    actual, one line per group; then the gap before and after, as two plain rows (no strike-through).
//    (video-research/jxmy-graphs/videos/eatF7QHwga4/graphs/).
// Data: analysis/lastpick/results.json, all last picks: comfort (10+ games on the champion before) 7,552 picks win 50.5%,
// Elo expected 53.1%; first timers (0-2 games) 6,485 picks win 42.4%, expected 47.3%. Raw gap 8.1 points (6.5 to 9.7);
// wins above expected, comfort minus first timer, +2.3 points (0.8 to 3.8). Elo: K 28, 25% pulled back each year.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, GREY, INK, MUTE, Subs, TEAL, TitleTag, clamp, easeOut, k, voClock } from "./lk";

const IDS = ["45", "46"];
const CK = voClock(IDS);
const T = CK.texts;
export const L45_46_DUR = CK.dur + 24;
export const L45_46_STARTS = CK.starts;

const B = [
  { name: "COMFORT PICKS", sub: "10+ GAMES ON IT BEFORE", wr: 50.5, ex: 53.1, d: "−2.6", col: TEAL },
  { name: "FIRST TIMERS", sub: "0-2 GAMES ON IT BEFORE", wr: 42.4, ex: 47.3, d: "−4.8", col: GREY },
];

// panel A geometry
const BASE = 830, PP = 9.4, BX = [620, 1050], BW = 250;
const YA = (v: number) => BASE - v * PP;
// panel B geometry (zoomed axis so the drops can be seen)
const XL = 330, XR = 1060, YT = 250, YB = 820, VLO = 40, VHI = 56;
const YB_ = (v: number) => YB - ((v - VLO) / (VHI - VLO)) * (YB - YT);

export const EloGap: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa, starts } = CK;
  const sw = starts[1] - 2;
  const aOut = interpolate(f, [sw, sw + 6], [1, 0], clamp);
  const bIn = k(f, sw + 4, 10);

  // A
  const headA = k(f, 0, 10);
  const grow = [wa(0, "comfort"), wa(0, "first")].map((a) => interpolate(f, [a, a + 18], [0, 1], { ...clamp, easing: easeOut }));
  const gapA = k(f, wa(0, "forty") + 12);

  // B
  const exC = [k(f, wa(1, "elo") + 6, 12), k(f, wa(1, "elo") + 14, 12)];
  const lineC = [wa(1, "added"), wa(1, "added") + 10].map((a) => interpolate(f, [a, a + 18], [0, 1], { ...clamp, easing: easeOut }));
  const dropC = [k(f, wa(1, "added") + 18), k(f, wa(1, "added") + 28)];
  const row1 = k(f, wa(1, "eight"));
  const row2 = k(f, wa(1, "two"));
  const bar2 = interpolate(f, [wa(1, "two"), wa(1, "two") + 16], [0, 1], { ...clamp, easing: easeOut });

  return (
    <AbsoluteFill>
      <Concrete />
      {/* ---------- PANEL A: the raw win rates ---------- */}
      {aOut > 0 && (
        <AbsoluteFill style={{ opacity: aOut }}>
          <TitleTag title="COMFORT PICKS VS FIRST TIMERS" sub="WIN RATE OF EVERY LAST PICK, 2017-2026" o={headA} />
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
            {[0, 10, 20, 30, 40, 50, 60].map((v) => (
              <g key={v} opacity={headA}>
                <line x1={480} x2={1440} y1={YA(v)} y2={YA(v)} stroke={INK} strokeOpacity={v === 0 ? 0.8 : 0.1} strokeWidth={v === 0 ? 3 : 2} />
                <text x={460} y={YA(v) + 11} textAnchor="end" fontFamily={BEBAS} fontSize={32} fill={MUTE}>{v}%</text>
              </g>))}
            {B.map((b, i) => {
              const h = b.wr * PP * grow[i];
              return <rect key={i} x={BX[i]} y={BASE - h} width={BW} height={h} fill={i === 0 ? INK : GREY} />;
            })}
            {/* bracket between the two bar tops */}
            <g opacity={gapA} stroke={TEAL} strokeWidth={5} fill="none">
              <path d={`M ${BX[1] + BW + 30} ${YA(50.5)} H ${BX[1] + BW + 60} V ${YA(42.4)} H ${BX[1] + BW + 30}`} />
            </g>
          </svg>
          {B.map((b, i) => (
            <React.Fragment key={i}>
              <div style={{ position: "absolute", left: BX[i], width: BW, top: YA(b.wr) - 96, textAlign: "center", fontFamily: BEBAS, fontSize: 88, lineHeight: 1, color: INK, opacity: k(f, (i ? wa(0, "first") : wa(0, "comfort")) + 12, 6) }}>{b.wr.toFixed(1)}%</div>
              <div style={{ position: "absolute", left: BX[i] - 60, width: BW + 120, top: BASE + 16, textAlign: "center", opacity: headA }}>
                <div style={{ fontFamily: BEBAS, fontSize: 42, letterSpacing: 1.5, color: INK, lineHeight: 1 }}>{b.name}</div>
                <div style={{ fontFamily: BEBAS, fontSize: 26, letterSpacing: 1.5, color: MUTE }}>{b.sub}</div>
              </div>
            </React.Fragment>
          ))}
          <div style={{ position: "absolute", left: BX[1] + BW + 84, top: (YA(50.5) + YA(42.4)) / 2 - 62, opacity: gapA, transform: `translateX(${(1 - gapA) * 16}px)` }}>
            <div style={{ fontFamily: BEBAS, fontSize: 110, lineHeight: 0.95, color: TEAL }}>8.1</div>
            <div style={{ fontFamily: BEBAS, fontSize: 34, letterSpacing: 1.5, color: TEAL }}>POINTS</div>
          </div>
        </AbsoluteFill>
      )}

      {/* ---------- PANEL B: expectation vs performance ---------- */}
      {bIn > 0 && (
        <AbsoluteFill style={{ opacity: bIn }}>
          <TitleTag title="EXPECTATION VS PERFORMANCE" sub="ELO WIN CHANCE BEFORE THE GAME VS WHAT HAPPENED" o={1} />
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
            {[40, 42, 44, 46, 48, 50, 52, 54, 56].map((v) => (
              <g key={v}>
                <line x1={XL} x2={XR} y1={YB_(v)} y2={YB_(v)} stroke={INK} strokeOpacity={0.1} strokeWidth={2} />
                <text x={XL - 20} y={YB_(v) + 11} textAnchor="end" fontFamily={BEBAS} fontSize={30} fill={MUTE}>{v}%</text>
                <text x={XR + 20} y={YB_(v) + 11} textAnchor="start" fontFamily={BEBAS} fontSize={30} fill={MUTE}>{v}%</text>
              </g>))}
            <line x1={XL} x2={XL} y1={YT - 10} y2={YB} stroke={INK} strokeOpacity={0.5} strokeWidth={3} />
            <line x1={XR} x2={XR} y1={YT - 10} y2={YB} stroke={INK} strokeOpacity={0.5} strokeWidth={3} />
            <text x={XL} y={YB + 50} textAnchor="middle" fontFamily={BEBAS} fontSize={36} letterSpacing={1.5} fill={INK}>ELO EXPECTED</text>
            <text x={XR} y={YB + 50} textAnchor="middle" fontFamily={BEBAS} fontSize={36} letterSpacing={1.5} fill={INK}>ACTUAL</text>
            {B.map((b, i) => {
              const t = lineC[i];
              const x2 = XL + (XR - XL) * t, y2 = YB_(b.ex) + (YB_(b.wr) - YB_(b.ex)) * t;
              // smooth S curve as in the reference
              const cx = (XL + x2) / 2;
              return (
                <g key={i}>
                  {t > 0 && <path d={`M ${XL} ${YB_(b.ex)} C ${cx} ${YB_(b.ex)}, ${cx} ${y2}, ${x2} ${y2}`} stroke={b.col} strokeWidth={7} fill="none" strokeLinecap="round" />}
                  <circle cx={XL} cy={YB_(b.ex)} r={15 * exC[i]} fill={b.col} />
                  <circle cx={XR} cy={YB_(b.wr)} r={15 * dropC[i]} fill={b.col} />
                </g>
              );
            })}
          </svg>
          {B.map((b, i) => (
            <React.Fragment key={i}>
              <div style={{ position: "absolute", left: XL + 30, top: YB_(b.ex) - 74, opacity: exC[i], fontFamily: BEBAS, lineHeight: 1 }}>
                <span style={{ fontSize: 50, color: b.col }}>{b.ex.toFixed(1)}%</span>
                <span style={{ fontSize: 30, letterSpacing: 1.5, color: MUTE, marginLeft: 14 }}>{b.name}</span>
              </div>
              <div style={{ position: "absolute", left: XR - 330, width: 300, textAlign: "right", top: YB_(b.wr) + (i ? 18 : -74), opacity: dropC[i], fontFamily: BEBAS, lineHeight: 1 }}>
                <span style={{ fontSize: 50, color: b.col }}>{b.wr.toFixed(1)}%</span>
                <span style={{ fontSize: 40, color: MUTE, marginLeft: 12 }}>({b.d})</span>
              </div>
            </React.Fragment>
          ))}
          {/* the gap, before and after, as two rows */}
          <div style={{ position: "absolute", left: 1260, width: 560, top: 300 }}>
            <div style={{ opacity: row1, transform: `translateX(${(1 - row1) * 16}px)` }}>
              <div style={{ fontFamily: BEBAS, fontSize: 34, letterSpacing: 1.5, color: MUTE }}>GAP IN WIN RATE</div>
              <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
                <div style={{ width: 8.1 * 40, height: 40, background: GREY }} />
                <div style={{ fontFamily: BEBAS, fontSize: 80, lineHeight: 1, color: INK }}>8.1</div>
              </div>
            </div>
            <div style={{ marginTop: 50, opacity: row2, transform: `translateX(${(1 - row2) * 16}px)` }}>
              <div style={{ fontFamily: BEBAS, fontSize: 34, letterSpacing: 1.5, color: TEAL }}>GAP ONCE TEAM STRENGTH IS TAKEN OUT</div>
              <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
                <div style={{ width: 2.3 * 40 * bar2, height: 40, background: TEAL }} />
                <div style={{ fontFamily: BEBAS, fontSize: 120, lineHeight: 1, color: TEAL }}>2.3</div>
                <div style={{ fontFamily: BEBAS, fontSize: 44, color: TEAL, alignSelf: "flex-end", marginBottom: 18 }}>POINTS</div>
              </div>
              <div style={{ fontFamily: BEBAS, fontSize: 28, letterSpacing: 1.5, color: MUTE }}>LIKELY RANGE 0.8 TO 3.8</div>
            </div>
          </div>
        </AbsoluteFill>
      )}
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
