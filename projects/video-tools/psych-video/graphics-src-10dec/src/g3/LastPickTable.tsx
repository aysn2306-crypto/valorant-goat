// Line 44: the database. Every last pick since 2017 scrolls past in date order, stops on the last one (knight's Twisted
// Fate, game 4 of the Worlds 2026 final), the camera pushes in on that row and the column that splits them lights up.
// Restyled 1 Dec 22:40 to the Jxmy kit (jx.tsx): Oswald type, Jxmy title box, colours by meaning.
// Reference: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g04, 4:01-4:12: a plain web table scrolls, then the
// camera pushes in on it (video-research/jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g04_web-table_bpm-single-season-leaders-scroll/).
// Motion and page from the League video's ArticlePage (pale page, eased push, teal marker sweep).
// Data: analysis/lastpick/lastpicks_full.csv (Leaguepedia, 19,499 last picks, 17 Jan 2017 to 14 Nov 2026); every 97th
// row is shown in the scroll, plus the last one; "games on it before" = that player's earlier stage games on the champion.
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { BEBAS, DARK, INK, TEAL, Subs, clamp, easeOut, inOut, k, voClock } from "./lk";
import { JX, OSW } from "./jx";
import ROWS from "../data/lp_rows.json";

const IDS = ["44"];
const CK = voClock(IDS);
const T = CK.texts;
export const L44_DUR = CK.dur + 20;

type Row = [number, string, string, string, string, number, string, string];
const R = ROWS as Row[];
const RH = 50, TOP = 300, STOP_Y = 560;
const COLS: { h: string; w: number; al?: "right" | "center" }[] = [
  { h: "#", w: 120, al: "right" }, { h: "DATE", w: 190 }, { h: "EVENT", w: 370 }, { h: "TEAM", w: 240 }, { h: "PLAYER", w: 170 },
  { h: "CHAMPION", w: 190 }, { h: "GAMES ON IT BEFORE", w: 280, al: "center" }, { h: "RESULT", w: 100, al: "center" },
];
const X0 = (1920 - COLS.reduce((a, c) => a + c.w, 0)) / 2;

const Cells: React.FC<{ vals: (string | number)[]; y: number; bold?: boolean; color?: string; hiCol?: number; hi?: number; rowHi?: number }> = ({ vals, y, bold, color = "#2A2C30", hiCol, hi = 0, rowHi = 0 }) => {
  let x = X0;
  return (
    <>
      {rowHi > 0 && <div style={{ position: "absolute", left: X0 - 10, top: y, height: RH, width: (COLS.reduce((a, c) => a + c.w, 0) + 20) * rowHi, background: "rgba(63,208,181,0.35)" }} />}
      {vals.map((v, i) => {
        const c = COLS[i], left = x;
        x += c.w;
        const on = hiCol === i ? hi : 0;
        return (
          <div key={i} style={{ position: "absolute", left, top: y, width: c.w, height: RH, display: "flex", alignItems: "center",
            justifyContent: c.al === "right" ? "flex-end" : c.al === "center" ? "center" : "flex-start", paddingRight: c.al === "right" ? 24 : 0,
            fontFamily: "Inter", fontWeight: bold ? 700 : 500, fontSize: bold ? 21 : 25, letterSpacing: bold ? 1.5 : 0, color, whiteSpace: "nowrap", overflow: "hidden", boxSizing: "border-box" }}>
            <span style={{ backgroundImage: `linear-gradient(90deg, ${JX.good} ${on * 100}%, transparent ${on * 100}%)`, padding: "2px 8px" }}>{v}</span>
          </div>
        );
      })}
    </>
  );
};

export const LastPickTable: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CK;
  const s0 = wa(0, "every"), s1 = wa(0, "nineteen") - 4;
  const p = interpolate(f, [s0, s1], [0, 1], { ...clamp, easing: Easing.bezier(0.55, 0, 0.15, 1) });
  const N = R.length;
  const endOff = (N - 1) * RH - (STOP_Y - TOP); // body offset that puts the last row on STOP_Y
  const startOff = 0; // first row right under the header
  const off = startOff + (endOff - startOff) * p;
  const count = R[Math.round(p * (N - 1))][0];
  const rowHi = k(f, wa(0, "nineteen"), 12);
  const push = interpolate(f, [wa(0, "nineteen") + 2, wa(0, "nineteen") + 42], [0, 1], { ...clamp, easing: inOut });
  const s = 1 + 0.25 * push;
  const GX = X0 + COLS.slice(0, 6).reduce((a, c) => a + c.w, 0) + COLS[6].w / 2;
  const colHi = k(f, wa(0, "how"), 12);
  const tag = k(f, wa(0, "nineteen") + 6, 10);
  const head = k(f, 0, 8);
  return (
    <AbsoluteFill style={{ background: "#E9E6DE", overflow: "hidden" }}>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${s})`, transformOrigin: `${GX}px ${STOP_Y + RH / 2}px` }}>
        {/* body */}
        <div style={{ position: "absolute", left: 0, right: 0, top: TOP, bottom: 0, overflow: "hidden" }}>
          {R.map((r, i) => {
            const y = i * RH - off;
            if (y < -RH || y > 1080) return null;
            const last = i === N - 1;
            return (
              <div key={i}>
                {i % 2 === 0 && <div style={{ position: "absolute", left: X0 - 10, right: X0 - 10, top: y, height: RH, background: "rgba(0,0,0,0.035)" }} />}
                <Cells y={y} vals={[r[0].toLocaleString("en-US"), r[1], r[2], r[7], r[3], r[4], r[5], r[6]]} rowHi={last ? rowHi : 0} hiCol={last ? 6 : undefined} hi={last ? colHi : 0} />
              </div>
            );
          })}
        </div>
        {/* page head, fixed like a sticky table header */}
        <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: TOP, background: "#E9E6DE", opacity: head }}>
          <div style={{ position: "absolute", left: X0, top: 96, fontFamily: "Inter", fontSize: 22, fontWeight: 600, letterSpacing: 2, color: "#7A7D84" }}>OUR DATABASE</div>
          <div style={{ position: "absolute", left: X0, top: 130, fontFamily: "Inter", fontSize: 58, fontWeight: 700, color: "#2A2C30" }}>Every last pick, 2017-2026</div>
          <div style={{ position: "absolute", left: X0 - 10, right: X0 - 10, top: TOP - 58, height: 2, background: "#C9C5BB" }} />
          <Cells y={TOP - RH - 4} vals={COLS.map((c) => c.h)} bold color="#5A5D64" hiCol={6} hi={colHi} />
          <div style={{ position: "absolute", left: X0 - 10, right: X0 - 10, top: TOP - 3, height: 3, background: "#2A2C30" }} />
        </div>
      </div>
      {/* the running count, top right, while the table scrolls */}
      <div style={{ position: "absolute", right: X0, top: 92, opacity: head * (1 - rowHi) }}>
        <div style={{ display: "inline-block", background: DARK, color: INK, fontFamily: OSW, fontWeight: 700, fontSize: 64, letterSpacing: 2, padding: "4px 20px" }}>
          {count.toLocaleString("en-US")} LAST PICKS
        </div>
      </div>
      {/* the total, under the last row once the scroll stops */}
      <div style={{ position: "absolute", left: 0, right: 0, top: STOP_Y + RH * 1.25 + 70, textAlign: "center", opacity: tag, transform: `translateY(${(1 - tag) * 12}px)` }}>
        <div style={{ display: "inline-block", background: DARK, color: JX.good, fontFamily: OSW, fontWeight: 700, fontSize: 96, letterSpacing: 3, padding: "6px 30px" }}>19,499 LAST PICKS · 2017-2026</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 38, letterSpacing: 2, color: "#5A5D64", marginTop: 10 }}>MAJOR LEAGUES, MSI AND WORLDS</div>
      </div>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.42) 100%)" }} />
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
