// Draft 8 graphics (overnight 2 to 3 Dec 2026). Plan: psych-video/PLAN-CURRENT.md, lines: draft-v8/SCRIPT-DRAFT8.md,
// on-screen list: draft-v8/SHOT-LIST-DRAFT8.md. Timing: src/data/vo_d8.json (estimated until the draft 8 voice exists).
// Every graphic names the Jxmy frame folder it copies (video-research/jxmy-graphs/videos/<id>/graphs/<g..>/).
import React from "react";
import { AbsoluteFill, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER } from "./jx";
import { Subs, clamp, voClock8 } from "./lk";

const BG = "#0B0B0B", LINE = "#D9D9D6", AX = "#8C8C8C";
const ITAL: React.CSSProperties = { fontFamily: INTER, fontStyle: "italic", fontWeight: 800, letterSpacing: 0.5 };
const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });

/* ===================================== [D4] losers picking blue side, by year =====================================
 * Ref: Jxmy "Are NBA Players Getting Too Good At Basketball?" (NKrTSqZXOI8) g07 line-chart offense-throughout-years-draw,
 * 6:11-6:23, and g08 (series label under the title), frames opened: g07/strip_p01.jpg, g08/frames/f_07m20.50s.jpg.
 * Measured: [F 6:11.50] hard cut to a near-black chart: italic heavy caps title centred at the top, a small italic series
 * label under it, a thin y-axis on the left, the x-axis with SEASON under it; [F 6:12.00-6:14.75] the line draws left to
 * right in about 3 s (linear-ish, eases at the end), then holds. Ours keeps that grammar but sized for 9 points and for
 * a phone (ay draft 7 note 24 called the thin version unreadable): 6 px line, 28 px labels, values on the two years said.
 * Data: research/mind-games/mg_tests.json side_choice.by_year_chose_blue_pct (losers choosing the side, LCK/LPL/LEC/LCS/
 * MSI/Worlds 2017-2025, 2,485 games): 54.2 49.5 53.9 66.7 71.4 79.4 87.6 80.6 92.0; chose blue: won 50.1%, expected 50.1%
 * (Elo plus the normal blue edge). */
const BLUE = [54.2, 49.5, 53.9, 66.7, 71.4, 79.4, 87.6, 80.6, 92.0];
const CD4 = voClock8(["D4"]);
export const D4_DUR = CD4.dur + 20;
export const BlueSide: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CD4;
  const X0 = 300, X1 = 1640, Y0 = 900, Y1 = 260; // 40% at Y0, 100% at Y1
  const xv = (i: number) => X0 + (i * (X1 - X0)) / 8;
  const yv = (p: number) => Y0 - ((p - 40) / 60) * (Y0 - Y1);
  const head = eo(f, 0, 10);
  const p17 = eo(f, wa(0, "2017"), 10);
  const draw = io(f, wa(0, "half"), Math.max(30, wa(0, "2025") - wa(0, "half")));
  const n92 = eo(f, wa(0, "ninety"), 10);
  const worth = eo(f, wa(0, "worth"), 12);
  // partial polyline up to draw
  const segs = draw * 8;
  const pts: [number, number][] = [[xv(0), yv(BLUE[0])]];
  for (let i = 1; i <= 8; i++) {
    const t = Math.min(1, Math.max(0, segs - (i - 1)));
    if (t <= 0) break;
    pts.push([xv(i - 1) + (xv(i) - xv(i - 1)) * t, yv(BLUE[i - 1]) + (yv(BLUE[i]) - yv(BLUE[i - 1])) * t]);
  }
  const path = pts.map((p, i) => `${i ? "L" : "M"}${p[0]} ${p[1]}`).join(" ");
  return (
    <AbsoluteFill style={{ background: BG }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 60, textAlign: "center", opacity: head }}>
        <div style={{ ...ITAL, fontSize: 60, color: JX.ink }}>TEAMS THAT LOST, PICKING THEIR SIDE</div>
        <div style={{ ...ITAL, fontWeight: 500, fontSize: 30, color: JX.blue, marginTop: 10 }}>HOW OFTEN THEY TOOK BLUE</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {[40, 50, 60, 70, 80, 90, 100].map((v) => (
          <g key={v}>
            <line x1={X0 - 20} x2={X1 + 20} y1={yv(v)} y2={yv(v)} stroke="#fff" strokeOpacity={v === 50 ? 0.28 : 0.07} strokeWidth={2} strokeDasharray={v === 50 ? "12 10" : undefined} />
            <text x={X0 - 36} y={yv(v) + 9} textAnchor="end" fontFamily={INTER} fontWeight={600} fontSize={26} fill={AX}>{v}%</text>
          </g>))}
        <line x1={X0 - 20} x2={X0 - 20} y1={Y1 - 20} y2={Y0} stroke={AX} strokeWidth={2} />
        <line x1={X0 - 20} x2={X1 + 20} y1={Y0} y2={Y0} stroke={AX} strokeWidth={2} />
        {BLUE.map((_, i) => <text key={i} x={xv(i)} y={Y0 + 42} textAnchor="middle" fontFamily={INTER} fontWeight={600} fontSize={26} fill={AX}>{2017 + i}</text>)}
        <text x={X1 + 26} y={yv(50) - 12} textAnchor="end" fontFamily={INTER} fontStyle="italic" fontWeight={600} fontSize={22} fill={AX}>HALF THE TIME</text>
        {draw > 0 && <path d={path} fill="none" stroke={JX.blue} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round" />}
        <circle cx={xv(0)} cy={yv(BLUE[0])} r={11 * p17} fill={JX.blue} />
        <circle cx={xv(8)} cy={yv(BLUE[8])} r={11 * n92} fill={JX.blue} />
      </svg>
      <div style={{ position: "absolute", left: xv(0) + 10, width: 160, top: yv(BLUE[0]) - 84, textAlign: "left", opacity: p17, ...ITAL, fontSize: 44, color: JX.ink }}>54%</div>
      <div style={{ position: "absolute", left: xv(8) - 90, width: 180, top: yv(BLUE[8]) - 86, textAlign: "center", opacity: n92, ...ITAL, fontSize: 60, color: JX.blue }}>92%</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: Y0 + 82, textAlign: "center", ...ITAL, fontWeight: 600, fontSize: 24, color: AX, opacity: head }}>SEASON</div>
      {/* "worth exactly the normal blue side edge and nothing more" (chose blue: won 50.1%, expected 50.1%) */}
      <div style={{ position: "absolute", left: X0 + 40, top: Y1 + 10, opacity: worth, transform: `translateY(${(1 - worth) * 12}px)`, background: "#161616", border: "2px solid #2A2A2A", padding: "16px 26px" }}>
        <div style={{ ...ITAL, fontSize: 26, color: JX.mute }}>WHEN THEY TOOK BLUE</div>
        <div style={{ display: "flex", gap: 40, marginTop: 6, alignItems: "baseline" }}>
          <div><span style={{ ...ITAL, fontSize: 54, color: JX.ink }}>50.1%</span><span style={{ ...ITAL, fontWeight: 600, fontSize: 22, color: JX.mute, marginLeft: 10 }}>WON</span></div>
          <div><span style={{ ...ITAL, fontSize: 54, color: JX.grey }}>50.1%</span><span style={{ ...ITAL, fontWeight: 600, fontSize: 22, color: JX.mute, marginLeft: 10 }}>EXPECTED</span></div>
        </div>
      </div>
      <Subs show={sub} ids={["D4"]} texts={CD4.texts} clock={CD4} />
    </AbsoluteFill>
  );
};

/* ===================================== [D3] surprise picks: expected vs won =====================================
 * Ref: Jxmy "This MVP Race Makes No Sense" (eatF7QHwga4) g07 line-chart expectation-vs-performance, 6:44-7:48, frames
 * opened: g07/strip_p01.jpg and g07/frames/f_07m08.75s.jpg. Measured [F 7:08.75]: grey title box with a dark pill
 * subtitle; on the right a dark panel column, one block per team: two small caps labels ("PROJECTED PRE-SEASON WINS" /
 * "EXPECTED TOTAL WINS"), the first number big in cream Oswald, a thin arrow, then the second number appears with the
 * difference in brackets, small and muted. Ours uses only that panel grammar, enlarged to fill the frame with one block per
 * game type (no slope line: ay disliked the line between logos on the peaking graph, draft 6 note 23).
 * Data: research/mind-games/mg_tests.json surprise_picks (a champion no one had picked in LCK/LPL/LEC/LCS/MSI/Worlds in the
 * previous 60 days, 2017-2026): regular season 1,210 team-games, won 50.0%, expected 50.3%; playoffs + MSI/Worlds 309,
 * won 52.1%, expected 48.2%, +3.9 (95% range -1.4 to +9.2). Expected = Elo plus the normal blue-side edge. */
// Draft 8.1 cut (2 Dec): [D3] plays on its own line, so the clip is clocked to D3.mp3 alone and starts at its first word;
// the title box is on from frame 0 (D2 has just said "surprise picks").
const CD23 = voClock8(["D3"]);
const D3_S0 = 0;
export const D3_DUR = CD23.dur - D3_S0 + 20;
const CREAM = "#ECE7D8";
export const SurprisePicks: React.FC<{ sub?: boolean }> = ({ sub = true }) => (
  <Sequence from={-D3_S0} layout="none"><SurprisePicksIn sub={sub} /></Sequence>
);
const SurprisePicksIn: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const wa = (i: number, t: string, n?: number) => CD23.wa(i, t, n);
  const head = eo(f, D3_S0, 10);
  const rows = [
    { t: "REGULAR SEASON", n: "1,210 GAMES", ex: "50.3%", won: "50.0%", d: "−0.3%", col: JX.grey, a: wa(0, "regular"), b: wa(0, "nothing") },
    { t: "PLAYOFFS + INTERNATIONAL", n: "309 GAMES", ex: "48.2%", won: "52.1%", d: "+3.9%", col: JX.good, a: wa(0, "playoffs"), b: wa(0, "four") },
  ];
  const maybe = eo(f, wa(0, "nothing", 2), 12);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #1C1D1B, #0E0F0E)" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 50, display: "flex", justifyContent: "center", opacity: head }}>
        <div style={{ background: JX.box, padding: "10px 46px 14px", textAlign: "center" }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 62, letterSpacing: 4, color: JX.dark, lineHeight: 1.05 }}>SURPRISE PICKS</div>
          <div style={{ display: "inline-block", marginTop: 8, background: JX.dark, color: JX.ink, fontFamily: INTER, fontWeight: 800, fontSize: 17, letterSpacing: 1, padding: "6px 22px", borderRadius: 30 }}>A CHAMPION NOBODY HAD PLAYED IN TWO MONTHS · HOW OFTEN THEIR TEAM WON</div>
        </div>
      </div>
      {rows.map((r, i) => {
        const o = eo(f, r.a, 12), w = eo(f, r.b, 12);
        return (
          // council 8.1 fix 2: the playoffs row lights on "four" (green edge, brighter panel), so the +3.9 is the thing on screen
          <div key={i} style={{ position: "absolute", left: 360, width: 1200, top: 260 + i * 330, height: 290, background: i === 1 && w > 0 ? `rgba(${40 + 12 * w},${42 + 22 * w},${38 + 10 * w},0.9)` : "rgba(40,42,38,0.85)",
            border: i === 1 && w > 0 ? `${1 + 5 * w}px solid ${i === 1 && w > 0.5 ? JX.good : "#34362F"}` : "1px solid #34362F", boxSizing: "border-box", opacity: o, transform: `translateY(${(1 - o) * 16}px)` }}>
            <div style={{ position: "absolute", left: 50, top: 34, fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 2, color: CREAM }}>{r.t}<span style={{ fontFamily: INTER, fontWeight: 700, fontSize: 18, color: JX.mute, marginLeft: 18, letterSpacing: 1 }}>{r.n}</span></div>
            <div style={{ position: "absolute", left: 50, top: 112, width: 330, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 18, letterSpacing: 1, color: JX.mute }}>EXPECTED TO WIN</div>
            <div style={{ position: "absolute", left: 50, top: 140, width: 330, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 110, lineHeight: 1, color: CREAM }}>{r.ex}</div>
            <svg width={200} height={40} style={{ position: "absolute", left: 410, top: 182 }}><line x1={10} y1={20} x2={10 + 170 * w} y2={20} stroke={CREAM} strokeWidth={3} />{w > 0.9 && <path d="M168 12 L182 20 L168 28" fill="none" stroke={CREAM} strokeWidth={3} />}</svg>
            <div style={{ position: "absolute", left: 630, top: 112, width: 330, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 18, letterSpacing: 1, color: JX.mute, opacity: w }}>ACTUALLY WON</div>
            <div style={{ position: "absolute", left: 630, top: 140, width: 330, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 110, lineHeight: 1, color: CREAM, opacity: w }}>{r.won}</div>
            <div style={{ position: "absolute", left: 960, top: i === 1 ? 166 : 186, fontFamily: OSW, fontWeight: 700, fontSize: i === 1 ? 82 : 56, lineHeight: 1, color: r.col, opacity: w, transform: `scale(${i === 1 ? 0.8 + 0.2 * w : 1})`, transformOrigin: "0 50%" }}>{i === 1 ? r.d : `(${r.d})`}</div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 942, textAlign: "center", opacity: maybe, fontFamily: INTER, fontWeight: 800, fontSize: 26, letterSpacing: 1, color: JX.mute }}>
        THE REAL EDGE COULD BE ANYWHERE FROM −1.4% TO +9.2%, SO IT COULD STILL BE ZERO
      </div>
      <Subs show={sub} ids={["D3"]} texts={CD23.texts} clock={CD23} />
    </AbsoluteFill>
  );
};

/* ===================================== [D2] T1 vs Hanwha Life, game by game =====================================
 * Ref: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g09 timeline-list back-to-back-mvps-arrows, 6:59-7:17.5,
 * frames opened: g09/strip_p01.jpg. Measured: [F 7:01.00] a list on a warm near-black ground, one row per season: a small
 * square photo, the season and name in gold heavy italic caps, a small white italic line under it ("1 seed | 57 wins");
 * [F 7:01.50-7:03.00] the list slides up to the rows that matter; [F 7:03.00] a hand-written note on the left with thin
 * curved arrows to the rows it is about ("Back to back to back non 1-2 seed MVPs"); [F 7:06.00] a second note on the right.
 * Data: Oracle's Elixir (lol-second-goat/research/data/oracles-elixir, gameid order), LCK 2026 playoffs, 2 Sep 2026:
 * T1 won games 1 (29.7 min) and 2 (29.3), Hanwha Life won 3 (25.6), 4 (27.4) and 5 (27.9). Keria's Blitzcrank in game 2:
 * Sports Kyunghyang via research/MIND-GAMES.md. */
const CD2 = voClock8(["D2"]);
export const D2_DUR = voClock8(["D2", "D3"]).wa(0, "surprise") - 6 + 8; // unchanged: D2 runs to "surprise picks"
const WARM = "#1A1814", GOLDI = "#E9B949";
const GAMES = [
  { w: "T1", logo: "T1.png", note: "WON IN 30 MIN" }, { w: "T1", logo: "T1.png", note: "KERIA ON BLITZCRANK | WON IN 29 MIN" },
  { w: "HANWHA LIFE", logo: "Hanwha_Life_Esports.png", note: "WON IN 26 MIN" }, { w: "HANWHA LIFE", logo: "Hanwha_Life_Esports.png", note: "WON IN 27 MIN" },
  { w: "HANWHA LIFE", logo: "Hanwha_Life_Esports.png", note: "WON IN 28 MIN" },
];
export const SeriesHLE: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CD2;
  const head = eo(f, 0, 10);
  const next = wa(0, "next"), ser = wa(0, "series");
  const land = [0, 0, next, next + 7, next + 14];
  const note = eo(f, ser, 14);
  const X = 820, Y0 = 170, RH = 160;
  return (
    <AbsoluteFill style={{ background: WARM }}>
      <div style={{ position: "absolute", left: X, top: 70, ...ITAL, fontSize: 30, color: JX.mute, opacity: head }}>LCK PLAYOFFS 2026 · T1 VS HANWHA LIFE</div>
      {GAMES.map((g, i) => {
        const o = i < 2 ? head : eo(f, land[i], 10);
        const y = Y0 + i * RH;
        return (
          <div key={i} style={{ position: "absolute", left: X, top: y, height: RH - 24, display: "flex", alignItems: "center", gap: 28, opacity: o, transform: `translateY(${(1 - o) * 14}px)` }}>
            <div style={{ width: RH - 30, height: RH - 30, background: "#2A2721", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <Img src={staticFile(`logos/${g.logo}`)} style={{ width: "78%", height: "78%", objectFit: "contain" }} />
            </div>
            <div>
              <div style={{ ...ITAL, fontWeight: 900, fontSize: 50, color: GOLDI, lineHeight: 1.05 }}>GAME {i + 1}: {g.w}</div>
              <div style={{ ...ITAL, fontWeight: 500, fontSize: 28, color: JX.ink, marginTop: 4 }}>{g.note}</div>
            </div>
          </div>
        );
      })}
      {/* the note with curved arrows to games 3-5 */}
      <div style={{ position: "absolute", left: 150, width: 420, top: Y0 + 3 * RH - 10, textAlign: "center", fontFamily: "Caveat", fontWeight: 700, fontSize: 54, color: JX.ink, opacity: note }}>3 in a row,<br />and the series 3-2</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: note }}>
        {[2, 3, 4].map((i) => {
          const ty = Y0 + i * RH + (RH - 24) / 2, sx = 560, sy = Y0 + 3 * RH + 40;
          const p = Math.min(1, note * 1.2);
          return <path key={i} d={`M${sx} ${sy} Q ${(sx + X - 20) / 2} ${(sy + ty) / 2 - 40} ${X - 24} ${ty}`} fill="none" stroke={JX.ink} strokeWidth={3} strokeDasharray={400} strokeDashoffset={400 * (1 - p)} />;
        })}
      </svg>
      <Subs show={sub} ids={["D2"]} texts={CD2.texts} clock={CD2} />
    </AbsoluteFill>
  );
};

/* ===================================== [8i] Gen.G vs Chovy in big games, by year =====================================
 * Ref: Jxmy "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I) g05 diverging-bars point-diff-bars-
 * under-records, 4:41-4:56, frame opened: g05/frames/f_04m48.25s.jpg. Measured: two panels side by side on a dark green-
 * black ground; each has a big logo top left, the name in white heavy italic caps with a small italic line under it, and a
 * big italic number on the right with a small label over it; under that a bar chart from a zero line, green bars up and red
 * bars down, a small italic axis on the left. Ours: the same two panels, left GEN.G (the team), right CHOVY (him), one
 * bar per year 2022-2026; the big number is 2026's. ay script-8 note 9 keeps the point (the 2026 dip is his own).
 * Data: analysis/models-v2/REPORT-2.md "Chovy at Gen.G" table: lane gold at 15 in big games vs their own normal games.
 * Gen.G team average: -149 +42 -167 -181 +31. Chovy: -128 +126 -155 -231 -116. Photo: players/chovy.png (labelled). */
const C8I = voClock8(["8i"]);
export const L8I_DUR = C8I.dur + 20;
const YRS = [2022, 2023, 2024, 2025, 2026];
const TEAM = [-149, 42, -167, -181, 31], CHOVY = [-128, 126, -155, -231, -116];
const PANEL_BG = "#0F1513";
export const GenGvsChovy: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8I;
  const head = eo(f, 0, 10);
  const grow = io(f, 4, 26);
  const lit = eo(f, wa(0, "2026"), 10);
  const teamHit = eo(f, wa(0, "held"), 10), chovyHit = eo(f, wa(0, "didn"), 10);
  const panel = (x: number, vals: number[], hit: number, title: string, sub2: string, logo: React.ReactNode) => {
    const ZY = 640, PX = 0.95; // px per gold
    const BX = x + 120, SL = 130;
    const v26 = vals[4];
    return (
      <>
        <div style={{ position: "absolute", left: x, top: 90, opacity: head }}>{logo}</div>
        <div style={{ position: "absolute", left: x + 190, top: 108, opacity: head }}>
          <div style={{ ...ITAL, fontWeight: 900, fontSize: 40, color: JX.ink }}>{title}</div>
          <div style={{ ...ITAL, fontWeight: 500, fontSize: 24, color: JX.mute, marginTop: 4 }}>{sub2}</div>
        </div>
        <div style={{ position: "absolute", left: x + 640, width: 220, top: 96, textAlign: "center", opacity: hit }}>
          <div style={{ ...ITAL, fontWeight: 500, fontSize: 22, color: JX.ink }}>IN 2026</div>
          <div style={{ ...ITAL, fontWeight: 800, fontSize: 84, color: v26 >= 0 ? JX.good : JX.red, lineHeight: 1 }}>{v26 > 0 ? "+" : "−"}{Math.abs(v26)}</div>
        </div>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          {[200, 100, 0, -100, -200].map((v) => (
            <g key={v} opacity={head}>
              <line x1={BX - 30} x2={BX + 5 * SL} y1={ZY - v * PX} y2={ZY - v * PX} stroke="#fff" strokeOpacity={v === 0 ? 0.55 : 0.07} strokeWidth={v === 0 ? 2 : 1.5} />
              <text x={BX - 40} y={ZY - v * PX + 7} textAnchor="end" fontFamily={INTER} fontStyle="italic" fontWeight={600} fontSize={20} fill={JX.mute}>{v > 0 ? `+${v}` : v ? `−${-v}` : "0"}</text>
            </g>))}
          {vals.map((v, i) => {
            const h = Math.abs(v) * PX * grow, y = v >= 0 ? ZY - h : ZY;
            const col = v >= 0 ? JX.good : JX.red;
            const dim = i === 4 ? 1 : 1 - 0.6 * lit;
            return (
              <g key={i} opacity={dim}>
                <rect x={BX + i * SL + 14} y={y} width={SL - 28} height={h} fill={col} />
                <text x={BX + i * SL + SL / 2} y={ZY + (v >= 0 ? 34 : -14)} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={700} fontSize={24} fill={JX.ink}>{YRS[i]}</text>
                <text x={BX + i * SL + SL / 2} y={v >= 0 ? y - 12 : y + h + 30} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={24} fill={JX.ink} opacity={grow}>{v > 0 ? "+" : "−"}{Math.abs(v)}</text>
              </g>
            );
          })}
          <rect x={BX + 4 * SL + 4} y={ZY - 240} width={SL - 8} height={480} fill="none" stroke={JX.ink} strokeWidth={3} opacity={lit} />
        </svg>
      </>
    );
  };
  return (
    <AbsoluteFill style={{ background: PANEL_BG }}>
      {panel(60, TEAM, teamHit, "GEN.G AS A TEAM", "BIG GAMES VS NORMAL GAMES", <Img src={staticFile("logos/GenG.png")} style={{ width: 160, height: 160, objectFit: "contain" }} />)}
      {panel(1000, CHOVY, chovyHit, "CHOVY", "BIG GAMES VS NORMAL GAMES", <div style={{ width: 160, height: 160, borderRadius: "50%", overflow: "hidden", background: "#22262A" }}><Img src={staticFile("players/chovy.png")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 20%" }} /></div>)}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 940, textAlign: "center", ...ITAL, fontWeight: 600, fontSize: 24, color: JX.mute, opacity: head }}>LANE GOLD AHEAD AT 15 MINUTES, COMPARED WITH THEIR OWN NORMAL GAMES</div>
      <Subs show={sub} ids={["8i"]} texts={C8I.texts} clock={C8I} />
    </AbsoluteFill>
  );
};

/* ===================================== [m54] DRX vs EDG 2022: down 0-2, won 3-2 =====================================
 * Ref: the same Jxmy list as [D2], GPH4nK5sQ-8 g09 (strip_p01.jpg): rows with a square badge, gold italic caps, a white
 * italic line, and hand-written notes with thin curved arrows, one note on the left [F 7:03.00] and one on the right
 * [F 7:06.00]. Data: Oracle's Elixir, Worlds 2022 quarter-final, 23-24 Oct 2022: EDG won games 1 (35 min) and 2 (42),
 * DRX won 3 (42), 4 (39) and 5 (38). The 0-2 note: analysis/models-v2/m3_series_re.json comeback_from_0_2: 742 series,
 * came back 7.7%, the model (Elo updated after each game) expected 7.8%. */
const CM54 = voClock8(["m52"]); // 8.1: this series list now sits on [m52]; the 0-2 numbers moved to the m54 bars (D11)
export const M54_DUR = CM54.dur + 24;
const DRXG = [
  { w: "EDG", logo: "EDward_Gaming.png", note: "WON IN 35 MIN" }, { w: "EDG", logo: "EDward_Gaming.png", note: "WON IN 42 MIN" },
  { w: "DRX", logo: "DRX2022.png", note: "WON IN 42 MIN" }, { w: "DRX", logo: "DRX2022.png", note: "WON IN 39 MIN" }, { w: "DRX", logo: "DRX2022.png", note: "WON IN 38 MIN" },
];
export const SeriesDRX: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CM54;
  const head = eo(f, 0, 10);
  const back = wa(0, "drx"), land = [0, 0, back, back + 7, back + 14];
  const n2 = eo(f, wa(0, "three"), 14);
  const X = 760, Y0 = 170, RH = 160;
  const rowY = (i: number) => Y0 + i * RH + (RH - 24) / 2;
  const arrows = (sx: number, sy: number, rows: number[], tx: number, p: number) => rows.map((i) => (
    <path key={i} d={`M${sx} ${sy} Q ${(sx + tx) / 2} ${(sy + rowY(i)) / 2 - 40} ${tx} ${rowY(i)}`} fill="none" stroke={JX.ink} strokeWidth={3} strokeDasharray={500} strokeDashoffset={500 * (1 - Math.min(1, p * 1.2))} />));
  return (
    <AbsoluteFill style={{ background: WARM }}>
      <div style={{ position: "absolute", left: X, top: 70, ...ITAL, fontSize: 30, color: JX.mute, opacity: head }}>WORLDS 2022 QUARTER-FINAL · DRX VS EDG</div>
      {DRXG.map((g, i) => {
        const o = i < 2 ? head : eo(f, land[i], 10);
        return (
          <div key={i} style={{ position: "absolute", left: X, top: Y0 + i * RH, height: RH - 24, display: "flex", alignItems: "center", gap: 28, opacity: o, transform: `translateY(${(1 - o) * 14}px)` }}>
            <div style={{ width: RH - 30, height: RH - 30, background: "#2A2721", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <Img src={staticFile(`logos/${g.logo}`)} style={{ width: "78%", height: "78%", objectFit: "contain" }} />
            </div>
            <div>
              <div style={{ ...ITAL, fontWeight: 900, fontSize: 50, color: GOLDI, lineHeight: 1.05 }}>GAME {i + 1}: {g.w}</div>
              <div style={{ ...ITAL, fontWeight: 500, fontSize: 28, color: JX.ink, marginTop: 4 }}>{g.note}</div>
            </div>
          </div>
        );
      })}
      
      <div style={{ position: "absolute", left: 1350, width: 480, top: Y0 + 3 * RH - 20, textAlign: "center", fontFamily: "Caveat", fontWeight: 700, fontSize: 54, lineHeight: 1.1, color: JX.ink, opacity: n2 }}>3 in a row,<br />DRX win 3-2</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g opacity={n2}>{arrows(1420, Y0 + 3 * RH + 40, [2, 3, 4], X + 520, n2)}</g>
      </svg>
      <Subs show={sub} ids={["m52"]} texts={CM54.texts} clock={CM54} />
    </AbsoluteFill>
  );
};

/* ===================================== [m58] 100 games at 50%, one 5-game losing streak =====================================
 * Ref: Jxmy "Are NBA Players Getting Too Good At Basketball?" (NKrTSqZXOI8) g03 unit-chart blazers-home-games-logo-grid,
 * 3:50-4:02, frames opened: g03/strip_p01.jpg. Measured: [F 3:50.00-3:50.75] one icon per game in a grid on black, the rows
 * rising in from the bottom in under a second; a small legend either side of a centred two-line title at the top; [F 3:55.25
 * on] single games get marked one at a time while the rest stay. Ours: 100 games, 50 wins (green) and 50 losses (red), in
 * the order of one seeded shuffle that has exactly one 5-game losing run (games 32-36); the run is ringed on "five", and
 * the chance lands on "eighty". Data: analysis/models-v2/m7_momentum.json chance_5_loss_streak_in_100_at_50pct = 81.0. */
const SEQ = "WLLWWLWWLLWLLWWLLWLWLLLLWWWWLLWLLLLLWWWLLWLWWLLLLWLWWWWLLWWLLLLWLWWLLWLWLLWWLWLWLWLWLLWWLWWWWLWLWWWW";
const CM58 = voClock8(["m58"]);
export const M58_DUR = CM58.dur + 20;
export const StreakGrid: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CM58;
  const head = eo(f, 0, 10);
  const ring = eo(f, wa(0, "five"), 12), big = eo(f, wa(0, "eighty"), 12);
  const C = 10, S = 78, GX = 150, GY = 230;
  return (
    <AbsoluteFill style={{ background: "#050505" }}>
      <div style={{ position: "absolute", left: GX, width: C * S, top: 80, textAlign: "center", opacity: head }}>
        <div style={{ ...ITAL, fontSize: 40, color: JX.ink }}>100 GAMES AT A 50% WIN RATE</div>
        <div style={{ display: "flex", justifyContent: "center", gap: 40, marginTop: 10, ...ITAL, fontWeight: 600, fontSize: 24, color: JX.mute }}>
          <span><span style={{ display: "inline-block", width: 20, height: 20, borderRadius: 10, background: JX.good, marginRight: 10, verticalAlign: -2 }} />WIN</span>
          <span><span style={{ display: "inline-block", width: 20, height: 20, borderRadius: 10, background: JX.red, marginRight: 10, verticalAlign: -2 }} />LOSS</span>
        </div>
      </div>
      {SEQ.split("").map((c, i) => {
        const r = Math.floor(i / C), col = i % C;
        const o = eo(f, 2 + (9 - r) * 2, 8); // rows rise in from the bottom
        const inRun = i >= 31 && i <= 35;
        return <div key={i} style={{ position: "absolute", left: GX + col * S + 9, top: GY + r * S + 9 + (1 - o) * 30, width: S - 18, height: S - 18, borderRadius: "50%", background: c === "W" ? JX.good : JX.red, opacity: o * (inRun ? 1 : 1 - 0.55 * ring) }} />;
      })}
      <div style={{ position: "absolute", left: GX + 1 * S + 2, top: GY + 3 * S + 2, width: 5 * S - 4, height: S - 4, border: `5px solid ${JX.ink}`, borderRadius: S / 2, boxSizing: "border-box", opacity: ring }} />
      <div style={{ position: "absolute", left: 1040, width: 760, top: 380, textAlign: "center", opacity: big, transform: `scale(${0.92 + 0.08 * big})` }}>
        <div style={{ ...ITAL, fontWeight: 900, fontSize: 200, color: JX.ink, lineHeight: 1 }}>81%</div>
        <div style={{ ...ITAL, fontWeight: 600, fontSize: 30, color: JX.mute, marginTop: 16 }}>CHANCE OF AT LEAST ONE 5-GAME<br />LOSING STREAK IN 100 GAMES</div>
      </div>
      <Subs show={sub} ids={["m58"]} texts={CM58.texts} clock={CM58} />
    </AbsoluteFill>
  );
};
