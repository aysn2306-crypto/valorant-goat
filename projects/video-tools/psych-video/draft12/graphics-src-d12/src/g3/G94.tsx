// Draft 9.4 graphics (5 Dec 2026), ay's notes on draft 9.3 (draft-v9/AY-NOTES-DRAFT9-3.md P13, P16, P18).
// ay: "who would ever want to just see 2 bars? You want to see it plotted on a graph" and "a different type of graph".
// Words: src/data/vo_p9.json (SCRIPT-10.md as of 5 Dec, scratch voice). Strict clock: a missing word fails the render.
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER, Face } from "./jx";
import { Concrete, Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const T: React.FC<{ x: number; y: number; w?: number; o?: number; size?: number; col?: string; align?: "left" | "right" | "center"; font?: string; children: React.ReactNode }> = ({ x, y, w = 400, o = 1, size = 30, col = JX.ink, align = "left", font = INTER, children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: align, opacity: o, fontFamily: font, fontWeight: font === OSW ? 700 : 800, fontSize: size, color: col, lineHeight: 1.1 }}>{children}</div>
);

/* ===== [38b] every Los Ratones game they were behind at 15, in order: two running totals that climb apart.
 * REF (open while rebuilding, 5 Dec): Jxmy "Free throw % of home vs away teams" (E-F0qcmdWRA g01, 1:10.5),
 * draft-v9/ref-rebuild-9.5/refs/38b_ref_*.jpg: two thin lines with arrowheads at their ends, the legend as big numbers top
 * left in each line's colour ("HOME - 76.2%"), faint grid every step, rotated axis name, small bold x labels.
 * Data: models-v3/d94b_ratones_behind_cumulative_timelines.json (Riot timelines, 5 Dec: 61 games behind at 15: NLC 2025 14,
 * EMEA Masters 2025 37, LEC 2026 10; won 37; the win-chance model at 15:00 expects 15.3). */
import RATJ from "../data/d94_ratones.json";
const RATS = RATJ as { lg: string; wc: number; ec: number }[];
const CR = voClock9(["38b"]);
export const G94_38B_DUR = CR.dur + 15;
export const RatonesRace: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tTr = CR.wa(0, "tracked"), tHund = CR.wa(0, "hundred"), tFifty = CR.wa(0, "sixty"), tWon = CR.wa(0, "thirty"), tNorm = CR.wa(0, "fifteen", 2);
  const X0 = 300, X1 = 1700, Y0 = 900, YS = 11.4; // 9.7 (ay N34): the y axis runs to the 61 games played, not 40
  const n = RATS.length, vx = (i: number) => X0 + ((X1 - X0) * i) / n, vy = (v: number) => Y0 - v * YS;
  const pW = io(f, tFifty, Math.max(30, tWon - tFifty + 20)) * n, pE = io(f, tNorm - 10, 40) * n;
  const pts = (key: "wc" | "ec", p: number) => {
    const out: [number, number][] = [[vx(0), vy(0)]]; const k = Math.floor(p);
    for (let i = 0; i < Math.min(k, n); i++) out.push([vx(i + 1), vy(RATS[i][key])]);
    if (k < n && p > k) { const a = k ? RATS[k - 1][key] : 0, b = RATS[k][key]; out.push([vx(k + (p - k)), vy(a + (b - a) * (p - k))]); }
    return out;
  };
  const Line: React.FC<{ ps: [number, number][]; col: string; done: number }> = ({ ps, col, done }) => {
    const d = ps.map(([x, y], i) => `${i ? "L" : "M"} ${x} ${y}`).join(" ");
    const [x2, y2] = ps[ps.length - 1], [x1, y1] = ps[Math.max(0, ps.length - 2)];
    const ang = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI;
    return (<g><path d={d} fill="none" stroke={col} strokeWidth={5} strokeLinejoin="round" />
      {ps.length > 1 && <path d="M 0 -9 L 16 0 L 0 9 Z" fill={col} opacity={done} transform={`translate(${x2} ${y2}) rotate(${ang})`} />}</g>);
  };
  const bands: [string, string, number, number][] = [["NLC", "NLC 2025", 0, 14], ["EM", "EMEA MASTERS 2025", 14, 51], ["LEC", "LEC 2026", 51, 61]];
  return (
    <AbsoluteFill>
      <Concrete />
      {/* QA T4 (9.7): no footage under the voice any more, so the question ("just luck?") opens on the Los Ratones logo,
          gone before the first line draws on "tracked" */}
      {(() => { const tL = CR.wa(0, "luck"), o = interpolate(f, [tL - 6, tL + 6, tTr - 12, tTr], [0, 0.9, 0.9, 0], clamp);
        return o > 0 ? <Img src={staticFile("logos/Los_Ratones.png")} style={{ position: "absolute", left: 960 - 180, top: 360, width: 360, height: 360, objectFit: "contain", filter: "invert(1)", opacity: o }} /> : null; })()}
      {/* 9.6 (ay T249/T251): title without a box (left, two weights), a plain-words key, the Los Ratones logo riding the head
          of its own line, both lines named at their ends, and the gap between them shaded and counted */}
      <div style={{ position: "absolute", left: 120, top: 40, opacity: eo(f, 0, 8) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 84, letterSpacing: 2, color: JX.ink, lineHeight: 1 }}>LOS RATONES <span style={{ color: JX.gold }}>FROM BEHIND</span></div>
        <div style={{ marginTop: 10, width: 760, height: 4, background: JX.gold }} />
      </div>
      {/* 9.7 (ay N34: "no one's reading all of that"): the explanation line under the title is gone */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, Math.min(tTr, 20), 10) }}>
        {[0, 10, 20, 30, 40, 50, 60].map((v) => (<g key={v}><line x1={X0} x2={X1} y1={vy(v)} y2={vy(v)} stroke="rgba(255,255,255,0.09)" strokeWidth={2} />
          <text x={X0 - 22} y={vy(v) + 8} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={22} fill={JX.mute}>{v}</text></g>))}
        <text x={X0 - 90} y={vy(30)} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.mute} transform={`rotate(-90 ${X0 - 90} ${vy(30)})`}>WINS</text>
        <line x1={X0} x2={X1} y1={vy(61)} y2={vy(61)} stroke={JX.ink} strokeOpacity={0.55} strokeWidth={3} strokeDasharray="14 10" opacity={eo(f, tFifty, 8)} />
        <text x={X1} y={vy(61) - 14} textAnchor="end" fontFamily={OSW} fontWeight={700} fontSize={34} fill={JX.ink} opacity={eo(f, tFifty, 8)}>61 GAMES PLAYED</text>
        {bands.map(([k, lab, a, b], i) => (
          <g key={k} opacity={eo(f, tHund + i * 6, 8)}>
            <rect x={vx(a) + 3} y={Y0 + 18} width={vx(b) - vx(a) - 6} height={5} fill={i === 2 ? JX.gold : "#5A5F66"} />
            <text x={(vx(a) + vx(b)) / 2} y={Y0 + 54} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={20} fill={i === 2 ? JX.gold : JX.mute}>{lab}</text>
          </g>))}
        <text x={X1} y={Y0 + 90} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute} opacity={eo(f, tFifty, 8)}>61 GAMES BEHIND AT 15 MIN, IN ORDER ▶</text>
        {pE > 0 && <Line ps={pts("ec", pE)} col="#BFC3C9" done={eo(f, tNorm + 30, 6)} />}
        {pW > 0 && <Line ps={pts("wc", pW)} col={JX.gold} done={eo(f, tWon, 6)} />}
      </svg>
      {(() => {
        const wps = pts("wc", pW), eps = pts("ec", pE);
        const [wx, wy] = wps[wps.length - 1], [ex, ey] = eps[eps.length - 1];
        const gapO = eo(f, tNorm + 34, 10);
        const area = pE >= n && pW >= n ? `M ${wps.map(([x, y]) => `${x} ${y}`).join(" L ")} L ${eps.slice().reverse().map(([x, y]) => `${x} ${y}`).join(" L ")} Z` : "";
        return (<>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
            {area && <path d={area} fill={JX.gold} opacity={0.14 * gapO} />}
          </svg>
          {pW > 0.3 && <div style={{ position: "absolute", left: wx - 44, top: wy - 44, width: 88, height: 88, borderRadius: 44, background: "#E9E6DF", border: `4px solid ${JX.gold}`, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <Img src={staticFile("logos/Los_Ratones.png")} style={{ width: 66, height: 66, objectFit: "contain" }} /></div>}
          <div style={{ position: "absolute", left: wx - 520, width: 460, top: wy - 40, textAlign: "right", fontFamily: OSW, fontWeight: 700, fontSize: 52, color: JX.gold, opacity: eo(f, tWon, 8) }}>LOS RATONES WON {Math.round(RATS[Math.max(0, Math.min(n, Math.floor(pW)) - 1)]?.wc ?? 0)}</div>
          <div style={{ position: "absolute", left: ex - 430, width: 420, top: ey + 22, textAlign: "right", whiteSpace: "nowrap", fontFamily: OSW, fontWeight: 700, fontSize: 40, color: "#BFC3C9", opacity: eo(f, tNorm + 30, 8) }}>A NORMAL TEAM · 15</div>
          {/* 9.7 (ay N34): an arrow between the two line ends with +22 (37 vs about 15), instead of "+22 MORE COMEBACKS" */}
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: gapO }}>
            <line x1={X1 + 40} x2={X1 + 40} y1={vy(15.3) - 6} y2={vy(37) + 22} stroke={JX.gold} strokeWidth={5} />
            <path d="M -12 0 L 12 0 L 0 -20 Z" fill={JX.gold} transform={`translate(${X1 + 40} ${vy(37) + 20})`} />
          </svg>
          <div style={{ position: "absolute", left: X1 + 58, top: (vy(15.3) + vy(37)) / 2 - 34, fontFamily: OSW, fontWeight: 700, fontSize: 60, color: JX.gold, opacity: gapO }}>+22</div>
        </>);
      })()}
      <Subs show={sub} ids={["38b"]} texts={CR.texts} clock={CR} />
    </AbsoluteFill>
  );
};

/* ===== [H2] comfort as a line (ay P16: not two bars, a graph type we haven't used). Veterans (300+ stage games), late picks
 * (7-10) in big games, win rate above Elo per 100 picks by how many earlier stage games he had on that champion.
 * REF (open while rebuilding, 5 Dec): Jxmy "The Hot Hand Effect" (E-F0qcmdWRA g05, 7:24.5), draft-v9/ref-rebuild-9.5/refs/H2_ref_*.jpg:
 * one smooth thin line, small dots, each value in italic in the line's colour above its dot, a zero line, a tick every 1,
 * category names under the points and a big axis name at the bottom.
 * Data: d94_comfort_line.csv: 0 games +3.3 (278 picks), 1-4 +0.8, 5-9 +0.1, 10-19 +2.0, 20-39 +2.9, 40+ +0.2. */
const CH = voClock9(["H2"]);
export const G94_H2_DUR = CH.dur + 15;
const COMF = [["FIRST TIME", 3.3], ["1-4", 0.8], ["5-9", 0.1], ["10-19", 2.0], ["20-39", 2.9], ["40+", 0.2]] as const;
export const ComfortLine: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tL = CH.wa(0, "lined"), tFirst = CH.wa(0, "first"), tTen = CH.wa(0, "ten"), tForty = CH.wa(0, "forty"), tElo = CH.wa(0, "elo"), tSafe = CH.wa(0, "safer");
  const X0 = 360, X1 = 1600, Z = 700, S = 70;
  const vx = (i: number) => X0 + ((X1 - X0) * i) / (COMF.length - 1), vy = (v: number) => Z - v * S;
  const reveal = [tFirst, tFirst + 8, tTen - 6, tTen, tForty - 6, tForty];
  const shown = (i: number) => eo(f, reveal[i], 10);
  // smooth line through the shown points (Catmull-Rom as cubic Beziers), like the ref's curve
  const P = COMF.map(([, v], i) => [vx(i), vy(v)] as [number, number]);
  const k = COMF.reduce((a, _, i) => (shown(i) > 0 ? i : a), -1);
  let d = "";
  if (k >= 0) {
    d = `M ${P[0][0]} ${P[0][1]}`;
    for (let i = 0; i < k; i++) {
      const p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(P.length - 1, i + 2)];
      const t = i + 1 === k ? shown(k) : 1;
      const lo = Math.min(p1[1], p2[1]), hi = Math.max(p1[1], p2[1]), cl = (y: number) => Math.max(lo, Math.min(hi, y)); // no overshoot: the curve never shows a value that isn't there
      const c1 = [p1[0] + (p2[0] - p0[0]) / 6, cl(p1[1] + (p2[1] - p0[1]) / 6)], c2 = [p2[0] - (p3[0] - p1[0]) / 6, cl(p2[1] - (p3[1] - p1[1]) / 6)];
      if (t >= 1) d += ` C ${c1[0]} ${c1[1]} ${c2[0]} ${c2[1]} ${p2[0]} ${p2[1]}`;
      else { const e = [p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t]; d += ` L ${e[0]} ${e[1]}`; }
    }
  }
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="DOES COMFORT WIN BIG GAMES?" sub="VETERANS' LATE PICKS IN BIG GAMES · WINS ABOVE ELO PER 100 PICKS" o={eo(f, 0, 8)} cx={960} y={34} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, Math.min(tL, 20), 10) }}>
        {[-2, -1, 0, 1, 2, 3, 4, 5].map((v) => (<g key={v}>
          <line x1={X0 - 80} x2={X1 + 60} y1={vy(v)} y2={vy(v)} stroke={v ? "rgba(255,255,255,0.05)" : "rgba(255,255,255,0.4)"} strokeWidth={2} />
          <text x={X0 - 100} y={vy(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={20} fill={JX.mute}>{v > 0 ? `+${v}` : v}</text></g>))}
        <text x={X1 + 60} y={vy(0) + 34} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={22} fill={JX.mute} opacity={eo(f, tElo, 10)}>0 = WHAT ELO EXPECTED</text>
        <path d={d} fill="none" stroke={JX.gold} strokeWidth={4} />
        {COMF.map(([lab, v], i) => (
          <g key={lab} opacity={shown(i)}>
            <circle cx={vx(i)} cy={vy(v)} r={9} fill={JX.gold} />
            <text x={vx(i)} y={vy(v) - 26} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={600} fontSize={32} fill={JX.gold}>{`+${v.toFixed(1)}`}</text>
          </g>))}
        {COMF.map(([lab], i) => <text key={lab} x={vx(i)} y={vy(-2) + 60} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={24} fill={JX.ink} opacity={eo(f, Math.min(tFirst, 30) + i * 3, 8)}>{lab}</text>)}
        <text x={(X0 + X1) / 2} y={vy(-2) + 120} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={34} fill={JX.ink} opacity={eo(f, Math.min(tFirst, 30), 8)}>GAMES HE'D PLAYED ON THAT CHAMPION BEFORE</text>
      </svg>
      <div style={{ position: "absolute", left: 560, width: 800, top: 200, textAlign: "center", padding: "10px 0", border: `4px solid ${JX.ink}`, background: "#1B1D21", fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 3, color: JX.ink, opacity: eo(f, tSafe, 8) }}>COMFORT ISN'T ANY SAFER</div>
      <Subs show={sub} ids={["H2"]} texts={CH.texts} clock={CH} />
    </AbsoluteFill>
  );
};

/* ===== [C6b] every top laner at Worlds 2026: his normal 2026 level -> his Worlds level, as arrows, most improved on top.
 * Ref: Jxmy arrow/dumbbell rows (eatF7QHwga4 g09 paired rows; arrows follow "improved"), face per row, narrated row gold.
 * Data: c16_graph_worlds2026_skill_vs_normal.csv, top laners with 8+ Worlds games and a 2026 normal of 20+ games (9 players;
 * Guigo left out: 6 games before Worlds). Skill rating from the League video, Worlds minus his own 2026 normal. */
const CT = voClock9(["C6b"]);
export const G94_C6B_DUR = CT.dur + 15;
const TOPS: [string, string, number, number][] = [
  ["THESHY", "theshy", 0.13, 0.45], ["369", "369", -0.02, 0.18], ["KIIN", "kiin", 0.64, 0.84], ["CANNA", "canna", 0.30, 0.47], ["DORAN", "doran", 0.13, 0.21],
  ["MYRWN", "myrwn", -0.02, 0.05], ["BIN", "bin", 0.47, 0.49], ["DHOKLA", "dhokla", 0.06, -0.04], ["THANATOS", "thanatos", 0.42, 0.22],
];
/** exact Worlds-minus-normal from c16_graph_worlds2026_skill_vs_normal.csv (the two ends above are rounded) */
const DELTA: Record<string, number> = { "369": 0.21, MYRWN: 0.08 };
export const TopsImproved: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tN = CT.wa(0, "normal"), tSec = CT.wa(0, "second"), tImp = CT.wa(0, "improved");
  const X0 = 560, X1 = 1560, lo = -0.2, hi = 1.0, vx = (v: number) => X0 + ((v - lo) / (hi - lo)) * (X1 - X0);
  const top = 196, rowH = 82;  // d12: 24 px up, the sub-line under the title is gone (A10), room for the axis title below
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="TOP LANERS AT WORLDS 2026" sub="SKILL RATING: HIS NORMAL 2026 LEVEL ▶ HIS WORLDS LEVEL" o={eo(f, 0, 8)} cx={960} y={34} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[0, 0.5, 1.0].map((v) => (<g key={v} opacity={eo(f, 6, 8)}><line x1={vx(v)} x2={vx(v)} y1={top - 20} y2={top + rowH * TOPS.length} stroke={v ? "rgba(255,255,255,0.1)" : "#BFC3C9"} strokeWidth={2} />
          <text x={vx(v)} y={top + rowH * TOPS.length + 34} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={24} fill={JX.mute}>{v.toFixed(1)}</text></g>))}
        {/* d12: x-axis title replaces the old sub-line (ay A10: no explanation lines under titles; every graph has real axes) */}
        <text x={(X0 + X1) / 2} y={top + rowH * TOPS.length + 78} textAnchor="middle" fontFamily={OSW} fontWeight={600} fontSize={30} letterSpacing={2} fill={JX.mute} opacity={eo(f, 6, 8)}>SKILL RATING: ○ NORMAL 2026 LEVEL ▶ WORLDS LEVEL</text>
        {TOPS.map(([n, , a, b], i) => {
          const y = top + i * rowH + rowH / 2, hl = n === "369", p = io(f, tN + 6 + i * 3, 18), x2 = vx(a + (b - a) * p), up = b >= a;
          const col = hl ? JX.gold : up ? "#C9CDD2" : JX.red;
          return (
            <g key={n} opacity={eo(f, Math.min(tN, 10) + i * 2, 8) * (hl || f < tSec ? 1 : 1 - 0.45 * eo(f, tSec, 10))}>
              <circle cx={vx(a)} cy={y} r={9} fill="none" stroke={col} strokeWidth={4} />
              <line x1={vx(a)} x2={x2 + (up ? -16 : 16) * (p > 0.05 ? 1 : 0)} y1={y} y2={y} stroke={col} strokeWidth={hl ? 9 : 6} />
              {p > 0.05 && <path d={up ? `M ${x2} ${y} L ${x2 - 22} ${y - 13} L ${x2 - 22} ${y + 13} Z` : `M ${x2} ${y} L ${x2 + 22} ${y - 13} L ${x2 + 22} ${y + 13} Z`} fill={col} />}
              <text x={Math.max(vx(a), vx(b)) + 36} y={y + 10} fontFamily={OSW} fontWeight={700} fontSize={30} fill={col} opacity={eo(f, tN + 24 + i * 3, 8)}>{(() => { const d = DELTA[n] ?? b - a; return `${d >= 0 ? "+" : ""}${d.toFixed(2)}`; })()}</text>
            </g>);
        })}
      </svg>
      {TOPS.map(([n, img], i) => {
        const y = top + i * rowH, hl = n === "369";
        return (
          <div key={n} style={{ opacity: eo(f, Math.min(tN, 10) + i * 2, 8) * (hl || f < tSec ? 1 : 1 - 0.45 * eo(f, tSec, 10)) }}>
            <div style={{ position: "absolute", left: 0, top: 0 }}><Face x={300} y={y + rowH / 2} r={32} col={hl ? JX.gold : "#5A5F66"} src={`${img}.png`} /></div>
            <T x={350} y={y + 22} w={200} size={30} col={hl ? JX.gold : JX.ink}>{n}</T>
          </div>);
      })}
      <div style={{ position: "absolute", left: 1560, width: 330, top: 186, padding: "10px 0", textAlign: "center", background: JX.gold, fontFamily: OSW, fontWeight: 700, fontSize: 38, color: JX.dark, opacity: eo(f, tImp, 8) }}>369: 2ND MOST IMPROVED</div>
      <Subs show={sub} ids={["C6b"]} texts={CT.texts} clock={CT} />
    </AbsoluteFill>
  );
};
