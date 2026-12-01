// Lines 35-40: Los Ratones at LEC Versus 2026, one graphic across six lines.
// Reference: Jxmy "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I) g05, 4:41-4:56: the team's
// record big in the header, and under it one diverging bar per game, losses red below zero and wins green above
// (video-research/jxmy-graphs/videos/4lbvnNVGd-I/graphs/g05_diverging-bars_point-diff-bars-under-records/).
// Ours: the W/L blocks fill first (35-36), then each game's gold lead at 15 minutes grows under its block (37), the
// model's win chance lands under each bar and adds up to 3.4 expected wins against 5 (38), the one bar above zero
// lights (39) and its block goes red (40). Bar colour is the result, bar height is the gold.
// Data: sources/FACTS-LOG.md (1 Dec evening): Leaguepedia results in order, Oracle's Elixir team gold at 15 (sum of the
// five players' golddiffat15), win chance = 1 / (1 + e^(-0.566 x gold lead in thousands)), fitted on 23,654 team
// games (LEC, LCK, LPL, LCS, MSI, Worlds 2021-26). At +2,994 the model says 84% (line 39: "about eighty five percent").
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, DARK, GREY, INK, MUTE, RED, Src, Subs, TEAL, TitleTag, k, voClock } from "./lk";

const IDS = ["35", "36", "37", "38", "39", "40"];
const CK = voClock(IDS);
const T = CK.texts;
export const L35_40_DUR = CK.dur + 20;
export const L35_40_STARTS = CK.starts;

const G: { opp: string; w: boolean; gd: number }[] = [
  { opp: "FNC", w: false, gd: -320 }, { opp: "KCB", w: false, gd: -2741 }, { opp: "KC", w: false, gd: -2628 }, { opp: "GX", w: false, gd: -3119 },
  { opp: "TH", w: true, gd: -2898 }, { opp: "SHF", w: true, gd: -2431 }, { opp: "MKOI", w: true, gd: -1362 }, { opp: "G2", w: true, gd: -1018 },
  { opp: "NAVI", w: false, gd: -1127 }, { opp: "SK", w: true, gd: -2069 }, { opp: "VIT", w: false, gd: 2994 },
];
const chance = (gd: number) => 1 / (1 + Math.exp(-0.566 * gd / 1000));

const X0 = 270, BW = 124, GAP = 14, BY = 236, BH = 78;
const ZY = 568, PPG = 0.054; // zero line, px per gold
const bx = (i: number) => X0 + i * (BW + GAP);

export const Ratones: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa, at, starts } = CK;
  // when each block lands
  const land = [0, 1, 2, 3].map((i) => wa(0, "lost") + 4 + i * 6)
    .concat([4, 5, 6, 7].map((i) => wa(1, "won") + 3 + (i - 4) * 6))
    .concat([wa(2, "went"), wa(2, "went") + 6, at(5, 1) + 2]);
  const lastLost = k(f, land[10], 8);
  const streak = k(f, wa(1, "longest"));
  const g2 = k(f, wa(1, "g2"), 8);
  const axis = k(f, wa(2, "behind"), 12);
  const barAt = (i: number) => wa(2, "gold") + i * 4;
  const tenOf = k(f, wa(2, "ten"));
  const allWins = k(f, wa(2, "every"));
  const model = k(f, wa(3, "model"));
  const chAt = (i: number) => wa(3, "wins") + i * 4;
  const exp = k(f, wa(3, "three"));
  const act = k(f, wa(3, "five"));
  const vit = k(f, wa(4, "ahead"));
  const eighty = k(f, wa(4, "eighty"));
  const ninth = k(f, wa(5, "missed"));
  const wins = G.filter((g, i) => g.w && f >= land[i]).length;
  const losses = G.filter((g, i) => !g.w && f >= land[i]).length;
  const head = k(f, 0, 10);
  const Y = (gd: number) => ZY - gd * PPG;
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="LOS RATONES" sub="LEC VERSUS 2026 · ALL 11 GAMES IN ORDER" o={head} />
      {/* record, top right (the reference's header) */}
      <div style={{ position: "absolute", right: 110, top: 40, display: "flex", alignItems: "flex-end", gap: 56, opacity: head }}>
        {ninth > 0 && <div style={{ textAlign: "center", opacity: ninth, transform: `translateY(${(1 - ninth) * 10}px)` }}>
          <div style={{ fontFamily: BEBAS, fontSize: 120, lineHeight: 0.9, color: RED }}>9TH</div>
          <div style={{ fontFamily: BEBAS, fontSize: 28, letterSpacing: 2, color: MUTE }}>MISSED PLAYOFFS</div>
        </div>}
        <div style={{ textAlign: "center" }}>
          <div style={{ fontFamily: BEBAS, fontSize: 120, lineHeight: 0.9, color: INK, letterSpacing: 2 }}>{wins} - {losses}</div>
          <div style={{ display: "flex", justifyContent: "space-between", fontFamily: BEBAS, fontSize: 28, letterSpacing: 2, color: MUTE }}><span>WINS</span><span>LOSSES</span></div>
        </div>
      </div>
      {/* row labels */}
      <div style={{ position: "absolute", left: 0, width: X0 - 26, top: BY, height: BH, display: "flex", alignItems: "center", justifyContent: "flex-end", fontFamily: BEBAS, fontSize: 30, letterSpacing: 1.5, color: MUTE, opacity: head }}>RESULT</div>
      {/* the blocks */}
      {G.map((g, i) => {
        const s = k(f, land[i], 8);
        const col = i === 10 ? (lastLost > 0 ? RED : "transparent") : g.w ? TEAL : RED;
        const lit = i === 7 ? g2 : 0;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: bx(i), top: BY, width: BW, height: BH, border: `2px dashed rgba(242,242,238,${0.35 * head})`, boxSizing: "border-box" }} />
            {i === 10 && lastLost === 0 && <div style={{ position: "absolute", left: bx(i), top: BY, width: BW, height: BH, display: "flex", alignItems: "center", justifyContent: "center",
              fontFamily: BEBAS, fontSize: 30, letterSpacing: 1.5, color: MUTE, opacity: head }}>LAST DAY</div>}
            <div style={{ position: "absolute", left: bx(i), top: BY, width: BW, height: BH, background: col, opacity: s, transform: `scale(${0.85 + 0.15 * s})`,
              display: "flex", alignItems: "center", justifyContent: "center", fontFamily: BEBAS, fontSize: 60, color: DARK,
              boxShadow: lit > 0 ? `0 0 0 ${5 * lit}px ${INK}` : undefined }}>{g.w ? "W" : "L"}</div>
            <div style={{ position: "absolute", left: bx(i), width: BW, top: BY + BH + 8, textAlign: "center", fontFamily: BEBAS, fontSize: 32, letterSpacing: 1, color: INK, opacity: Math.max(s, i === 10 ? head : 0) }}>{i === 10 ? "VIT" : g.opp}</div>
          </React.Fragment>
        );
      })}
      {/* longest streak bracket over games 5-8 */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g opacity={streak}>
          <path d={`M${bx(4)} ${BY - 14} v-12 H${bx(7) + BW} v12`} fill="none" stroke={TEAL} strokeWidth={4} />
        </g>
        {/* gold axis */}
        <g opacity={axis}>
          {[3000, 2000, 1000, 0, -1000, -2000, -3000].map((v) => (
            <g key={v}>
              <line x1={X0 - 12} x2={bx(10) + BW} y1={Y(v)} y2={Y(v)} stroke={INK} strokeOpacity={v === 0 ? 0.8 : 0.12} strokeWidth={v === 0 ? 3 : 2} />
              <text x={X0 - 26} y={Y(v) + 11} textAnchor="end" fontFamily={BEBAS} fontSize={32} fill={v === 0 ? INK : MUTE}>{v === 0 ? "0" : (v > 0 ? "+" : "−") + Math.abs(v / 1000) + "K"}</text>
            </g>))}
          <text transform={`translate(${120} ${ZY}) rotate(-90)`} textAnchor="middle" fontFamily={BEBAS} fontSize={30} letterSpacing={2} fill={MUTE}>GOLD LEAD AT 15 MIN</text>
          <text x={124} y={Y(2600)} textAnchor="middle" fontFamily={BEBAS} fontSize={26} letterSpacing={1.5} fill={MUTE}>AHEAD</text>
          <text x={124} y={Y(-2900)} textAnchor="middle" fontFamily={BEBAS} fontSize={26} letterSpacing={1.5} fill={MUTE}>BEHIND</text>
        </g>
        {G.map((g, i) => {
          const s = k(f, barAt(i), 12);
          const h = Math.abs(g.gd) * PPG * s;
          const col = i === 10 ? (lastLost > 0 ? RED : INK) : g.w ? TEAL : RED;
          const y = g.gd >= 0 ? ZY - h : ZY;
          const x = bx(i) + (BW - 84) / 2;
          const ring = (g.w && i < 10 ? allWins * (1 - model) : 0) + (i === 10 ? vit : 0);
          return (
            <g key={i}>
              <rect x={x} y={y} width={84} height={h} fill={col} opacity={i === 10 ? 1 : g.w ? 1 : 0.8} />
              {ring > 0 && <rect x={x - 7} y={g.gd >= 0 ? ZY - Math.abs(g.gd) * PPG - 7 : ZY - 7} width={98} height={Math.abs(g.gd) * PPG + 14} fill="none" stroke={INK} strokeWidth={4} opacity={ring} />}
              <text x={bx(i) + BW / 2} y={g.gd >= 0 ? y - 14 : y + h + 34} textAnchor="middle" fontFamily={BEBAS} fontSize={30} fill={INK} opacity={k(f, barAt(i) + 8, 6)}>
                {(g.gd > 0 ? "+" : "−") + Math.abs(g.gd).toLocaleString("en-US")}</text>
            </g>
          );
        })}
      </svg>
      {/* "10 of 11 behind", then "all 5 wins from behind" */}
      <div style={{ position: "absolute", left: bx(0) + 10, top: Y(2900), opacity: tenOf, fontFamily: BEBAS, fontSize: 54, letterSpacing: 1.5, color: INK, lineHeight: 1 }}>
        BEHIND AT 15 IN <span style={{ color: TEAL }}>10 OF 11</span>
        <div style={{ fontSize: 36, color: TEAL, opacity: allWins, marginTop: 6 }}>INCLUDING ALL 5 WINS</div>
      </div>
      {/* model row: win chance from that gold, one tag per game */}
      <div style={{ position: "absolute", left: 0, width: X0 - 26, top: 778, textAlign: "right", fontFamily: BEBAS, fontSize: 30, letterSpacing: 1.5, color: MUTE, opacity: model }}>WIN CHANCE</div>
      {G.map((g, i) => {
        const s = k(f, chAt(i), 8);
        const hot = i === 10 ? vit : 0;
        return <div key={i} style={{ position: "absolute", left: bx(i), width: BW, top: 772, textAlign: "center", opacity: s }}>
          <span style={{ fontFamily: BEBAS, fontSize: 40, color: hot > 0.5 ? DARK : INK, background: hot > 0.5 ? TEAL : "rgba(242,242,238,0.10)", padding: "2px 14px" }}>{Math.round(chance(g.gd) * 100)}%</span>
        </div>;
      })}
      <div style={{ position: "absolute", left: X0, top: 838, fontFamily: BEBAS, fontSize: 30, letterSpacing: 1.5, color: MUTE, opacity: model }}>
        OUR MODEL, FROM 23,654 PRO GAMES: GOLD LEAD AT 15 MIN → WIN CHANCE
      </div>
      {/* expected vs actual, in the space above the bars on the right */}
      <div style={{ position: "absolute", left: bx(6), top: Y(2900) - 6, display: "flex", gap: 44, alignItems: "flex-end", opacity: exp * (1 - vit) }}>
        <div style={{ textAlign: "center" }}>
          <div style={{ fontFamily: BEBAS, fontSize: 110, lineHeight: 0.9, color: GREY }}>3.4</div>
          <div style={{ fontFamily: BEBAS, fontSize: 28, letterSpacing: 2, color: MUTE }}>EXPECTED WINS</div>
        </div>
        <div style={{ textAlign: "center", opacity: act, transform: `scale(${0.9 + 0.1 * act})` }}>
          <div style={{ fontFamily: BEBAS, fontSize: 110, lineHeight: 0.9, color: TEAL }}>5</div>
          <div style={{ fontFamily: BEBAS, fontSize: 28, letterSpacing: 2, color: TEAL }}>ACTUAL WINS</div>
        </div>
      </div>
      {/* the Vitality game */}
      <div style={{ position: "absolute", right: 1920 - bx(10) + 24, top: Y(2994) - 8, textAlign: "right", opacity: vit, transform: `translateX(${(1 - vit) * 10}px)` }}>
        <div style={{ fontFamily: BEBAS, fontSize: 50, color: INK, lineHeight: 1, letterSpacing: 1 }}>+2,994 VS VITALITY · LAST DAY</div>
        <div style={{ fontFamily: BEBAS, fontSize: 34, color: TEAL, letterSpacing: 1.5, marginTop: 6, opacity: eighty }}>MODEL: 84% WIN CHANCE FROM HERE</div>
      </div>
      <Src text="RESULTS: LEAGUEPEDIA · GOLD AT 15: ORACLE'S ELIXIR · WIN CHANCE: OUR MODEL" o={head} top={174} />
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
