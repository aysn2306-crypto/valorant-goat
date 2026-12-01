// Lines 45-46 in the Jxmy-style sample (ay 1 Dec 21:55). Same data and timing as EloGap.tsx; style from src/g3/jx.tsx.
// Panel A reference: Jxmy eatF7QHwga4 g08 "Wins contributed" (pill bars with gradient, badge + number in the top, side
// panel of cards). Panel B reference: same video g07 "Expectation vs performance" (slope lines coloured by how each did,
// badges at both ends, side panel of cards).
// Data: analysis/lastpick/results.json (see EloGap.tsx header).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Concrete, Subs, clamp, easeOut, k, voClock } from "./lk";
import { Badge, Corners, INTER, JTitle, JX, OSW, PillBar, SidePanel, Tiny } from "./jx";

const IDS = ["45", "46"];
const CK = voClock(IDS);
const T = CK.texts;
export const L45_46J_DUR = CK.dur + 24;

const G = [
  { name: "COMFORT PICKS", sub: "10+ GAMES ON IT BEFORE", glyph: "10+", n: "7,552", wr: 50.5, ex: 53.1, d: "−2.6", col: JX.gold, line: JX.meh },
  { name: "FIRST TIMERS", sub: "0-2 GAMES ON IT BEFORE", glyph: "NEW", n: "6,485", wr: 42.4, ex: 47.3, d: "−4.8", col: JX.blue, line: JX.bad },
];

// panel A
const BASE = 840, PP = 10.6, AX0 = 250, AX1 = 1180, BX = [420, 800], BW = 200;
const YA = (v: number) => BASE - v * PP;
// panel B
const XL = 300, XR = 1150, YT = 250, YB = 880, VLO = 40, VHI = 56;
const YB_ = (v: number) => YB - ((v - VLO) / (VHI - VLO)) * (YB - YT);
const PX = 1320, PW = 520;

const Card: React.FC<{ y: number; o: number; children: React.ReactNode }> = ({ y, o, children }) => (
  <div style={{ position: "absolute", left: PX + 30, width: PW - 60, top: y, opacity: o, transform: `translateX(${(1 - o) * 18}px)`, textAlign: "center" }}>{children}</div>
);

export const EloGapJx: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa, starts } = CK;
  const sw = starts[1] - 2;
  const aOut = interpolate(f, [sw, sw + 6], [1, 0], clamp);
  const bIn = k(f, sw + 4, 10);

  const headA = k(f, 0, 10);
  const cueA = [wa(0, "comfort"), wa(0, "first")];
  const grow = cueA.map((a) => interpolate(f, [a, a + 20], [0, 1], { ...clamp, easing: easeOut }));
  const num = cueA.map((a) => k(f, a + 14, 8));
  const gapA = k(f, wa(0, "forty") + 12);

  const exC = [k(f, wa(1, "elo") + 6, 12), k(f, wa(1, "elo") + 14, 12)];
  const lineC = [wa(1, "added"), wa(1, "added") + 10].map((a) => interpolate(f, [a, a + 20], [0, 1], { ...clamp, easing: easeOut }));
  const endC = [k(f, wa(1, "added") + 20), k(f, wa(1, "added") + 30)];
  const row1 = k(f, wa(1, "eight"));
  const row2 = k(f, wa(1, "two"));
  const bar2 = interpolate(f, [wa(1, "two"), wa(1, "two") + 18], [0, 1], { ...clamp, easing: easeOut });

  return (
    <AbsoluteFill>
      <Concrete />
      <Corners />
      {/* ---------- PANEL A ---------- */}
      {aOut > 0 && (
        <AbsoluteFill style={{ opacity: aOut }}>
          <JTitle title="COMFORT PICKS VS FIRST TIMERS" sub="WIN RATE OF EVERY LAST PICK, 2017-2026" o={headA} />
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
            {[0, 10, 20, 30, 40, 50, 60].map((v) => (
              <g key={v} opacity={headA}>
                <line x1={AX0} x2={AX1} y1={YA(v)} y2={YA(v)} stroke="#fff" strokeOpacity={v === 0 ? 0.5 : 0.06} strokeWidth={2} />
                <text x={AX0 - 16} y={YA(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v}</text>
              </g>))}
            <text transform={`translate(${AX0 - 70} ${YA(30)}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={20} letterSpacing={1} fill={JX.mute} opacity={headA}>WIN RATE (%)</text>
          </svg>
          {G.map((g, i) => {
            const h = g.wr * PP * grow[i];
            const top = BASE - h;
            return (
              <React.Fragment key={i}>
                <PillBar x={BX[i]} base={BASE} w={BW} h={h} col={g.col} />
                <Badge x={BX[i] + BW / 2} y={top + 72} r={50} col={g.col} text={g.glyph} s={num[i]} />
                <div style={{ position: "absolute", left: BX[i], width: BW, top: top + 132, textAlign: "center", opacity: num[i] }}>
                  <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 84, lineHeight: 1, color: JX.ink }}>{g.wr.toFixed(1)}</div>
                  <Tiny size={18}>WIN RATE %</Tiny>
                </div>
                <div style={{ position: "absolute", left: BX[i] - 60, width: BW + 120, top: BASE + 14, textAlign: "center", opacity: headA }}>
                  <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 1.5, color: JX.ink, lineHeight: 1.1 }}>{g.name}</div>
                  <Tiny size={15} col={JX.mute}>{g.sub}</Tiny>
                </div>
              </React.Fragment>
            );
          })}
          <SidePanel x={PX} y={170} w={PW} h={740} o={headA} />
          {G.map((g, i) => (
            <Card key={i} y={210 + i * 220} o={num[i]}>
              <div style={{ position: "relative", height: 96 }}><Badge x={(PW - 60) / 2} y={46} r={44} col={g.col} text={g.glyph} /></div>
              <Tiny size={16} col={JX.mute}>{g.name} · LAST PICKS</Tiny>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, lineHeight: 1.05, color: JX.ink }}>{g.n}</div>
            </Card>
          ))}
          <Card y={680} o={gapA}>
            <Tiny size={16} col={JX.mute}>COMFORT PICKS AHEAD BY</Tiny>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 120, lineHeight: 1, color: JX.gold }}>8.1<span style={{ fontSize: 44, marginLeft: 10 }}>POINTS</span></div>
          </Card>
        </AbsoluteFill>
      )}

      {/* ---------- PANEL B ---------- */}
      {bIn > 0 && (
        <AbsoluteFill style={{ opacity: bIn }}>
          <JTitle title="EXPECTATION VS PERFORMANCE" sub="ELO WIN CHANCE BEFORE THE GAME VS WHAT ACTUALLY HAPPENED" o={1} />
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
            {[40, 42, 44, 46, 48, 50, 52, 54, 56].map((v) => (
              <g key={v}>
                <line x1={XL} x2={XR} y1={YB_(v)} y2={YB_(v)} stroke="#fff" strokeOpacity={0.06} strokeWidth={2} />
                <text x={XL - 60} y={YB_(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v}</text>
                <text x={XR + 60} y={YB_(v) + 7} textAnchor="start" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v}</text>
              </g>))}
            <text transform={`translate(${XL - 120} ${(YT + YB) / 2}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={20} letterSpacing={1} fill={JX.mute}>ELO EXPECTED WIN RATE (%)</text>
            <text transform={`translate(${XR + 120} ${(YT + YB) / 2}) rotate(90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={20} letterSpacing={1} fill={JX.mute}>ACTUAL WIN RATE (%)</text>
            {G.map((g, i) => {
              const t = lineC[i];
              const x2 = XL + (XR - XL) * t, y2 = YB_(g.ex) + (YB_(g.wr) - YB_(g.ex)) * t;
              const cx = (XL + x2) / 2;
              return t > 0 ? <path key={i} d={`M ${XL} ${YB_(g.ex)} C ${cx} ${YB_(g.ex)}, ${cx} ${y2}, ${x2} ${y2}`} stroke={g.line} strokeOpacity={0.9} strokeWidth={8} fill="none" strokeLinecap="round" /> : null;
            })}
          </svg>
          {G.map((g, i) => (
            <React.Fragment key={i}>
              <Badge x={XL} y={YB_(g.ex)} r={36} col={g.col} text={g.glyph} s={exC[i]} />
              <div style={{ position: "absolute", left: XL + 50, top: YB_(g.ex) - 74, opacity: exC[i] }}>
                <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 48, color: JX.ink }}>{g.ex.toFixed(1)}</span>
                <span style={{ fontFamily: INTER, fontWeight: 800, fontSize: 17, color: g.col, marginLeft: 12 }}>{g.name}</span>
              </div>
              <Badge x={XR} y={YB_(g.wr)} r={36} col={g.col} text={g.glyph} s={endC[i]} />
              <div style={{ position: "absolute", left: XR - 360, width: 310, textAlign: "right", top: YB_(g.wr) + (i ? 22 : -78), opacity: endC[i] }}>
                <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 48, color: JX.ink }}>{g.wr.toFixed(1)}</span>
                <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 38, color: g.line, marginLeft: 12 }}>({g.d})</span>
              </div>
            </React.Fragment>
          ))}
          <SidePanel x={PX + 40} y={250} w={PW - 40} h={630} />
          <Card y={300} o={row1}>
            <Tiny size={16} col={JX.mute}>GAP IN WIN RATE</Tiny>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 20, marginTop: 6 }}>
              <div style={{ width: 8.1 * 34, height: 46, borderRadius: 23, background: `linear-gradient(90deg, ${JX.grey}30, ${JX.grey})` }} />
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 84, lineHeight: 1, color: JX.ink }}>8.1</div>
            </div>
          </Card>
          <Card y={520} o={row2}>
            <Tiny size={16} col={JX.mute}>GAP ONCE TEAM STRENGTH IS TAKEN OUT</Tiny>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 20, marginTop: 6 }}>
              <div style={{ width: Math.max(46, 2.3 * 34 * bar2), height: 46, borderRadius: 23, background: `linear-gradient(90deg, ${JX.good}30, ${JX.good})` }} />
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 1, color: JX.good }}>2.3</div>
            </div>
            <Tiny size={16} col={JX.mute} style={{ marginTop: 8 }}>POINTS · LIKELY RANGE 0.8 TO 3.8</Tiny>
          </Card>
        </AbsoluteFill>
      )}
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
