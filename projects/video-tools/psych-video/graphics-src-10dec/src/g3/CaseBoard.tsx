// DRAFT-4 investigation pieces (ay 22:19: not a hot-takes video, no case board, no stamps):
//  [3]  a counter rolling up to 24,455 GAMES (for over Chovy footage: render with alpha, see -alpha.webm).
//  [4]  the five reasons appearing one at a time, as words.
//  [V1]-[V3]  the ranking, biggest reason on top, as Jxmy's ranked-list-spotlight (4lbvnNVGd-I g02/g10: rank number,
//       name, one line, rows arriving one at a time, the row being talked about lit).
// Kit: jx.tsx.
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Concrete, Subs, TitleTag, clamp, easeOut, k, voClock } from "./lk";
import { JX, OSW, Tiny } from "./jx";

export const Icon: React.FC<{ kind: string; col: string; r?: number }> = ({ kind, col, r = 46 }) => (
  <div style={{ width: r * 2, height: r * 2, borderRadius: "50%", border: `4px solid ${col}`, boxSizing: "border-box", background: `radial-gradient(circle at 50% 30%, ${col}55, #0d0e10 100%)`, overflow: "hidden", display: "flex", alignItems: "center", justifyContent: "center", flex: "none" }}>
    {kind === "pick" ? <Img src={staticFile("champions/Mel.png")} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : (
      <svg width={r * 1.2} height={r * 1.2} viewBox="0 0 60 60">
        {kind === "player" && <g fill={JX.ink}><circle cx={30} cy={20} r={11} /><path d="M10 54 C10 38 50 38 50 54 Z" /></g>}
        {kind === "gauge" && <g fill="none" stroke={JX.ink} strokeWidth={6} strokeLinecap="round"><path d="M8 44 A24 24 0 0 1 52 44" /><line x1={30} y1={44} x2={45} y2={24} /></g>}
        {kind === "crown" && <path d="M8 46 L12 18 L23 32 L30 12 L37 32 L48 18 L52 46 Z" fill={JX.ink} />}
        {kind === "chev" && <g fill="none" stroke={JX.ink} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round"><path d="M12 34 L30 18 L48 34" /><path d="M12 50 L30 34 L48 50" /></g>}
        {kind === "dice" && <g><rect x={8} y={8} width={44} height={44} rx={9} fill={JX.ink} /><g fill="#0d0e10"><circle cx={20} cy={20} r={4.5} /><circle cx={30} cy={30} r={4.5} /><circle cx={40} cy={40} r={4.5} /></g></g>}
      </svg>)}
  </div>
);


/* ------------------------------------------------ [3] counter ------------------------------------------------ */
const C3 = voClock(["3"]);
export const L03_DUR = C3.dur + 24;
export const Counter3: React.FC<{ sub?: boolean; alpha?: boolean }> = ({ sub = true, alpha = false }) => {
  const f = useCurrentFrame();
  const a = C3.wa(0, "went"), b = C3.wa(0, "thousand") + 8;
  const t = interpolate(f, [a, b], [0, 1], { ...clamp, easing: easeOut });
  const o = k(f, a - 4, 8);
  const n = Math.round(24455 * t);
  return (
    <AbsoluteFill>
      {!alpha && <Concrete />}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 330, textAlign: "center", opacity: o }}>
        <div style={{ display: "inline-block", background: "rgba(13,14,16,0.82)", borderRadius: 26, padding: "18px 60px 22px", border: "2px solid rgba(255,255,255,0.08)" }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 200, lineHeight: 1, color: JX.ink, fontVariantNumeric: "tabular-nums" }}>{n.toLocaleString("en-GB")}</div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 56, letterSpacing: 4, color: JX.gold, lineHeight: 1.1 }}>PRO GAMES</div>
          <Tiny col={JX.mute} size={20} style={{ marginTop: 6 }}>MAJOR LEAGUES, WORLDS AND MSI · 2014-2026</Tiny>
        </div>
      </div>
      <Subs show={sub} ids={["3"]} texts={C3.texts} clock={C3} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ [4] five words ------------------------------------------------ */
const C4 = voClock(["4"]);
export const L04_DUR = C4.dur + 24;
const FIVE = [
  { w: "THE PLAYER", cue: "player", col: JX.gold, icon: "player" },
  { w: "THE PRESSURE", cue: "pressure", col: JX.red, icon: "gauge" },
  { w: "THE EXPECTATIONS", cue: "weight", col: JX.purple, icon: "crown" },
  { w: "MOMENTUM", cue: "momentum", col: JX.blue, icon: "chev" },
  { w: "THE PICK", cue: "champion", col: JX.good, icon: "pick" },
];
export const Words4: React.FC<{ sub?: boolean; alpha?: boolean }> = ({ sub = true, alpha = false }) => {
  const f = useCurrentFrame();
  const at = FIVE.map((x) => C4.wa(0, x.cue));
  return (
    <AbsoluteFill>
      {!alpha && <Concrete />}
      {FIVE.map((x, i) => {
        const o = k(f, at[i], 8);
        const cur = i === FIVE.length - 1 ? 1 : interpolate(f, [at[i + 1], at[i + 1] + 8], [1, 0.55], clamp);
        return (
          <div key={i} style={{ position: "absolute", left: 0, width: 1920, top: 150 + i * 128, display: "flex", justifyContent: "center", opacity: o, transform: `translateY(${(1 - o) * 16}px)`, filter: `brightness(${cur})` }}>
            <div style={{ display: "flex", alignItems: "center", gap: 22, background: "rgba(13,14,16,0.85)", border: `3px solid ${x.col}`, borderRadius: 60, padding: "8px 40px 8px 12px" }}>
              <Icon kind={x.icon} col={x.col} r={42} />
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 72, letterSpacing: 3, color: JX.ink, lineHeight: 1.05 }}>{x.w}</div>
            </div>
          </div>
        );
      })}
      <Subs show={sub} ids={["4"]} texts={C4.texts} clock={C4} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ [V1]-[V3] ranking ------------------------------------------------ */
const CV = voClock(["V1", "V2", "V3"]);
export const LV1_3_DUR = CV.dur + 30;
const RANK = [
  { name: "JUST THE ODDS", line: "THE FAVOURITE LOSES ABOUT 4 FINALS GAMES IN 10 ANYWAY", icon: "dice", col: JX.ink },
  { name: "THE PRESSURE, IN THE HEAD", line: "HABITS THAT AREN'T ON AUTOPILOT YET START GETTING CHECKED", icon: "gauge", col: JX.red },
  { name: "THE EXPECTATIONS", line: "BEING THE FAVOURITE MOVES RESULTS BY A FEW POINTS", icon: "crown", col: JX.purple },
  { name: "THE STAR DIPPING AT THE WRONG TIME", line: "CHOVY −0.49 VS HIS TEAMMATES −0.28 IN FAVOURITE LOSSES", icon: "player", col: JX.gold },
  { name: "MOMENTUM AND THE PICK", line: "BARELY MOVE ANYTHING", icon: "chev", col: JX.blue },
];
const RY = 200, RH = 124, RX = 260, RW = 1400;
export const VerdictRanking: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CV;
  const head = k(f, 0, 10);
  const cue = [wa(0, "biggest"), wa(1, "second"), wa(2, "weight"), wa(2, "dipping"), wa(2, "bottom")];
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="WHY PROS 'CHOKE', RANKED" sub="FROM THE BIGGEST REASON TO THE SMALLEST" o={head} x={640} y={36} />
      {RANK.map((r, i) => {
        const o = interpolate(f, [cue[i], cue[i] + 12], [0, 1], { ...clamp, easing: easeOut });
        const next = cue[i + 1];
        const lit = next === undefined ? 1 : interpolate(f, [next, next + 10], [1, 0], clamp);
        const top = RY + i * (RH + 12);
        return (
          <div key={i} style={{ position: "absolute", left: RX, top, width: RW, height: RH, opacity: o, transform: `translateX(${(1 - o) * 40}px) scale(${1 + 0.02 * lit})`,
            background: `linear-gradient(90deg, rgba(255,255,255,${0.07 + 0.08 * lit}), rgba(255,255,255,0.02))`, borderRadius: 16,
            border: `3px solid ${lit > 0.5 ? r.col : "rgba(255,255,255,0.06)"}`, display: "flex", alignItems: "center", gap: 26, padding: "0 30px", boxSizing: "border-box",
            filter: `brightness(${0.7 + 0.3 * lit})` }}>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 84, width: 76, textAlign: "center", color: i === 0 ? JX.gold : JX.ink, lineHeight: 1 }}>{i + 1}</div>
            <Icon kind={r.icon} col={r.col} r={44} />
            <div style={{ flex: 1 }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 50, color: JX.ink, lineHeight: 1.05 }}>{r.name}</div>
              <Tiny col={JX.mute} size={18}>{r.line}</Tiny>
            </div>
          </div>
        );
      })}
      <Subs show={sub} ids={["V1", "V2", "V3"]} texts={CV.texts} clock={CV} />
    </AbsoluteFill>
  );
};
