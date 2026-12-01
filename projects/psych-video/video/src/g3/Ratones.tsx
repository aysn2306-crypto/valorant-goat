// Lines 35-40: Los Ratones at LEC Versus 2026, in two full panels (ay 1 Dec 21:37: never the results and the graph on
// screen together, no source text on screen).
// Panel 1 (lines 35-36), the results: reference Jxmy "We Are Witnessing The Worst Pro Sports Team Of All-Time"
// (4lbvnNVGd-I) g07, 5:26-5:36, the win calendar: month grids with each game day marked
// (video-research/jxmy-graphs/videos/4lbvnNVGd-I/graphs/g07_calendar-grid_pistons-win-calendar-years/). Ours: January and
// February 2026, each game day filling red (lost) or teal (won) with the opponent, the record counting top right.
// Panel 2 (lines 37-40), the gold: reference the same video's g05, 4:41-4:56, one bar per game above or below zero
// (.../g05_diverging-bars_point-diff-bars-under-records/). The bar colour carries the result over from panel 1, the height
// is the gold lead at 15 minutes. The model's win chance lands under each game and adds up to 3.4 expected wins against
// 5 (38), the one bar above zero lights (39) and turns red (40).
// Data: sources/FACTS-LOG.md (1 Dec evening): Leaguepedia results and dates, Oracle's Elixir team gold at 15 (sum of the
// five players' golddiffat15), win chance = 1 / (1 + e^(-0.566 x gold lead in thousands)) fitted on 23,654 team games
// (LEC, LCK, LPL, LCS, MSI, Worlds 2021-26). At +2,994 the model says 84% (line 39: "about eighty five percent").
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, DARK, GREY, INK, MUTE, RED, Subs, TEAL, TitleTag, k, voClock } from "./lk";
import { JX, OSW } from "./jx";

const IDS = ["35", "36", "37", "38", "39", "40"];
const CK = voClock(IDS);
const T = CK.texts;
export const L35_40_DUR = CK.dur + 20;
export const L35_40_STARTS = CK.starts;

// month 0 = January 2026, 1 = February 2026
const G: { opp: string; w: boolean; gd: number; m: 0 | 1; d: number }[] = [
  { opp: "FNC", w: false, gd: -320, m: 0, d: 17 }, { opp: "KCB", w: false, gd: -2741, m: 0, d: 18 }, { opp: "KC", w: false, gd: -2628, m: 0, d: 19 },
  { opp: "GX", w: false, gd: -3119, m: 0, d: 24 }, { opp: "TH", w: true, gd: -2898, m: 0, d: 25 }, { opp: "SHF", w: true, gd: -2431, m: 0, d: 26 },
  { opp: "MKOI", w: true, gd: -1362, m: 0, d: 31 }, { opp: "G2", w: true, gd: -1018, m: 1, d: 1 }, { opp: "NAVI", w: false, gd: -1127, m: 1, d: 2 },
  { opp: "SK", w: true, gd: -2069, m: 1, d: 7 }, { opp: "VIT", w: false, gd: 2994, m: 1, d: 8 },
];
const chance = (gd: number) => 1 / (1 + Math.exp(-0.566 * gd / 1000));

// calendar: Monday-first weeks; 1 Jan 2026 is a Thursday (col 3), 1 Feb 2026 a Sunday (col 6)
const MONTHS = [{ name: "JANUARY 2026", first: 3, days: 31 }, { name: "FEBRUARY 2026", first: 6, days: 28 }];
const CW = 118, CH = 106, CX = [110, 990], CY = 330;
const cell = (m: number, d: number) => { const n = MONTHS[m].first + d - 1; return { x: CX[m] + (n % 7) * CW, y: CY + Math.floor(n / 7) * CH }; };

// bars
const X0 = 300, SLOT = 136, BW = 96, ZY = 540, PPG = 0.075;
const bx = (i: number) => X0 + i * SLOT;
const Y = (gd: number) => ZY - gd * PPG;

export const Ratones: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa, at, starts, end } = CK;
  const land = [0, 1, 2, 3].map((i) => wa(0, "lost") + 4 + i * 6)
    .concat([4, 5, 6, 7].map((i) => wa(1, "won") + 3 + (i - 4) * 6))
    .concat([end(1) + 1, end(1) + 7, at(5, 1) + 2]);
  const swap = starts[2] + 4;
  const p1 = 1 - k(f, swap, 8), p2 = k(f, swap + 4, 10);
  const streak = k(f, wa(1, "longest"));
  const barAt = (i: number) => wa(2, "gold") + i * 4;
  const tenOf = k(f, wa(2, "ten"));
  const allWins = k(f, wa(2, "every"));
  const chAt = (i: number) => wa(3, "wins") + i * 4;
  const exp = k(f, wa(3, "three"));
  const act = k(f, wa(3, "five"));
  const vit = k(f, wa(4, "ahead"));
  const eighty = k(f, wa(4, "eighty"));
  const lastLost = k(f, land[10], 8);
  const ninth = k(f, wa(5, "missed"));
  const wins = G.filter((g, i) => g.w && f >= land[i]).length;
  const losses = G.filter((g, i) => !g.w && f >= land[i]).length;
  const head = k(f, 0, 10);
  return (
    <AbsoluteFill>
      <Concrete />
      {/* record, top right, on both panels */}
      <div style={{ position: "absolute", right: 110, top: 40, display: "flex", alignItems: "flex-end", gap: 56, opacity: head }}>
        {ninth > 0 && <div style={{ textAlign: "center", opacity: ninth, transform: `translateY(${(1 - ninth) * 10}px)` }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 120, lineHeight: 0.9, color: RED }}>9TH</div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 28, letterSpacing: 2, color: MUTE }}>MISSED PLAYOFFS</div>
        </div>}
        <div style={{ textAlign: "center" }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 120, lineHeight: 0.9, color: INK, letterSpacing: 2 }}>{wins} - {losses}</div>
          <div style={{ display: "flex", justifyContent: "space-between", fontFamily: OSW, fontWeight: 700, fontSize: 28, letterSpacing: 2, color: MUTE }}><span>WINS</span><span>LOSSES</span></div>
        </div>
      </div>

      {/* ===== panel 1: the results calendar ===== */}
      {p1 > 0 && <div style={{ position: "absolute", inset: 0, opacity: p1 }}>
        <TitleTag title="LOS RATONES" sub="LEC VERSUS 2026 · EVERY GAME" o={head} />
        {MONTHS.map((m, mi) => (
          <React.Fragment key={mi}>
            <div style={{ position: "absolute", left: CX[mi], width: CW * 7, top: CY - 96, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 2, color: INK, opacity: head }}>{m.name}</div>
            {["M", "T", "W", "T", "F", "S", "S"].map((d, j) => (
              <div key={j} style={{ position: "absolute", left: CX[mi] + j * CW, width: CW, top: CY - 40, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 28, color: MUTE, opacity: head }}>{d}</div>
            ))}
            {Array.from({ length: m.days }, (_, i) => {
              const c = cell(mi, i + 1);
              return <div key={i} style={{ position: "absolute", left: c.x, top: c.y, width: CW, height: CH, border: "1.5px solid rgba(242,242,238,0.28)", boxSizing: "border-box", opacity: head,
                fontFamily: OSW, fontWeight: 700, fontSize: 22, color: MUTE, padding: "4px 8px" }}>{i + 1}</div>;
            })}
          </React.Fragment>
        ))}
        {G.map((g, i) => {
          const c = cell(g.m, g.d);
          const s = k(f, land[i], 8);
          if (i === 10) return (
            <div key={i} style={{ position: "absolute", left: c.x + 4, top: c.y + 4, width: CW - 8, height: CH - 8, border: `3px dashed ${INK}`, boxSizing: "border-box", opacity: head,
              display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", fontFamily: OSW, fontWeight: 700, color: INK, lineHeight: 1 }}>
              <span style={{ fontSize: 24, letterSpacing: 1 }}>LAST DAY</span><span style={{ fontSize: 24, color: MUTE }}>VIT</span>
            </div>);
          return (
            <div key={i} style={{ position: "absolute", left: c.x + 3, top: c.y + 3, width: CW - 6, height: CH - 6, background: g.w ? JX.good : RED, opacity: s, transform: `scale(${0.8 + 0.2 * s})`,
              display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", fontFamily: OSW, fontWeight: 700, color: DARK, lineHeight: 0.95 }}>
              <span style={{ fontSize: 58 }}>{g.w ? "W" : "L"}</span><span style={{ fontSize: 28, letterSpacing: 1 }}>{g.opp}</span>
            </div>
          );
        })}
        {[4, 5, 6, 7].map((i) => { const c = cell(G[i].m, G[i].d); return (
          <div key={"r" + i} style={{ position: "absolute", left: c.x - 3, top: c.y - 3, width: CW + 6, height: CH + 6, border: `6px solid ${INK}`, boxSizing: "border-box", opacity: streak }} />); })}
        <div style={{ position: "absolute", right: 110, top: 186, fontFamily: OSW, fontWeight: 700, fontSize: 36, letterSpacing: 1.5, color: JX.good, opacity: streak, textAlign: "right" }}>4 IN A ROW · LONGEST STREAK OF THE EVENT</div>
      </div>}

      {/* ===== panel 2: gold lead at 15, bar colour = result ===== */}
      {p2 > 0 && <div style={{ position: "absolute", inset: 0, opacity: p2 }}>
        <TitleTag title="GOLD LEAD AT 15 MINUTES" sub="EVERY GAME IN ORDER · GREEN = WON, RED = LOST" o={1} />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          {[3000, 2000, 1000, 0, -1000, -2000, -3000].map((v) => (
            <g key={v}>
              <line x1={X0 - 24} x2={bx(10) + SLOT - 20} y1={Y(v)} y2={Y(v)} stroke={INK} strokeOpacity={v === 0 ? 0.8 : 0.1} strokeWidth={v === 0 ? 3 : 2} />
              <text x={X0 - 40} y={Y(v) + 11} textAnchor="end" fontFamily={OSW} fontWeight={700} fontSize={32} fill={v === 0 ? INK : MUTE}>{v === 0 ? "0" : (v > 0 ? "+" : "−") + Math.abs(v / 1000) + "K"}</text>
            </g>))}
          <text x={X0 - 150} y={Y(2600)} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={30} letterSpacing={1.5} fill={MUTE}>AHEAD</text>
          <text x={X0 - 150} y={Y(-2700)} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={30} letterSpacing={1.5} fill={MUTE}>BEHIND</text>
          {G.map((g, i) => {
            const s = k(f, barAt(i), 12);
            const h = Math.abs(g.gd) * PPG * s;
            const col = i === 10 ? (lastLost > 0 ? RED : INK) : g.w ? JX.good : RED;
            const y = g.gd >= 0 ? ZY - h : ZY;
            const x = bx(i) + (SLOT - BW) / 2 - 10;
            const ring = (g.w && i < 10 ? allWins * (1 - exp) : 0) + (i === 10 ? vit : 0);
            const full = Math.abs(g.gd) * PPG;
            return (
              <g key={i}>
                <rect x={x} y={y} width={BW} height={h} fill={col} />
                {ring > 0 && <rect x={x - 7} y={(g.gd >= 0 ? ZY - full : ZY) - 7} width={BW + 14} height={full + 14} fill="none" stroke={INK} strokeWidth={4} opacity={ring} />}
                <text x={x + BW / 2} y={g.gd >= 0 ? y - 14 : y + h + 34} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={30} fill={INK} opacity={k(f, barAt(i) + 8, 6)}>
                  {(g.gd > 0 ? "+" : "−") + Math.abs(g.gd).toLocaleString("en-US")}</text>
                <text x={x + BW / 2} y={ZY + (g.gd >= 0 ? 36 : -14)} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={28} letterSpacing={1} fill={MUTE} opacity={s}>{g.opp}</text>
              </g>
            );
          })}
        </svg>
        {/* "10 of 11 behind", then "all 5 wins" */}
        <div style={{ position: "absolute", left: X0, top: Y(3000) - 10, opacity: tenOf, fontFamily: OSW, fontWeight: 700, fontSize: 56, letterSpacing: 1.5, color: INK, lineHeight: 1 }}>
          BEHIND IN <span style={{ color: RED }}>10 OF 11</span>
          <div style={{ fontSize: 38, color: JX.good, opacity: allWins, marginTop: 6 }}>INCLUDING ALL 5 WINS</div>
        </div>
        {/* the model: win chance from that gold, one per game */}
        {G.map((g, i) => {
          const s = k(f, chAt(i), 8);
          const hot = i === 10 ? vit : 0;
          return <div key={i} style={{ position: "absolute", left: bx(i) - 10, width: SLOT, top: 832, textAlign: "center", opacity: s }}>
            <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: hot > 0.5 ? DARK : INK, background: hot > 0.5 ? JX.good : "rgba(242,242,238,0.10)", padding: "2px 14px" }}>{Math.round(chance(g.gd) * 100)}%</span>
          </div>;
        })}
        <div style={{ position: "absolute", left: 0, width: X0 - 40, top: 838, textAlign: "right", fontFamily: OSW, fontWeight: 700, fontSize: 30, letterSpacing: 1.5, color: MUTE, opacity: k(f, chAt(0), 8) }}>WIN CHANCE</div>
        {/* expected vs actual */}
        <div style={{ position: "absolute", left: bx(5), top: Y(3000) - 16, display: "flex", gap: 44, alignItems: "flex-end", opacity: exp * (1 - vit) }}>
          <div style={{ textAlign: "center" }}>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 120, lineHeight: 0.9, color: GREY }}>3.4</div>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 30, letterSpacing: 2, color: MUTE }}>EXPECTED WINS</div>
          </div>
          <div style={{ textAlign: "center", opacity: act, transform: `scale(${0.9 + 0.1 * act})` }}>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 120, lineHeight: 0.9, color: JX.good }}>5</div>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 30, letterSpacing: 2, color: JX.good }}>ACTUAL WINS</div>
          </div>
        </div>
        {/* the Vitality game */}
        <div style={{ position: "absolute", right: 1920 - bx(10) + 4, top: Y(2994) - 6, textAlign: "right", opacity: vit, transform: `translateX(${(1 - vit) * 10}px)` }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 54, color: INK, lineHeight: 1, letterSpacing: 1 }}>+2,994 VS VITALITY · LAST DAY</div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 38, color: JX.good, letterSpacing: 1.5, marginTop: 6, opacity: eighty }}>84% WIN CHANCE FROM HERE</div>
        </div>
      </div>}
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
