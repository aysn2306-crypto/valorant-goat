// Line 2: Chovy's farming against KT two months before the final (10.6 CS a minute) and in the final (7.7).
// Restyled 1 Dec 22:40 to the Jxmy kit (jx.tsx): Oswald type, Jxmy title box, colours by meaning.
// Reference: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g01, 0:40-0:55: two-player box score board, a tall
// player panel at each edge and a centre column of stat rows (left value, stat, right value) with a check by the better
// value (video-research/jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g01_head-to-head_box-score-stats-two-player-board/).
// Built from the League video's HeadToHead (lol-second-goat/video/src/draft/HeadToHead.tsx): same panels, rows and
// checks, here one player against himself. The left side lands on "KT", the right side on "biggest series".
// Data: Leaguepedia ScoreboardPlayers: Gen.G 3-0 KT Rolster, LCK 2026 playoffs, 1 Sep 2026 (Chovy Ryze, Akali, Syndra:
// 1,035 CS in 97.3 min = 10.64, 46,434 gold = 477 a minute); Worlds 2026 final vs BLG, 14 Nov 2026, Gen.G lost 1-3
// (Syndra, Orianna, Annie, Akali: 1,340 CS in 172.9 min = 7.75, 65,660 gold = 380 a minute). KDA 12/3/21 = 11.0 vs
// 17/17/18 = 2.1. sources/FACTS-LOG.md.
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { BEBAS, Concrete, INK, MUTE, Subs, TEAL, clamp, easeOut, voClock8 } from "./lk";
import { JX, OSW } from "./jx";
import { voClock9 } from "./P9";

const IDS = ["2"];
// 9.1 (graph data audit Q1/F5, 3 Dec): the line now compares the final with his 2026 season average (9.6, Leaguepedia
// ScoreboardPlayers, all 2026 stage games before Worlds; analysis/models-v3/GRAPH-DATA-AUDIT-9.md), not his best series
// (10.6 vs KT), and knight's 8.5 in the same final is on the card. Clocked to the draft 9 voice.
const CK = voClock9(IDS);
const T = CK.texts;
export const L02_DUR = CK.dur + 30;

const ROWS: { label: string; l: string; r: string; better: "l" | "r" | null; big?: boolean }[] = [
  { label: "CS PER MINUTE", l: "9.6", r: "7.7", better: "l", big: true },
];

const Check: React.FC<{ on: boolean; o: number }> = ({ on, o }) => (
  <svg width={34} height={34} viewBox="0 0 34 34" style={{ opacity: on ? o : 0, flex: "none" }}>
    <circle cx={17} cy={17} r={16} fill={JX.good} />
    <path d="M9 17.5l5.5 5.5L25.5 11" fill="none" stroke="#10241F" strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// 2 Dec 05:00 (ay's draft 6 note 8-9): this old layout is back; only the photos change. Each side gets its own real,
// labelled broadcast photo (public/cards/, never pushed): left = Chovy after beating KT, right = Chovy in the Worlds final.
const PHOTO_L = { src: "cards/chovy_after_kt.jpg", pos: "45% 20%" }; // 9.1: LCK 2026 playoffs walk-out (draft6-extras/chovy_lck2026), the season side
const PHOTO_R = { src: "cards/chovy_final_clear.jpg", pos: "50% 30%" };
const Panel: React.FC<{ side: "l" | "r"; o: number; title: string; sub: string; photo: { src: string; pos: string } }> = ({ side, o, title, sub, photo }) => (
  <div style={{ position: "absolute", top: 0, bottom: 0, width: 470, [side === "l" ? "left" : "right"]: 0, background: "#262A33",
    transform: `translateX(${(1 - o) * (side === "l" ? -470 : 470)}px)`, overflow: "hidden" }}>
    <div style={{ position: "absolute", top: 64, left: 0, right: 0, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 70, color: INK, letterSpacing: 1, lineHeight: 1, whiteSpace: "nowrap" }}>{title}</div>
    <div style={{ position: "absolute", top: 150, left: 0, right: 0, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 26, color: MUTE, letterSpacing: 1, whiteSpace: "nowrap" }}>{sub}</div>
    <Img src={staticFile(photo.src)} style={{ position: "absolute", top: 210, left: 0, width: 470, height: 870, objectFit: "cover", objectPosition: photo.pos }} />
  </div>
);

export const ChovyCompare: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CK;
  const lIn = wa(0, "year"), lVal = wa(0, "nine") - 2, rIn = wa(0, "biggest") - 4, rVal = wa(0, "seven");
  const ko = (a: number, n = 8) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: easeOut });
  const pop = (a: number) => interpolate(f, [a, a + 6], [0, 1], clamp);
  const x0 = 480, x1 = 1440;
  return (
    <AbsoluteFill>
      <Concrete />
      <Panel side="l" o={ko(lIn)} title="CHOVY ALL YEAR" sub="2026 SEASON AVERAGE" photo={PHOTO_L} />
      <Panel side="r" o={ko(rIn)} title="CHOVY VS BLG" sub="WORLDS FINAL · 14 NOV 2026" photo={PHOTO_R} />
      <div style={{ position: "absolute", left: x0, width: x1 - x0, top: 70, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 64, letterSpacing: 2, color: INK, opacity: ko(lIn) }}>ALL YEAR VS THE FINAL</div>
      {ROWS.map((r, i) => {
        const la = r.big ? lVal + 4 : lIn + 6 + i * 5, ra = r.big ? rVal : rIn + 6 + i * 5;
        const lo = pop(la), ro = pop(ra), labelO = pop(Math.min(la, ra));
        const chk = r.big ? pop(rVal + 10) : ro;
        const y = r.big ? 330 : 240 + i * 96;
        const fs = r.big ? 120 : 60;
        return (
          <div key={r.label} style={{ position: "absolute", left: x0, width: x1 - x0, top: y, height: r.big ? 160 : 80, display: "flex", alignItems: "center",
            borderTop: r.big ? `2px solid rgba(242,242,238,${0.25 * labelO})` : undefined, paddingTop: r.big ? 16 : 0 }}>
            <div style={{ width: 280, display: "flex", justifyContent: "flex-end", alignItems: "center", gap: 14, opacity: lo, transform: `translateY(${(1 - lo) * 10}px)` }}>
              <Check on={r.better === "l"} o={chk} />
              <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: fs, color: r.better === "l" && chk > 0.5 ? JX.good : INK, whiteSpace: "nowrap" }}>{r.l}</span>
            </div>
            <div style={{ flex: 1, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: r.big ? 56 : 46, lineHeight: 1, letterSpacing: 1.5, color: "#C3C9D1", opacity: labelO }}>{r.label}</div>
            <div style={{ width: 280, display: "flex", alignItems: "center", gap: 14, opacity: ro, transform: `translateY(${(1 - ro) * 10}px)` }}>
              <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: fs, color: r.better === "r" ? JX.good : INK, whiteSpace: "nowrap" }}>{r.r}</span>
              <Check on={r.better === "r"} o={chk} />
            </div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: x0, width: x1 - x0, top: 620, display: "flex", alignItems: "center", opacity: pop(wa(0, "knight")), borderTop: "2px solid rgba(242,242,238,0.25)", paddingTop: 30 }}>
        <div style={{ flex: 1, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 46, letterSpacing: 1.5, color: "#C3C9D1" }}>KNIGHT IN THE SAME FINAL</div>
        <div style={{ width: 280, fontFamily: OSW, fontWeight: 700, fontSize: 120, color: INK }}>8.5</div>
      </div>
      <Subs show={sub} ids={IDS} texts={T} clock={CK} />
    </AbsoluteFill>
  );
};
