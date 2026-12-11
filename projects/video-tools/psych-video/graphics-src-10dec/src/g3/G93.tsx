// Draft 9.3 graphics (4 Dec 2026), ay's notes of 4 Dec 09:24 (draft-v9/AY-NOTES-DRAFT9-2.md, FIX-PLAN-9-3.md).
// Lines and words: src/data/vo_p9.json (SCRIPT-10.md, scratch voice). Every word cue uses the strict clock (a missing word
// fails the render instead of hiding an element).
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER, Face } from "./jx";
import { Concrete, Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const SERIF = "Georgia, 'DejaVu Serif', 'Liberation Serif', serif";
const Lbl: React.FC<{ x: number; y: number; w?: number; o?: number; size?: number; col?: string; align?: "left" | "right" | "center"; children: React.ReactNode }> = ({ x, y, w = 400, o = 1, size = 30, col = JX.ink, align = "left", children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: align, opacity: o, fontFamily: INTER, fontWeight: 800, fontSize: size, color: col, lineHeight: 1.15 }}>{children}</div>
);
const Big: React.FC<{ x: number; y: number; w?: number; o?: number; size?: number; col?: string; align?: "left" | "right" | "center"; children: React.ReactNode }> = ({ x, y, w = 400, o = 1, size = 120, col = JX.ink, align = "left", children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: align, opacity: o, fontFamily: OSW, fontWeight: 700, fontSize: size, color: col, lineHeight: 1 }}>{children}</div>
);

/* ===== [20b + 17a] quote screen, option B (ay 4 Dec 09:42: A/B/C as suits). Ref: Jxmy GPH4nK5sQ-8 x06 (11:45-11:53,
 * video-research/sources-quotes/refs/jxmy-GPH-x06-11m50.5-serif-quote-on-photo.jpg): a real photo with empty space beside
 * the player, held clean, then the quote pops into the space in serif; nothing else of the source.
 * Ours: HD photo (cards92 chovy_w26_sf.jpg, Worlds 2026; the 2024 desk photo has his face where the text goes), slow push-in; the quote lands on "said" and stays through 17a;
 * source line under it. Quote: Inven post-match interview, April 2026, English translation (graphics-v3/pages/inven_cs_quote.png). */
const CQ = voClock9(["20b", "17a"]);
export const G93_Q_DUR = CQ.dur + 15;
export const QuoteApril: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tQ = CQ.wa(0, "said");
  const push = interpolate(f, [0, G93_Q_DUR], [1.0, 1.06], clamp);
  const q = eo(f, tQ, 8);
  return (
    <AbsoluteFill style={{ background: "#0d0e10", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${push})`, transformOrigin: "75% 40%" }}>
        <Img src={staticFile("cards/chovy_w26_sf.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "70% 30%" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(270deg, rgba(0,0,0,0) 35%, rgba(8,9,11,0.8) 60%, rgba(8,9,11,0.92) 100%)" }} />
      <div style={{ position: "absolute", left: 90, top: 300, width: 820, opacity: q, transform: `translateY(${(1 - q) * 16}px)` }}>
        <div style={{ fontFamily: SERIF, fontSize: 62, lineHeight: 1.22, color: "#F4F1EA", fontWeight: 700 }}>
          “In the current mid-lane meta, it’s fine to fall a bit behind in CS if you can leverage your team composition’s strengths.”
        </div>
        <div style={{ marginTop: 34, fontFamily: INTER, fontWeight: 800, fontSize: 26, letterSpacing: 1.5, color: JX.mute }}>CHOVY · INVEN INTERVIEW, APRIL 2026 · TRANSLATED</div>
      </div>
      <Subs show={sub} ids={["20b", "17a"]} texts={CQ.texts} clock={CQ} />
    </AbsoluteFill>
  );
};

/* ===== [M2] selfish as plain counts (ay N9). Ref: MachineLoLing grouped bars (chart-refs-2026-11-18/02, 15:24-15:38), the
 * same grammar as our H2 ComfortXY (ay liked plain X/Y, G19): groups on x, WON solid gold, EXPECTED outlined.
 * 9.4 (ay 5 Dec P5: whole game, not 15 min): d94_selfish_wholegame.json, Chovy's share of Gen.G's gold over the whole game
 * vs his own normal that year; expected = Elo only. */
const CM = voClock9(["M2"]);
export const G93_M2_DUR = CM.dur + 15;
export const SelfishThirds: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tG = Math.min(CM.wa(0, "three", 1), CM.wa(0, "checked"), 20), tF = CM.wa(0, "gold"), tAcc = CM.wa(0, "account"), tWon = CM.wa(0, "won"), tBar = CM.wa(0, "barely");
  const Z = 860, S = 2.7, B = 110;
  const groups = [
    { n: "LEAST SELFISH", s: "SMALLEST SHARE OF THE GOLD", x: 330, won: 168, exp: 152 },
    { n: "MIDDLE", s: "", x: 830, won: 152, exp: 153 },
    { n: "MOST SELFISH", s: "BIGGEST SHARE OF THE GOLD", x: 1330, won: 156, exp: 151 },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="DOES GEN.G WIN MORE WHEN CHOVY IS SELFISH?" sub="640 GEN.G GAMES SINCE 2022 · SPLIT BY CHOVY'S SHARE OF GEN.G'S GOLD, WHOLE GAME" o={eo(f, 0, 8)} cx={960} y={34} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, tG, 10) }}>
        {[0, 50, 100, 150].map((v) => (<g key={v}><line x1={250} x2={1740} y1={Z - v * S} y2={Z - v * S} stroke={v === 0 ? "#BFC3C9" : "rgba(255,255,255,0.1)"} strokeWidth={v === 0 ? 3 : 2} />
          <text x={230} y={Z - v * S + 9} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={26} fill={JX.mute}>{v}</text></g>))}
        <text x={230} y={Z - 160 * S - 30} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={22} fill={JX.mute}>GAMES</text>
      </svg>
      {groups.map((g, i) => {
        const a = io(f, tWon + i * 6, 16), b = io(f, tAcc + i * 6, 16);
        return (
          <div key={g.n} style={{ opacity: eo(f, tG + i * 5, 8) }}>
            <div style={{ position: "absolute", left: g.x, top: Z - g.exp * S * b, width: B, height: g.exp * S * b, border: "5px solid #E6E8EA", boxSizing: "border-box" }} />
            <Big x={g.x - 30} y={Z - g.exp * S - 64} w={B + 60} size={50} align="center" o={eo(f, tAcc + i * 6 + 12, 8)}>{g.exp}</Big>
            <div style={{ position: "absolute", left: g.x + B + 16, top: Z - g.won * S * a, width: B, height: g.won * S * a, background: JX.gold }} />
            <Big x={g.x + B - 14} y={Z - g.won * S - 64} w={B + 60} size={50} align="center" col={JX.gold} o={eo(f, tWon + i * 6 + 12, 8)}>{g.won}</Big>
            <Lbl x={g.x - 20} y={Z + 12} w={B + 40} align="center" size={20} o={b}>EXPECTED</Lbl>
            <Lbl x={g.x + B - 4} y={Z + 12} w={B + 40} align="center" size={20} col={JX.gold} o={a}>WON</Lbl>
            <Big x={g.x - 100} y={Z + 52} w={2 * B + 216} size={40} align="center" o={eo(f, tF, 8)}>{g.n}</Big>
            {g.s && <Lbl x={g.x - 100} y={Z + 100} w={2 * B + 216} align="center" size={20} col={JX.mute} o={eo(f, tF, 8)}>{g.s}</Lbl>}
          </div>);
      })}
      <Lbl x={1330} y={1010} w={560} size={22} col={JX.mute} o={eo(f, tAcc, 8)}>EXPECTED = FROM GEN.G'S STRENGTH (ELO)</Lbl>
      <div style={{ position: "absolute", left: 610, width: 700, top: 215, textAlign: "center", padding: "10px 0", border: `4px solid ${JX.ink}`, background: "#1B1D21", fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 3, color: JX.ink, opacity: eo(f, tBar, 8) }}>NO BIG DIFFERENCE</div>
      <Subs show={sub} ids={["M2"]} texts={CM.texts} clock={CM} />
    </AbsoluteFill>
  );
};

/* ===== [21n] abroad minus home: Chovy by year, then every mid (ay N10). Ref 1 (kept from LAB-21n, which ay liked at G1): one
 * gold line over the years, value at the ends. Ref 2: Jxmy Rlyp8PLqFS0 g02 ranked horizontal bars with a face per row, the
 * narrated row in the accent, the rest one neutral step; camera holds the whole list (16 rows fit, no climb needed).
 * Data: d92_1_chovy_home_abroad_by_year.csv (2023-26) and d92_1_mids_abroad_minus_home_2022_26.csv (16 mids, 30+ intl games). */
const C21 = voClock9(["21n"]);
export const G93_21_DUR = C21.dur + 15;
const MIDS: [string, string, number][] = [["KYEAHOO", "kyeahoo", 0.49], ["SHOWMAKER", "showmaker", 0.46], ["SCOUT", "scout", 0.39], ["XIAOHU", "xiaohu", 0.33], ["SHANKS", "shanks", 0.30],
  ["FAKER", "faker", 0.28], ["ZEKA", "zeka", 0.22], ["KNIGHT", "knight", 0.21], ["HUMANOID", "humanoid", 0.07], ["CREME", "creme", 0.02], ["QUAD", "quad", 0.01],
  ["YAGAO", "yagao", -0.01], ["QUID", "quid", -0.04], ["CHOVY", "chovy", -0.11], ["CAPS", "caps", -0.16], ["JOJOPYUN", "jojopyun", -0.32]];
export const MidsAbroad: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tKorea = C21.wa(0, "korea"), t23 = C21.wa(0, "2023"), tSlip = C21.wa(0, "slipped"), tWorse = C21.wa(0, "worse");
  const tUn = C21.wa(0, "unusual"), tFk = C21.wa(0, "faker"), tSm = C21.wa(0, "showmaker"), tSix = C21.wa(0, "sixteen"), tFive = C21.wa(0, "five");
  const part2 = f >= tUn - 6;
  // part 1: Chovy by year
  const yrs = [[2023, 0.15], [2024, -0.05], [2025, -0.16], [2026, -0.30]] as const;
  const LX = (i: number) => 520 + i * 300, LY = (v: number) => 560 - v * 900;
  const draw = interpolate(f, [t23, tWorse + 6], [0, 3], clamp);
  // part 2: ranked bars
  const Z = 1010, S = 1000, top = 215, rowH = 50;
  const rows = MIDS;
  const reveal = (i: number) => tSix + Math.round((i / rows.length) * 20);
  return (
    <AbsoluteFill>
      <Concrete />
      {!part2 && (
        <>
          <BoxTitle t="CHOVY: ABROAD MINUS HOME" sub="SKILL RATING (MY LAST VIDEO) · WORLDS AND MSI MINUS LCK" o={eo(f, 0, 8)} cx={960} y={34} />
          <div style={{ opacity: eo(f, 6, 8) }}><Face x={1240} y={300} r={64} col={JX.blue} src="knight.png" /></div>
          <Lbl x={1330} y={262} w={520} size={30} o={eo(f, 6, 8)}>KNIGHT: "CHOVY HAS CHANGED TOO MUCH"</Lbl>
          <Lbl x={160} y={250} w={700} size={30} col={JX.mute} o={eo(f, tKorea, 8)}>IN KOREA: STILL THE BEST LANER IN THE LCK</Lbl>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, t23 - 8, 8) }}>
            <line x1={420} x2={1500} y1={LY(0)} y2={LY(0)} stroke="#BFC3C9" strokeWidth={3} />
            <text x={1510} y={LY(0) - 14} fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.mute}>BETTER ABROAD ▲</text>
            <text x={1510} y={LY(0) + 34} fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.mute}>WORSE ABROAD ▼</text>
            {yrs.map(([y], i) => <text key={y} x={LX(i)} y={900} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={28} fill={JX.mute}>{y}</text>)}
            <polyline fill="none" stroke={JX.gold} strokeWidth={8} strokeLinejoin="round"
              points={yrs.slice(0, Math.floor(draw) + 1).map(([, v], i) => `${LX(i)},${LY(v)}`).concat(draw < 3 ? [`${LX(Math.floor(draw)) + (draw % 1) * 300},${LY(yrs[Math.floor(draw)][1] + (draw % 1) * (yrs[Math.min(3, Math.floor(draw) + 1)][1] - yrs[Math.floor(draw)][1]))}`] : []).join(" ")} />
            {yrs.map(([, v], i) => draw >= i ? <circle key={i} cx={LX(i)} cy={LY(v)} r={14} fill={JX.gold} /> : null)}
          </svg>
          <Big x={LX(0) - 100} y={LY(0.15) - 90} w={200} size={52} align="center" col={JX.gold} o={eo(f, t23, 8)}>+0.15</Big>
          <Big x={LX(3) - 100} y={LY(-0.30) + 26} w={200} size={52} align="center" col={JX.gold} o={eo(f, tWorse, 8)}>−0.30</Big>
        </>
      )}
      {part2 && (
        <>
          <BoxTitle t="ABROAD MINUS HOME, EVERY MID" sub="SKILL RATING 2022-26 · 16 MIDS WITH 30+ INTERNATIONAL GAMES" o={1} cx={960} y={20} />
          <div style={{ position: "absolute", left: 1010, top: top - 10, width: 3, height: rows.length * rowH + 10, background: "#BFC3C9" }} />
          <Lbl x={1030} y={top + rows.length * rowH + 6} w={500} size={22} col={JX.mute}>BETTER ABROAD ▶</Lbl>
          <Lbl x={490} y={top + rows.length * rowH + 6} w={500} size={22} col={JX.mute} align="right">◀ WORSE ABROAD</Lbl>
          {rows.map(([n, img, v], i) => {
            const y = top + i * rowH;
            const isC = img === "chovy", isHi = img === "faker" || img === "showmaker";
            const t = reveal(i);
            const g = io(f, Math.max(tUn, t - 4), 12);
            const col = isC ? JX.gold : "#C9CDD2";
            const lit = isC ? 1 : isHi ? 0.6 + 0.4 * eo(f, img === "faker" ? tFk : tSm, 8) : 0.6; // 9.6 (ay T245): eased, no one-frame pop
            const w = Math.abs(v) * S * g;
            const neg = v < 0;
            const fiveO = neg ? eo(f, tFive, 8) : 0; // 9.6 (ay T245 "JojoPyun glitching"): eased instead of a hard switch
            return (
              <div key={n} style={{ opacity: Math.max(lit, fiveO) }}>
                <Face x={neg ? Z + 40 : Z - 40} y={y + 22} r={21} col={col} src={`${img}.png`} />
                <div style={{ position: "absolute", left: neg ? Z + 70 : 0, width: neg ? 400 : Z - 70, top: y + 8, textAlign: neg ? "left" : "right", fontFamily: OSW, fontWeight: 700, fontSize: 28, letterSpacing: 1.5, color: col }}>{n}</div>
                <div style={{ position: "absolute", left: neg ? Z - w : Z + 3, top: y + 8, width: w, height: 30, background: isC ? JX.gold : "#8A9099" }} />
                {!isC && neg && <div style={{ position: "absolute", left: Z - w, top: y + 8, width: w, height: 30, background: "#D9443F", opacity: fiveO }} />}
                <div style={{ position: "absolute", left: neg ? Z - w - 110 : Z + w + 12, width: 100, top: y + 6, textAlign: neg ? "right" : "left", fontFamily: INTER, fontWeight: 800, fontSize: 26, color: col, opacity: g }}>{v > 0 ? `+${v.toFixed(2)}` : `−${Math.abs(v).toFixed(2)}`}</div>
              </div>);
          })}
        </>
      )}
      <Subs show={sub} ids={["21n"]} texts={C21.texts} clock={C21} />
    </AbsoluteFill>
  );
};

/* ===== [8m2] the measure, explained on screen before the graph (ay N14). Ref: Jxmy eatF7QHwga4 g08 pill split (one player
 * vs the group, two values side by side, words under each). Ours: Chovy's face and four teammate silhouettes; on "supposed
 * to win" a LOST AS THE FAVOURITE chip; then two bars down from a NORMAL line: HIS DROP and HIS TEAMMATES' DROP.
 * Illustrative bars (no numbers) until 8n gives them. */
const CMS = voClock9(["8m2"]);
export const G93_8M2_DUR = CMS.dur + 15;
export const MeasurePanel: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tRight = CMS.wa(0, "right"), tLost = CMS.wa(0, "lost"), tSup = CMS.wa(0, "supposed"), tNorm = CMS.wa(0, "normal"), tMates = CMS.wa(0, "teammates");
  const NY = 560;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="IS HE RIGHT ABOUT HIMSELF?" sub="HOW WE MEASURE IT" o={eo(f, 0, 8)} cx={960} y={34} />
      <div style={{ opacity: eo(f, Math.min(tLost, CMS.wa(0, "check")), 8) }}>
        <Face x={560} y={330} r={90} col={JX.gold} src="chovy.png" />
        <Lbl x={410} y={440} w={300} align="center" size={30}>THE PLAYER</Lbl>
        {[0, 1, 2, 3].map((k) => (
          <div key={k} style={{ position: "absolute", left: 1150 + k * 130 - 50, top: 280, width: 100, height: 100, borderRadius: "50%", background: "#3A3D43", border: "5px solid #8A9099", boxSizing: "border-box" }} />
        ))}
        <Lbl x={1100} y={440} w={500} align="center" size={30}>HIS FOUR TEAMMATES</Lbl>
      </div>
      <div style={{ position: "absolute", left: 660, width: 600, top: 150, textAlign: "center", padding: "8px 0", background: "#D9443F", fontFamily: INTER, fontWeight: 900, fontSize: 30, letterSpacing: 2, color: "#fff", opacity: eo(f, tSup, 8) }}>BEST OF FIVE LOST AS THE FAVOURITE</div>
      <div style={{ position: "absolute", left: 300, width: 1320, top: NY + 80, height: 3, background: "#BFC3C9", opacity: eo(f, tNorm - 6, 8) }} />
      <Lbl x={120} y={NY + 64} w={170} align="right" size={24} col={JX.mute} o={eo(f, tNorm - 6, 8)}>HIS OWN NORMAL</Lbl>
      <div style={{ position: "absolute", left: 480, top: NY + 83, width: 160, height: 240 * io(f, tNorm, 16), background: JX.gold }} />
      <Lbl x={400} y={NY + 340} w={320} align="center" size={26} col={JX.gold} o={eo(f, tNorm + 10, 8)}>HOW FAR HE DROPPED</Lbl>
      <div style={{ position: "absolute", left: 1290, top: NY + 83, width: 160, height: 150 * io(f, tMates, 16), border: "5px solid #E6E8EA", borderTop: "none", boxSizing: "border-box" }} />
      <Lbl x={1170} y={NY + 340} w={400} align="center" size={26} o={eo(f, tMates + 10, 8)}>HOW FAR HIS TEAMMATES DROPPED</Lbl>
      <Subs show={sub} ids={["8m2"]} texts={CMS.texts} clock={CMS} />
    </AbsoluteFill>
  );
};

/* ===== [8n] his drop next to his teammates' drop, every mid at once (ay N14: the old 0.4 vs 0.2 style, same labels on both
 * sides, meaning in every bar). Ref: Jxmy eatF7QHwga4 g09 paired bars per player (two bars per row, the player's in the
 * accent, the comparison in a neutral outline, value at the bar end). Ours: 15 mids with 8+ series lost as the favourite,
 * sorted by the gap; HIM solid, TEAMMATES outlined; the gap at the right as "+0.19 MORE" / "0.05 LESS".
 * Data: d92_3_mids_gap_lost_as_fav_min5.csv (n >= 8). */
const C8N = voClock9(["8n"]);
export const G93_8N_DUR = C8N.dur + 15;
const DROPS: [string, string, number, number][] = [["CHOVY", "chovy", 0.49, 0.30], ["XIAOHU", "xiaohu", 0.46, 0.29], ["KNIGHT", "knight", 0.31, 0.15], ["SHOWMAKER", "showmaker", 0.31, 0.16],
  ["PERKZ", "perkz", 0.51, 0.39], ["CAPS", "caps", 0.44, 0.37], ["JENSEN", "jensen", 0.39, 0.33], ["FAKER", "faker", 0.18, 0.15], ["JOJOPYUN", "jojopyun", 0.31, 0.31],
  ["HUMANOID", "humanoid", 0.20, 0.25], ["CREME", "creme", 0.29, 0.34], ["ROOKIE", "rookie", 0.37, 0.43], ["SCOUT", "scout", 0.23, 0.32], ["BDD", "bdd", 0.22, 0.39], ["YAGAO", "yagao", 0.02, 0.27]];
export const DropVsMates: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tFur = C8N.wa(0, "furthest"), tFk = C8N.wa(0, "faker"), tAll = C8N.wa(0, "twenty"), tHint = C8N.wa(0, "hint");
  const X0 = 470, S = 1150, top = 215, rowH = 50;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="HIS DROP vs HIS TEAMMATES' DROP" sub="BO5S LOST AS THE FAVOURITE · MIDS WITH 8+ · BELOW HIS OWN NORMAL" o={eo(f, 0, 8)} cx={800} y={14} />
      <div style={{ position: "absolute", left: 1240, top: 168, display: "flex", gap: 34, fontFamily: INTER, fontWeight: 800, fontSize: 22, color: JX.ink, opacity: eo(f, 4, 8) }}>
        <span style={{ display: "flex", alignItems: "center", gap: 10 }}><span style={{ width: 34, height: 16, background: "#C9CDD2", display: "inline-block" }} />HIS DROP</span>
        <span style={{ display: "flex", alignItems: "center", gap: 10 }}><span style={{ width: 34, height: 16, border: "3px solid #E6E8EA", boxSizing: "border-box", display: "inline-block" }} />TEAMMATES' DROP</span>
      </div>
      {DROPS.map(([n, img, own, mates], i) => {
        const y = top + i * rowH;
        const isC = img === "chovy", isF = img === "faker";
        const g = io(f, 6 + i * 3, 14);
        const lit = isC ? 1 : isF ? (f >= tFk ? 1 : 0.55) : 0.55;
        const col = isC ? JX.gold : "#C9CDD2";
        const gap = own - mates;
        return (
          <div key={n} style={{ opacity: f >= tFur ? lit : 0.9 }}>
            <Face x={X0 - 236} y={y + 24} r={20} col={col} src={`${img}.png`} />
            <div style={{ position: "absolute", left: 20, width: X0 - 290, top: y + 9, textAlign: "right", fontFamily: OSW, fontWeight: 700, fontSize: 28, letterSpacing: 1.5, color: col }}>{n}</div>
            <div style={{ position: "absolute", left: X0, top: y + 4, width: own * S * g, height: 20, background: isC ? JX.gold : "#C9CDD2" }} />
            <div style={{ position: "absolute", left: X0, top: y + 27, width: mates * S * g, height: 18, border: "3px solid #E6E8EA", boxSizing: "border-box" }} />
            <div style={{ position: "absolute", left: 1110, width: 360, top: y + 8, fontFamily: INTER, fontWeight: 800, fontSize: 24, color: col, opacity: g, whiteSpace: "nowrap" }}>
              {own.toFixed(2)} vs {mates.toFixed(2)}
            </div>
            <div style={{ position: "absolute", left: 1400, width: 420, top: y + 6, fontFamily: OSW, fontWeight: 700, fontSize: 28, letterSpacing: 1, color: gap > 0.005 ? (isC ? JX.gold : "#E6E8EA") : JX.mute, opacity: g, whiteSpace: "nowrap" }}>
              {Math.abs(gap) < 0.005 ? "THE SAME" : gap > 0 ? `${gap.toFixed(2)} MORE THAN THEM` : `${(-gap).toFixed(2)} LESS THAN THEM`}
            </div>
          </div>);
      })}
      <div style={{ position: "absolute", left: X0 - 3, top: top - 6, width: 3, height: DROPS.length * rowH + 6, background: "#BFC3C9" }} />
      <Lbl x={X0} y={top + DROPS.length * rowH + 4} w={600} size={22} col={JX.mute}>DROPPED FURTHER BELOW HIS NORMAL ▶</Lbl>
      <div style={{ position: "absolute", left: 1180, width: 680, top: 1000, textAlign: "center", padding: "6px 0", background: "#1B1D21", border: `3px solid ${JX.ink}`, fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.ink, opacity: eo(f, tAll, 8) }}>ALL 21 OF HIS LOSSES: HE DROPS LESS THAN THEM</div>
      <div style={{ position: "absolute", left: 1180, width: 680, top: 1046, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 22, color: JX.mute, opacity: eo(f, tHint, 8) }}>10 SERIES: A HINT, NOT PROOF</div>
      <Subs show={sub} ids={["8n"]} texts={C8N.texts} clock={C8N} />
    </AbsoluteFill>
  );
};

/* ===== [R1] regions' reputation, a panel instead of gameplay (ay N18). Ref: our R3 kit (flags, Jxmy GPH4nK5sQ-8 g01 board of
 * badges lighting one by one). Ours: four flags land on "regions", a "SHRINKS AT WORLDS?" stamp on "reputation", then the
 * question BETTER OR WORSE THAN THEY SHOULD? on "better". */
const CR1 = voClock9(["R1"]);
export const G93_R1_DUR = CR1.dur + 15;
export const RegionsQ: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tChovy = CR1.wa(0, "chovy"), tReg = CR1.wa(0, "regions"), tRep = CR1.wa(0, "reputation"), tBet = CR1.wa(0, "better");
  const regs = [["kr", "KOREA"], ["cn", "CHINA"], ["eu", "EUROPE"], ["us", "NORTH AMERICA"]];
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ opacity: 1 - eo(f, tReg, 8) }}>
        <Face x={960} y={460} r={150} col={JX.gold} src="chovy.png" />
        <Big x={560} y={650} w={800} size={56} align="center" o={eo(f, tChovy - 4, 8)}>"SHRINKS AT WORLDS"</Big>
      </div>
      {regs.map(([fl, n], i) => {
        const o = eo(f, tReg + i * 5, 8);
        const x = 220 + i * 390;
        return (
          <div key={fl} style={{ opacity: o, transform: `translateY(${(1 - o) * 20}px)` }}>
            <Img src={staticFile(`flags/${fl}.png`)} style={{ position: "absolute", left: x, top: 330, width: 300, height: 225, border: "3px solid rgba(255,255,255,0.3)", objectFit: "cover" }} />
            <Big x={x - 50} y={580} w={400} size={44} align="center">{n}</Big>
          </div>);
      })}
      <div style={{ position: "absolute", left: 610, width: 700, top: 180, textAlign: "center", padding: "8px 0", border: `4px solid ${JX.ink}`, background: "#1B1D21", fontFamily: OSW, fontWeight: 700, fontSize: 48, letterSpacing: 3, color: JX.ink, opacity: eo(f, tRep, 8) }}>SHRINK AT WORLDS?</div>
      <Big x={260} y={760} w={1400} size={54} align="center" col={JX.gold} o={eo(f, tBet, 8)}>BETTER OR WORSE THAN THEY SHOULD?</Big>
      <Subs show={sub} ids={["R1"]} texts={CR1.texts} clock={CR1} />
    </AbsoluteFill>
  );
};

/* ===== [R6c] Nuguri's theory, quote option B (ay N19-N21). Ref: Jxmy GPH x06 as QuoteApril. Nuguri's photo left, his idea in
 * serif on the right (paraphrase, so no quote marks), source line. Then the three duties tick in as they're said.
 * Source: Nuguri on the LCK co-stream, reported by vocal.media "Faker's Worlds Secret Might Be an Empty Calendar" (Nov 2026). */
const CNG = voClock9(["R6c"]);
export const G93_NUG_DUR = CNG.dur + 15;
export const NuguriTheory: React.FC<{ sub?: boolean; anon?: boolean }> = ({ sub = true, anon = false }) => {  // 9.8: anon = ay dropped the Nuguri name (theory stays, Faker photo)
  const f = useCurrentFrame();
  const tQ = CNG.wa(0, "peak"), tN = CNG.wa(0, "one"), tShows = CNG.wa(0, "shows"), tSp = CNG.wa(0, "sponsor"), tFan = CNG.wa(0, "fan"), tAway = CNG.wa(0, "away");
  const items = [["SHOWS", tShows], ["SPONSOR SHOOTS", tSp], ["FAN EVENTS", tFan]] as const;
  return (
    <AbsoluteFill>
      <Concrete />
      <Big x={160} y={120} w={1600} size={64} align="center" o={eo(f, 0, 8) * (1 - eo(f, tN, 6))}>WHY WOULD A TEAM PEAK AT WORLDS?</Big>
      <div style={{ opacity: eo(f, tN, 8) }}>
        <div style={{ position: "absolute", left: 140, top: 210, width: 560, height: 700, overflow: "hidden", background: "radial-gradient(circle at 50% 30%, #2a2c31, #0d0e10)" }}>
          <Img src={staticFile(anon ? "players/faker.png" : "players/nuguri.png")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 15%" }} />
        </div>
        <div style={{ position: "absolute", left: 800, top: 230, width: 1000, fontFamily: SERIF, fontSize: 56, lineHeight: 1.25, color: "#F4F1EA", fontWeight: 700 }}>
          Faker looks stronger at Worlds because in Korea he barely has time to train.
        </div>
        <div style={{ position: "absolute", left: 800, top: 470, width: 1000, fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 1.5, color: JX.mute }}>{anon ? "A THEORY FROM THE LCK CO-STREAM · NOV 2026" : "NUGURI · LCK CO-STREAM · NOV 2026"}</div>
      </div>
      {items.map(([n, t], i) => (
        <div key={n} style={{ position: "absolute", left: 800, top: 560 + i * 90, display: "flex", alignItems: "center", gap: 20, opacity: eo(f, t, 8) }}>
          <div style={{ position: "relative", fontFamily: OSW, fontWeight: 700, fontSize: 52, letterSpacing: 2, color: JX.ink }}>
            {n}
            <div style={{ position: "absolute", left: -6, right: -6, top: "52%", height: 6, background: "#D9443F", transform: `scaleX(${io(f, tAway + i * 3, 10)})`, transformOrigin: "0 50%" }} />
          </div>
        </div>))}
      <Lbl x={800} y={850} w={900} size={30} col={JX.gold} o={eo(f, tAway, 8)}>AT WORLDS: MOST OF IT GOES AWAY</Lbl>
      <Subs show={sub} ids={["R6c"]} texts={CNG.texts} clock={CNG} />
    </AbsoluteFill>
  );
};

/* ===== [17b] cones v2 (ay 8.2 notes + 9.2 N7: BOTH dribblers start on the same frame, the distracted one slightly faster;
 * a better ball and cones). Layout ref kept from L11 (Jxmy WyYOm44eQyI g08 court diagram: thin pitch lines, tokens, gold
 * dotted path). Real-footage reference for the dribble motion (a footballer through cones) is still on the PC job list.
 * Ours: both balls leave on "dribble"; distracted finishes in 2.4 s, focused in 2.9 s (order of finishing as in Beilock,
 * Carr, MacMahon & Starkes 2002, exp. 2, not the measured times); traffic cones with a white band and a base; a football
 * with black patches that rolls (rotates with distance). WORSE lands on "worse" under the focused lane. */
const C17 = voClock9(["17b"]);
export const G93_17B_DUR = C17.dur + 20;
const CY0 = 900, CY1 = 300, CONES = [800, 680, 560, 440];
const slalom = (cx: number, p: number) => {
  const y = CY0 - (CY0 - CY1) * p;
  const ph = ((CY0 - y - 40) / 120) * Math.PI;
  return { x: cx + 115 * Math.sin(ph), y };
};
const easeRun = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
const Cone: React.FC<{ x: number; y: number; o: number; tip?: number }> = ({ x, y, o, tip = 0 }) => (
  <g opacity={o} transform={tip ? `translate(${tip * 34} ${tip * 10}) rotate(${tip * 78} ${x + 36} ${y + 26})` : undefined}>
    <rect x={x - 46} y={y + 18} width={92} height={14} rx={3} fill="#C9561C" />
    <path d={`M ${x - 10} ${y - 52} L ${x + 10} ${y - 52} L ${x + 36} ${y + 20} L ${x - 36} ${y + 20} Z`} fill="#F0782F" />
    <path d={`M ${x - 19} ${y - 24} L ${x + 19} ${y - 24} L ${x + 25} ${y - 6} L ${x - 25} ${y - 6} Z`} fill="#F4F1E8" />
  </g>
);
const Ball: React.FC<{ x: number; y: number; rot: number; ring?: string }> = ({ x, y, rot, ring }) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={34} fill="#F4F1E8" stroke={ring ?? "#0E0F0F"} strokeWidth={ring ? 6 : 3} />
    <g transform={`rotate(${rot})`}>
      <polygon points="0,-11 10,-4 7,9 -7,9 -10,-4" fill="#111" />
      {[0, 72, 144, 216, 288].map((a) => (<polygon key={a} transform={`rotate(${a}) translate(0 -27)`} points="0,-6 6,-2 4,5 -4,5 -6,-2" fill="#111" />))}
    </g>
  </g>
);
export const ConesV2: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tF = C17.wa(0, "dribble"), t0 = tF;  // ay 5 Dec P4: the run starts on "dribble", not before
  const _u = 0, tW = C17.wa(0, "worse"), tD = C17.wa(0, "distracted");
  const yr = eo(f, C17.wa(0, "2002"), 8), exp = eo(f, C17.wa(0, "experienced"), 8), foot = eo(f, C17.wa(0, "footballers"), 8);
  const pitch = eo(f, 0, 6), conesO = eo(f, C17.wa(0, "cones"), 6);
  const slow = easeRun(f, t0, 87), fast = easeRun(f, t0, 72);
  const lanes = [
    { cx: 560, p: slow, lab: "FOCUSED ON THEIR FOOT", lo: eo(f, tF, 8), tag: true },
    { cx: 1360, p: fast, lab: "DISTRACTED", lo: eo(f, tD, 8), tag: false },
  ];
  const worse = eo(f, tW, 8);
  const path = (cx: number, p: number) => { const n = Math.max(2, Math.round(p * 120)); let d = ""; for (let i = 0; i <= n; i++) { const q = slalom(cx, (p * i) / n); d += `${i ? " L" : "M"} ${q.x.toFixed(1)} ${q.y.toFixed(1)}`; } return d; };
  return (
    <AbsoluteFill style={{ background: "#121312" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 54, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 64, letterSpacing: 1, color: JX.ink, lineHeight: 1 }}>
        <span style={{ opacity: yr, color: JX.gold }}>2002</span><span style={{ opacity: exp }}>: EXPERIENCED</span><span style={{ opacity: foot }}> FOOTBALLERS</span>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {lanes.map((L, i) => (
          <g key={i}>
            <g opacity={pitch}>
              <rect x={L.cx - 280} y={CY1 - 50} width={560} height={CY0 - CY1 + 100} fill="#17301C" fillOpacity={0.35} stroke="#fff" strokeOpacity={0.3} strokeWidth={4} rx={6} />
              <line x1={L.cx - 280} x2={L.cx + 280} y1={CY1} y2={CY1} stroke="#fff" strokeOpacity={0.6} strokeWidth={4} />
              <line x1={L.cx - 280} x2={L.cx + 280} y1={CY0} y2={CY0} stroke="#fff" strokeOpacity={0.35} strokeWidth={4} strokeDasharray="12 10" />
            </g>
            {CONES.map((y, j) => <Cone key={j} x={L.cx} y={y} o={conesO} tip={L.tag && j === 1 ? interpolate(L.p, [0.36, 0.44], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) }) : 0} />)}
            {L.p > 0 && <path d={path(L.cx, L.p)} fill="none" stroke={JX.gold} strokeWidth={7} strokeDasharray="2 14" strokeLinecap="round" />}
            {(() => { const q = slalom(L.cx, L.p); return <g opacity={pitch}><Ball x={q.x} y={q.y} rot={L.p * 1400} ring={L.tag && worse > 0 ? JX.red : undefined} /></g>; })()}
          </g>
        ))}
      </svg>
      {lanes.map((L, i) => (
        <div key={i} style={{ position: "absolute", left: L.cx - 400, width: 800, top: CY0 + 60, textAlign: "center", opacity: L.lo, fontFamily: INTER, fontWeight: 800, fontSize: 46, letterSpacing: 1, color: JX.ink }}>{L.lab}</div>
      ))}
      <div style={{ position: "absolute", left: 360, width: 400, top: 150, textAlign: "center", opacity: worse, transform: `translateY(${(1 - worse) * 10}px)`, fontFamily: OSW, fontWeight: 700, fontSize: 60, color: JX.red, lineHeight: 1 }}>WORSE</div>
      <Subs show={sub} ids={["17b"]} texts={C17.texts} clock={C17} />
    </AbsoluteFill>
  );
};
