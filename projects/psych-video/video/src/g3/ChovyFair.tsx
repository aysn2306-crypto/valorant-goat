// Lines 8c-8f: is Chovy a choker? A fair test (ay 1 Dec 22:03). Jxmy-style kit (jx.tsx).
// Data: psych-video/analysis/chovy/ (chovy_fair.py, results.json, series_*.csv): every best-of-five in LCK, LPL, LEC, LCS
// playoffs, Worlds and MSI knockouts; Elo chance per series; player level = CS/min, gold share and KDA z-scores in role and
// year, minus his own season average.
// References (video-research/jxmy-graphs/videos/):
//  8c  E-F0qcmdWRA g08 unit chart (one icon per item, a grid filling in) + eatF7QHwga4 g08 side panel of cards.
//  8d  4lbvnNVGd-I g05 diverging bars (green above zero, red below, header card per team with logo, record, big number).
//  8e  E-F0qcmdWRA g08 unit chart again, the same squares re-sorted into two groups (continuation of 8c).
//  8f  eatF7QHwga4 g08 pill bars with gradient and faces, hanging down from zero, grouped in pairs.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Concrete, Subs, clamp, easeOut, k, voClock } from "./lk";
import { Badge, Corners, Face, INTER, JTitle, JX, OSW, SidePanel, Tiny } from "./jx";
import SER from "../data/chovy_series.json";

const S = SER as { d: string; w: number; p: number; s: string; opp: string; team: string }[];
const GREEN = JX.good, RED = JX.red;
const sq = (col: string) => `linear-gradient(180deg, ${col} 0%, ${col}c0 60%, ${col}70 100%)`;

/* ------------------------------------------------ 8c ------------------------------------------------ */
const C8C = voClock(["8c"]);
export const L8C_DUR = C8C.dur + 24;
const COLS = 15, CELL = 62, GAP = 10, GX = 150, GY = 250;
export const ChovySeries: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8C;
  const head = k(f, 0, 10);
  const grid = k(f, wa(0, "every"), 12);
  const f0 = wa(0, "seventy"), f1 = wa(0, "started");
  const ex = k(f, wa(0, "expected"));
  const won = k(f, wa(0, "won"));
  return (
    <AbsoluteFill>
      <Concrete /><Corners />
      <JTitle title="EVERY BIG SERIES CHOVY HAS PLAYED" sub="75 BEST-OF-FIVES ON STAGE, 2018-2026, IN ORDER" o={head} x={150} />
      {S.map((s, i) => {
        const c = i % COLS, r = Math.floor(i / COLS);
        const t = interpolate(f, [f0 + ((f1 - f0) * i) / S.length, f0 + ((f1 - f0) * i) / S.length + 6], [0, 1], clamp);
        const col = s.w ? GREEN : RED;
        return (
          <div key={i} style={{ position: "absolute", left: GX + c * (CELL + GAP), top: GY + 90 + r * (CELL + GAP + 18), width: CELL, height: CELL, borderRadius: 10, opacity: grid,
            background: t > 0 ? sq(col) : "rgba(255,255,255,0.05)", border: t > 0 ? "none" : "2px solid rgba(255,255,255,0.12)", boxSizing: "border-box", transform: `scale(${0.85 + 0.15 * t})`,
            display: "flex", alignItems: "center", justifyContent: "center", fontFamily: OSW, fontWeight: 700, fontSize: 22, color: "#fff", textShadow: "0 1px 2px rgba(0,0,0,0.4)" }}>
            {t > 0.5 ? s.s : ""}
          </div>
        );
      })}
      <div style={{ position: "absolute", left: GX, top: GY + 90 + 5 * (CELL + GAP + 18) + 6, display: "flex", gap: 30, opacity: grid }}>
        <Tiny col={GREEN} size={18}>■ WON</Tiny><Tiny col={RED} size={18}>■ LOST</Tiny>
      </div>
      <SidePanel x={1330} y={190} w={520} h={720} o={head} />
      <Face x={1590} y={290} r={70} col={JX.gold} src="chovy.png" s={head} />
      <div style={{ position: "absolute", left: 1360, width: 460, top: 380, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 2, color: JX.ink, opacity: head }}>CHOVY</div>
      <div style={{ position: "absolute", left: 1360, width: 460, top: 470, textAlign: "center", opacity: ex, transform: `translateX(${(1 - ex) * 18}px)` }}>
        <Tiny col={JX.mute} size={18}>ELO EXPECTED SERIES WINS</Tiny>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 1, color: JX.ink }}>50.7</div>
      </div>
      <div style={{ position: "absolute", left: 1360, width: 460, top: 680, textAlign: "center", opacity: won, transform: `translateX(${(1 - won) * 18}px)` }}>
        <Tiny col={JX.mute} size={18}>SERIES ACTUALLY WON</Tiny>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 1, color: JX.gold }}>50</div>
      </div>
      <Subs show={sub} ids={["8c"]} texts={C8C.texts} clock={C8C} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ 8d ------------------------------------------------ */
const C8D = voClock(["8d"]);
export const L8D_DUR = C8D.dur + 24;
const P8D = [
  { name: "FAKER", src: "faker.png", col: JX.red, won: 84, ex: 71.1, n: 126, v: 12.9 },
  { name: "KNIGHT", src: "knight.png", col: JX.blue, won: 34, ex: 30.4, n: 44, v: 3.6 },
  { name: "CHOVY", src: "chovy.png", col: JX.gold, won: 50, ex: 50.7, n: 75, v: -0.7 },
];
const ZY = 770, PPD = 18, CX = [470, 960, 1450], BWD = 170;
export const ChovyVsGreats: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8D;
  const head = k(f, 0, 10);
  const cue = [wa(0, "faker"), wa(0, "faker") + 12, wa(0, "chovy")];
  const lit = k(f, wa(0, "opposite"));
  return (
    <AbsoluteFill>
      <Concrete /><Corners />
      <JTitle title="BIG SERIES WON ABOVE EXPECTED" sub="SERIES WON MINUS WHAT ELO EXPECTED, WHOLE CAREER" o={head} x={560} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[-5, 0, 5, 10, 15].map((v) => (
          <g key={v} opacity={head}>
            <line x1={230} x2={1700} y1={ZY - v * PPD} y2={ZY - v * PPD} stroke="#fff" strokeOpacity={v === 0 ? 0.55 : 0.06} strokeWidth={v === 0 ? 3 : 2} />
            <text x={210} y={ZY - v * PPD + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v > 0 ? `+${v}` : v}</text>
          </g>))}
        <text transform={`translate(150 ${ZY - 5 * PPD}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={18} letterSpacing={1} fill={JX.mute} opacity={head}>SERIES ABOVE EXPECTED</text>
      </svg>
      {P8D.map((p, i) => {
        const g = interpolate(f, [cue[i], cue[i] + 18], [0, 1], { ...clamp, easing: easeOut });
        const o = k(f, cue[i], 8);
        const h = Math.abs(p.v) * PPD * g;
        const up = p.v >= 0;
        const col = up ? GREEN : RED;
        const isC = p.name === "CHOVY";
        const dim = 1;
        return (
          <React.Fragment key={i}>
            {isC && <div style={{ position: "absolute", left: CX[i] - 210, top: 200, width: 420, height: ZY + 150 - 200, border: `4px solid ${JX.gold}`, borderRadius: 18, opacity: lit }} />}
            <div style={{ opacity: o * dim }}>
              <Face x={CX[i] - 120} y={290} r={56} col={p.col} src={p.src} />
              <div style={{ position: "absolute", left: CX[i] - 50, top: 240 }}>
                <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink, lineHeight: 1 }}>{p.name}</div>
                <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 38, color: JX.ink, lineHeight: 1.2 }}>{p.won} <span style={{ color: JX.mute, fontSize: 26 }}>WON</span> · {p.ex} <span style={{ color: JX.mute, fontSize: 26 }}>EXP.</span></div>
                <Tiny col={JX.mute} size={15}>{p.n} BIG SERIES</Tiny>
              </div>
              <div style={{ position: "absolute", left: CX[i] - BWD / 2, width: BWD, top: up ? ZY - h : ZY, height: Math.max(h, 4), borderRadius: up ? `${BWD / 2}px ${BWD / 2}px 0 0` : `0 0 ${Math.min(BWD / 2, h)}px ${Math.min(BWD / 2, h)}px`,
                background: up ? `linear-gradient(180deg, ${col}, ${col}50)` : `linear-gradient(0deg, ${col}, ${col}60)` }} />
              <div style={{ position: "absolute", left: CX[i] - 150, width: 300, textAlign: "center", top: up ? ZY - h - 96 : ZY + h + 10, fontFamily: OSW, fontWeight: 700, fontSize: 84, lineHeight: 1, color: up ? GREEN : RED, opacity: k(f, cue[i] + 14, 6) }}>
                {up ? "+" : "−"}{Math.abs(p.v).toFixed(1)}
              </div>
            </div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["8d"]} texts={C8D.texts} clock={C8D} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ 8e ------------------------------------------------ */
const C8E = voClock(["8e"]);
export const L8E_DUR = C8E.dur + 24;
const LOST = S.filter((s) => !s.w);
const DOG = LOST.filter((s) => s.p <= 0.5), FAV = LOST.filter((s) => s.p > 0.5);
const SQ = 100, SG = 16, GC = 5;
export const ChovyLosses: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8E;
  const head = k(f, 0, 10);
  const all = k(f, wa(0, "twenty"), 12);
  const split = interpolate(f, [wa(0, "thirteen"), wa(0, "thirteen") + 20], [0, 1], { ...clamp, easing: easeOut });
  const g5 = k(f, wa(0, "ten"), 10);
  // start: one row-block of 25 in the middle; end: two groups
  const startPos = (j: number) => ({ x: 960 - (GC * (SQ + SG)) / 2 + (j % GC) * (SQ + SG), y: 330 + Math.floor(j / GC) * (SQ + SG) });
  const endPos = (grp: number, j: number) => ({ x: (grp ? 1110 : 250) + (j % GC) * (SQ + SG), y: 400 + Math.floor(j / GC) * (SQ + SG) });
  const order = [...DOG.map((s, j) => ({ s, grp: 0, j })), ...FAV.map((s, j) => ({ s, grp: 1, j }))].sort((a, b) => a.s.d.localeCompare(b.s.d));
  const g5n = LOST.filter((s) => s.s === "2-3").length;
  return (
    <AbsoluteFill>
      <Concrete /><Corners />
      <JTitle title="CHOVY'S 25 LOST SERIES" sub="SPLIT BY WHAT ELO EXPECTED BEFORE EACH ONE" o={head} x={150} />
      {order.map(({ s, grp, j }, idx) => {
        const a = startPos(idx), b = endPos(grp, j);
        const x = a.x + (b.x - a.x) * split, y = a.y + (b.y - a.y) * split;
        const five = s.s === "2-3";
        return (
          <div key={idx} style={{ position: "absolute", left: x, top: y, width: SQ, height: SQ, borderRadius: 14, opacity: all, background: sq(RED),
            boxShadow: five ? `0 0 0 ${5 * g5}px ${JX.gold}` : "none", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff" }}>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 34, lineHeight: 1 }}>{s.s}</div>
            <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 15, opacity: 0.9 }}>{Math.round(s.p * 100)}%</div>
          </div>
        );
      })}
      {[{ x: 250, n: DOG.length, t: "EXPECTED TO LOSE", s: "THEIR ELO CHANCE WAS 50% OR LESS" }, { x: 1110, n: FAV.length, t: "EXPECTED TO WIN", s: "THEIR ELO CHANCE WAS OVER 50%" }].map((g, i) => (
        <div key={i} style={{ position: "absolute", left: g.x, top: 230, opacity: split, display: "flex", alignItems: "center", gap: 22 }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 120, lineHeight: 1, color: JX.ink }}>{g.n}</div>
          <div>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink, lineHeight: 1.05 }}>{g.t}</div>
            <Tiny col={JX.mute} size={16}>{g.s}</Tiny>
          </div>
        </div>
      ))}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 790, textAlign: "center", opacity: g5 }}>
        <span style={{ display: "inline-block", background: JX.gold, color: JX.dark, fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 1.5, padding: "6px 28px", borderRadius: 40 }}>{g5n} OF 25 WENT TO GAME 5</span>
      </div>
      <Tiny col={JX.mute} size={16} style={{ position: "absolute", left: 250, top: 870, opacity: all }}>EACH SQUARE: THE SERIES SCORE AND HIS TEAM'S ELO WIN CHANCE BEFORE IT</Tiny>
      <Subs show={sub} ids={["8e"]} texts={C8E.texts} clock={C8E} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ 8f ------------------------------------------------ */
const C8F = voClock(["8f"]);
export const L8F_DUR = C8F.dur + 24;
const B8F = [
  { grp: 0, name: "CHOVY", v: -0.49, col: JX.gold, face: "chovy.png" },
  { grp: 0, name: "HIS TEAMMATES", v: -0.28, col: JX.grey },
  { grp: 1, name: "FAKER", v: -0.23, col: JX.red, face: "faker.png" },
  { grp: 1, name: "HIS TEAMMATES", v: -0.24, col: JX.grey },
];
const Z8 = 360, PP8 = 760, BX8 = [330, 570, 1110, 1350], BW8 = 180;
export const ChovyWhenFavourite: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8F;
  const head = k(f, 0, 10);
  const cue = [wa(0, "chovy"), wa(0, "teammates"), wa(0, "faker"), wa(0, "drops")];
  return (
    <AbsoluteFill>
      <Concrete /><Corners />
      <JTitle title="WHEN THE FAVOURITE LOSES" sub="LEVEL IN BIG SERIES LOST AS FAVOURITES, AGAINST EACH PLAYER'S OWN NORMAL" o={head} x={430} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[0, -0.1, -0.2, -0.3, -0.4, -0.5].map((v) => (
          <g key={v} opacity={head}>
            <line x1={240} x2={1620} y1={Z8 - v * PP8} y2={Z8 - v * PP8} stroke="#fff" strokeOpacity={v === 0 ? 0.55 : 0.06} strokeWidth={v === 0 ? 3 : 2} />
            <text x={220} y={Z8 - v * PP8 + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v === 0 ? "0" : v.toFixed(1).replace("-", "−")}</text>
          </g>))}
        <text transform={`translate(150 ${Z8 + 0.25 * PP8}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={18} letterSpacing={1} fill={JX.mute} opacity={head}>BELOW OWN NORMAL LEVEL</text>
      </svg>
      {[{ x: 450, src: "chovy.png", col: JX.gold, t: "CHOVY'S TEAMS", n: "12 SERIES", c: cue[0] }, { x: 1230, src: "faker.png", col: JX.red, t: "FAKER'S T1", n: "19 SERIES", c: cue[2] }].map((g, i) => (
        <div key={i} style={{ position: "absolute", left: g.x - 200, width: 400, top: 225, textAlign: "center", opacity: k(f, g.c - 6, 8) }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink, lineHeight: 1 }}>{g.t}</div>
          <Tiny col={JX.mute} size={16}>{g.n} LOST AS FAVOURITES</Tiny>
        </div>
      ))}
      {B8F.map((b, i) => {
        const g = interpolate(f, [cue[i], cue[i] + 18], [0, 1], { ...clamp, easing: easeOut });
        const h = -b.v * PP8 * g;
        const o = k(f, cue[i], 6);
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: BX8[i], width: BW8, top: Z8, height: Math.max(h, 2), opacity: o, borderRadius: `0 0 ${BW8 / 2}px ${BW8 / 2}px`, background: `linear-gradient(0deg, ${b.col}, ${b.col}40)` }} />
            {b.face ? <Face x={BX8[i] + BW8 / 2} y={Z8 + h - BW8 / 2 + 4} r={BW8 / 2 - 14} col={b.col} src={b.face} s={k(f, cue[i] + 14, 8)} />
              : <Badge x={BX8[i] + BW8 / 2} y={Z8 + h - BW8 / 2 + 4} r={BW8 / 2 - 14} col={b.col} text="TEAM" s={k(f, cue[i] + 14, 8)} size={26} />}
            <div style={{ position: "absolute", left: BX8[i] - 40, width: BW8 + 80, textAlign: "center", top: Z8 + h + 10, opacity: k(f, cue[i] + 14, 6) }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, lineHeight: 1, color: JX.ink }}>{b.v.toFixed(2).replace("-", "−")}</div>
              <Tiny col={JX.mute} size={16}>{b.name}</Tiny>
            </div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["8f"]} texts={C8F.texts} clock={C8F} />
    </AbsoluteFill>
  );
};
