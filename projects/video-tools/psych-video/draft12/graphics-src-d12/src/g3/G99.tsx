// Draft 9.8 graphics (6 Dec 2026): ay's notes on draft 9.7 (AY-NOTES-DRAFT9-7.md) + ay 11:12 rule: references come from
// PROFESSIONAL creators' frames only (never our own League video), picked by the data's shape. Each component names the
// frame file that was open while building; side-by-sides in draft-v9/ref-sidebyside-9.8/.
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER } from "./jx";
import { Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const safe = (c: ReturnType<typeof voClock9>) => (i: number, t: string, n = 1) => { try { return c.wa(i, t, n); } catch { return 99999; } };
const GREEN = "#2F5E3A", MAROON = "#8E2232", GRIDL = "rgba(255,255,255,0.07)", TICK = "#B9BCC0";

/** Jxmy g07 ground (Rlyp8PLqFS0): flat near-black grey, four corner crosses */
export const JxGround: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: "#1C1D1C" }}>
    {[[30, 30], [1890, 30], [30, 1050], [1890, 1050]].map(([x, y], i) => (
      <div key={i} style={{ position: "absolute", left: x - 11, top: y - 11, width: 22, height: 22 }}>
        <div style={{ position: "absolute", left: 10, top: 0, width: 2, height: 22, background: "rgba(255,255,255,0.75)" }} />
        <div style={{ position: "absolute", top: 10, left: 0, height: 2, width: 22, background: "rgba(255,255,255,0.75)" }} />
      </div>))}
    {children}
  </AbsoluteFill>
);

/* ===== [F3] scaling champions in deciders (ay 9.7 P23/P24: "do champs that scale, like Kassadin or Mundo, win more later in a
 * series?" and "the graph is so plain, it's not even a graph").
 * REF (open while building): Jxmy "Luka Doncic Is The Worst Defender In NBA History" (Rlyp8PLqFS0) g07 diverging bars
 *  "IMPACT ON TEAM DEFENSE", video-research/jxmy-graphs/videos/Rlyp8PLqFS0/graphs/g07_.../frames/f_08m00.75s.jpg + strip_p01.jpg.
 *  Measured [F]: light title box top centre; tick row (−13..+13) across the top, thin vertical grid lines, white zero line;
 *  one row per player, bar from zero, value in bold white inside the bar's outer end, name in small caps on the zero side,
 *  face sitting on the bar's outer end; negatives one colour (green, top, longest first), positives the other (maroon,
 *  bottom, growing); rows land one after another about every 0.25 s (7:43.0-7:48.5), each bar growing ~0.25 s.
 * Ours: phase 1 = champion scaling scores (win chance in long games minus short games, non-decider games; c18 csv): six that
 *  scale most, six that scale least, champion icon on the bar end. Phase 2 (on "fearless"): the rows fold away and the same
 *  axis shows what out-scaling the enemy is worth: +1.6 in other games, −3.5 in fearless deciders (1.6 − 5.1, c18_deciders
 *  "fearless 2025-26": extra −5.1, CI −10.0 to −0.3), with the −5 gap bracket on "less". */
const CF3 = voClock9(["F3"]);
export const G99_F3_DUR = CF3.dur + 15;
const SCAL: [string, string, number][] = [
  ["KASSADIN", "Kassadin", 10.3], ["VLADIMIR", "Vladimir", 8.6], ["VIEGO", "Viego", 8.3], ["SHEN", "Shen", 8.0], ["VAYNE", "Vayne", 7.8], ["DR. MUNDO", "Dr_Mundo", 4.3],
  ["EZREAL", "Ezreal", -4.0], ["ZOE", "Zoe", -5.2], ["AHRI", "Ahri", -5.4], ["SETT", "Sett", -8.4], ["ZIGGS", "Ziggs", -10.5], ["JAYCE", "Jayce", -12.4],
];
export const ScalingChamps99: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CF3);
  const tRows = Math.min(w(0, "score"), 30), tKas = w(0, "kassadin"), tMun = w(0, "mundo"), tFea = w(0, "fearless"), tLess = w(0, "less");
  const ph = io(f, tFea, 22);
  const CX = 960, U = 52, TOP = 200, RH = 62;
  const X = (v: number) => CX + v * U;
  const ticks = Array.from({ length: 27 }, (_, i) => i - 13);
  return (
    <JxGround>
      <BoxTitle t="WHO SCALES?" o={eo(f, 0, 8) * Math.max(0, 1 - ph * 2)} cx={960} y={28} />
      <BoxTitle t="OUT-SCALING IN A DECIDER" o={Math.max(0, ph * 2 - 1)} cx={960} y={28} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, 4, 10) }}>
        {ticks.map((t) => <g key={t} opacity={t === 0 ? 1 : 1 - ph}>
          <line x1={X(t)} x2={X(t)} y1={TOP - 20} y2={TOP + 12 * RH + 10} stroke={t === 0 ? "rgba(255,255,255,0.9)" : GRIDL} strokeWidth={t === 0 ? 3 : 2} />
          <text x={X(t)} y={TOP - 34} textAnchor="middle" fontFamily={INTER} fontWeight={500} fontSize={22} fill={TICK}>{t > 0 ? `+${t}` : t < 0 ? `−${-t}` : "0"}</text></g>)}
        {/* phase 2 zooms the axis 2.2x: its own ticks, −6..+6 */}
        {Array.from({ length: 13 }, (_, i) => i - 6).filter((t) => t !== 0).map((t) => <g key={"z" + t} opacity={ph}>
          <line x1={CX + t * U * 2.2} x2={CX + t * U * 2.2} y1={TOP - 20} y2={TOP + 12 * RH + 10} stroke={GRIDL} strokeWidth={2} />
          <text x={CX + t * U * 2.2} y={TOP - 34} textAnchor="middle" fontFamily={INTER} fontWeight={500} fontSize={22} fill={TICK}>{t > 0 ? `+${t}` : `−${-t}`}</text></g>)}
      </svg>
      {/* phase 1: twelve champions */}
      {SCAL.map(([n, src, v], i) => {
        const pos = v > 0, row = pos ? i : i, y = TOP + row * RH;
        const t = tRows + i * 6, g = io(f, t, 10) * (1 - ph), len = Math.abs(v) * U * g;
        const hot = (n === "KASSADIN" && f >= tKas) || (n === "DR. MUNDO" && f >= tMun);
        const col = pos ? GREEN : MAROON;
        const end = pos ? CX + len : CX - len;
        return (<div key={n} style={{ opacity: eo(f, t, 6) * (1 - ph) }}>
          <div style={{ position: "absolute", top: y + 6, height: RH - 14, left: pos ? CX : end, width: len, background: col, outline: hot ? `3px solid ${JX.gold}` : "none" }} />
          <div style={{ position: "absolute", top: y + 12, width: 120, left: pos ? end - 128 : end + 8, textAlign: pos ? "right" : "left", fontFamily: OSW, fontWeight: 700, fontSize: 32, lineHeight: 1, color: "#FFFFFF", opacity: g > 0.6 ? 1 : 0 }}>{pos ? "+" : "−"}{Math.abs(v).toFixed(1)}</div>
          <div style={{ position: "absolute", top: y + 18, width: 260, left: pos ? CX - 276 : CX + 16, textAlign: pos ? "right" : "left", fontFamily: INTER, fontWeight: 800, fontSize: 21, letterSpacing: 1, color: hot ? JX.gold : "#E8E8E4" }}>{n}</div>
          <div style={{ position: "absolute", top: y - 2, left: (pos ? end + 6 : end - 60), width: 54, height: 54, borderRadius: 8, overflow: "hidden", border: `2px solid ${hot ? JX.gold : "rgba(255,255,255,0.5)"}`, boxSizing: "border-box", opacity: g }}>
            <Img src={staticFile(`champions/${src}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /></div>
        </div>);
      })}
      <div style={{ position: "absolute", left: 0, width: 1920, top: TOP + 12 * RH + 30, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 1, color: TICK, opacity: eo(f, tRows + 10, 8) * (1 - ph) }}>
        WIN CHANCE IN LONG GAMES MINUS SHORT GAMES (POINTS)</div>
      {/* phase 2: two rows on the same axis */}
      {[["OTHER GAMES", 1.6, GREEN, tFea + 24], ["FEARLESS GAME 3s + 5s", -3.5, MAROON, tFea + 38]].map(([n, v, col, t], i) => {
        const vv = v as number, y = 420 + i * 170, g = io(f, t as number, 14), len = Math.abs(vv) * U * 2.2 * g, pos = vv > 0;
        const end = pos ? CX + len : CX - len;
        return (<div key={n as string} style={{ opacity: eo(f, t as number, 6) }}>
          <div style={{ position: "absolute", top: y, height: 104, left: pos ? CX : end, width: len, background: col as string }} />
          <div style={{ position: "absolute", top: y + 22, width: 200, left: pos ? end + 18 : end - 218, textAlign: pos ? "left" : "right", fontFamily: OSW, fontWeight: 700, fontSize: 64, lineHeight: 1, color: "#FFFFFF" }}>{pos ? "+" : "−"}{Math.abs(vv).toFixed(1)}</div>
          <div style={{ position: "absolute", top: y + 36, width: 420, left: pos ? CX - 440 : CX + 20, textAlign: pos ? "right" : "left", fontFamily: INTER, fontWeight: 800, fontSize: 28, letterSpacing: 1, color: "#E8E8E4" }}>{n as string}</div>
        </div>);
      })}
      {(() => { const g = eo(f, tLess, 10), xa = CX + 1.6 * U * 2.2, xb = CX - 3.5 * U * 2.2, y = 780;
        return <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: g }}>
          <line x1={xa} x2={xa} y1={530} y2={y} stroke={JX.red} strokeWidth={3} strokeDasharray="8 8" />
          <line x1={xb} x2={xb} y1={700} y2={y} stroke={JX.red} strokeWidth={3} strokeDasharray="8 8" />
          <line x1={xa} x2={xa + (xb - xa) * g} y1={y} y2={y} stroke={JX.red} strokeWidth={5} />
          <text x={(xa + xb) / 2} y={y + 62} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={56} fill={JX.red}>−5.1 IN A DECIDER</text>
        </svg>; })()}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 900, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 1, color: TICK, opacity: eo(f, tFea + 24, 8) }}>
        POINTS OF WIN CHANCE FROM OUT-SCALING THE ENEMY · FEARLESS 2025-26</div>
      <Subs show={sub} ids={["F3"]} texts={CF3.texts} clock={CF3} />
    </JxGround>
  );
};

/* ===== [F4] big favourites in fearless (ay 9.7 P25: "great stuff, we need a more grand graph than just 2 bars").
 * REF (open while building): Jxmy "Why 7 Footers Are Taking Over" (E-F0qcmdWRA) g08 unit chart "EVERY 7 FOOTER DRAFTED
 *  BETWEEN 2015 AND 2024", video-research/jxmy-graphs/videos/E-F0qcmdWRA/graphs/g08_.../frames/f_11m12.50s.jpg. Measured [F]:
 *  one ring per item in rows (8 per row), the ones that matter stay bright, the rest grey out; gold heavy title on black.
 * Ours: one ring per best of five a team entered with an 80%+ Elo chance; left 2021-24 (72), right fearless 2025-26 (96).
 *  Upsets turn red on the words; under each grid what Elo expected vs what happened (12 vs 9.8 -> 22 vs 11.3, "2x").
 *  Gen.G vs KT, Worlds 2025 (87%, lost 1-3) gets its logos. Data: models-v3/c29_fearless_bo5.txt (80%+ table + list). */
const CF4 = voClock9(["F4"]);
export const G99_F4_DUR = CF4.dur + 15;
const hash = (i: number, s: number) => { let x = (i + 1) * 2654435761 + s * 97; x = (x ^ (x >>> 13)) * 1274126177; return ((x ^ (x >>> 16)) >>> 0) / 4294967296; };
const pickUpsets = (n: number, k: number, seed: number) => Array.from({ length: n }, (_, i) => i).sort((a, b) => hash(a, seed) - hash(b, seed)).slice(0, k);
export const FearlessUpsets99: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CF4);
  const tIn = Math.min(w(0, "compared"), 12), tEighty = w(0, "eighty"), tSix = w(0, "six"), tFea = w(0, "fearless", 2), tFour = w(0, "four"), tTwice = w(0, "twice"), tGen = w(0, "gen.g");
  const COLS = 12, SP = 54, R0 = 21;
  const panels = [
    { x: 150, n: 72, up: pickUpsets(72, 12, 3), t: tSix, title: "2021-24", lost: 12, exp: 9.8, rate: "1 IN 6" },
    { x: 1122, n: 96, up: pickUpsets(96, 22, 7), t: tFour, title: "FEARLESS 2025-26", lost: 22, exp: 11.3, rate: "ALMOST 1 IN 4" },
  ];
  const gx = panels[1].up[5];
  return (
    <JxGround>
      <BoxTitle t="BIG FAVOURITES IN A BEST OF FIVE" o={eo(f, 0, 8)} cx={960} y={28} />
      {/* 9.8: no text under the title (ay N34) */}
      {false &&       <div style={{ position: "absolute", left: 0, width: 1920, top: 128, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 26, letterSpacing: 1, color: TICK, opacity: eo(f, tEighty, 8) }}>EACH RING = A SERIES A TEAM WENT INTO WITH AN 80%+ CHANCE</div> }
      {panels.map((p, pi) => (
        <div key={pi}>
          <div style={{ position: "absolute", left: p.x, width: COLS * SP, top: 196, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 46, letterSpacing: 2, color: pi ? JX.gold : "#E8E8E4", opacity: eo(f, tIn + pi * 20, 8) }}>{p.title}</div>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
            {Array.from({ length: p.n }, (_, i) => {
              const cx = p.x + (i % COLS) * SP + SP / 2, cy = 300 + Math.floor(i / COLS) * SP;
              const k = p.up.indexOf(i), red = k >= 0 ? io(f, p.t + k * 2, 8) : 0;
              const o = eo(f, tIn + pi * 20 + (i % COLS) * 0.6 + Math.floor(i / COLS) * 1.5, 8);
              return <circle key={i} cx={cx} cy={cy} r={R0} fill={red > 0 ? `rgba(229,72,77,${red})` : "none"} stroke={red > 0.5 ? "#E5484D" : "rgba(235,235,230,0.85)"} strokeWidth={3} opacity={o * (red > 0 ? 1 : 1 - 0.45 * eo(f, p.t, 10))} />;
            })}
          </svg>
          <div style={{ position: "absolute", left: p.x, width: COLS * SP, top: 300 + Math.ceil(p.n / COLS) * SP + 4, display: "flex", justifyContent: "center", gap: 60, opacity: eo(f, p.t + 10, 8) }}>
            <div style={{ textAlign: "center" }}><div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 72, lineHeight: 1, color: "#E5484D" }}>{p.lost}</div><div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 22, color: TICK }}>LOST · {p.rate}</div></div>
            <div style={{ textAlign: "center" }}><div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 72, lineHeight: 1, color: "#E8E8E4" }}>{p.exp}</div><div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 22, color: TICK }}>ELO EXPECTED</div></div>
          </div>
        </div>))}
      {(() => { const o = eo(f, tTwice, 10); return (
        <div style={{ position: "absolute", left: 1122, width: COLS * SP, top: 908, textAlign: "center", opacity: o, transform: `scale(${0.9 + 0.1 * o})` }}>
          <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 52, letterSpacing: 2, color: "#101114", background: "#E5484D", padding: "4px 26px" }}>2X WHAT ELO EXPECTS</span></div>); })()}
      {(() => { const o = eo(f, tGen, 10), cx = 1122 + (gx % COLS) * SP + SP / 2, cy = 300 + Math.floor(gx / COLS) * SP; return (
        <div style={{ opacity: o }}>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}><circle cx={cx} cy={cy} r={R0 + 9} fill="none" stroke="#FFFFFF" strokeWidth={4} />
            <line x1={cx - R0 - 10} x2={940} y1={cy} y2={cy} stroke="rgba(255,255,255,0.7)" strokeWidth={3} /></svg>
          <div style={{ position: "absolute", left: 830, top: cy - 120, width: 260, textAlign: "center", background: "#101114", border: "2px solid rgba(255,255,255,0.4)", padding: "12px 0" }}>
            <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 14 }}>
              <Img src={staticFile("logos/GenG.png")} style={{ width: 70, height: 70, objectFit: "contain" }} />
              <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: "#E8E8E4" }}>1-3</span>
              <Img src={staticFile("logos/KT_Rolster.png")} style={{ width: 70, height: 70, objectFit: "contain" }} /></div>
            <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 20, color: TICK, marginTop: 6 }}>WORLDS 2025 · GEN.G 87%</div>
          </div>
        </div>); })()}
      <Subs show={sub} ids={["F4"]} texts={CF4.texts} clock={CF4} />
    </JxGround>
  );
};

/* ===== [E1 + M1n + BLn] the end of the Chovy part (ay 9.7 P14: no photo + gameplay at 7:15; P15: bring back the
 * metamorphosis question and the "psychological blocks, or just unlucky" line).
 * REF (open while building): Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g13 head-to-head "CEILING RAISING VS
 *  FLOOR RAISING", video-research/jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g13_.../frames/f_11m14.50s.jpg. Measured [F]:
 *  near-black ground, a player at each side, a huge two-tone heavy word block behind each (orange left, yellow right),
 *  numbers with small caps labels in the middle, a thin vertical scale between them, white title top centre.
 * Ours: E1 = Faker and Chovy with their Worlds titles (6 vs 0); M1n = the same Chovy twice: THE ROBOT (his normal: 9.5 CS a
 *  minute, 26.8% of Gen.G's CS) vs THE TEAM PLAYER (semifinal + final: 7.7 CS, final 22.5%). BLn holds it, dimmed.
 *  Data: CS1 (c13 CS per minute since 2023), 19n (c2b/c18 CS share). */
const CEND = voClock9(["E1", "M1n", "BLn"]);
export const G99_END_DUR = CEND.dur + 15;
const FaceDisc: React.FC<{ x: number; y: number; r: number; src: string; col: string; o?: number }> = ({ x, y, r, src, col, o = 1 }) => (
  <div style={{ position: "absolute", left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: "50%", overflow: "hidden", border: `6px solid ${col}`, boxSizing: "border-box", opacity: o, background: "#22262A" }}>
    <Img src={staticFile(`players/${src}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 18%" }} /></div>
);
export const ChovyEnd99: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CEND);
  const tFk = Math.min(w(0, "faker"), 20), tMeta = w(1, "metamorphosis"), tRob = w(1, "robot"), tDrop = w(1, "drop"), tBl = w(2, "hope");
  const m = io(f, tMeta - 6, 22), dim = 1 - 0.35 * eo(f, tBl, 14);
  const ORANGE = "#E07A2E", TEALC = "#3FD0B5";
  const cx = 1360 + (520 - 1360) * m;
  return (
    <JxGround>
      <div style={{ opacity: dim }}>
        {/* E1: Worlds titles */}
        <div style={{ opacity: 1 - m }}>
          <div style={{ position: "absolute", left: 0, width: 1920, top: 70, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 60, letterSpacing: 2, color: "#F2F2EE", opacity: eo(f, 0, 8) }}>WORLDS TITLES</div>
          <FaceDisc x={560} y={430} r={170} src="faker.png" col={JX.red} o={eo(f, tFk, 10)} />
          <div style={{ position: "absolute", left: 360, width: 400, top: 640, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 200, lineHeight: 1, color: "#F2F2EE", opacity: eo(f, tFk + 6, 8) }}>6</div>
          <div style={{ position: "absolute", left: 1160, width: 400, top: 640, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 200, lineHeight: 1, color: JX.gold, opacity: eo(f, 4, 8) }}>0</div>
        </div>
        {/* M1n: the two Chovys */}
        <div style={{ position: "absolute", left: 60, top: 150, fontFamily: OSW, fontWeight: 700, fontSize: 200, lineHeight: 0.9, color: ORANGE, opacity: eo(f, tRob, 10) * m }}>THE<br />ROBOT</div>
        <div style={{ position: "absolute", right: 60, top: 150, textAlign: "right", fontFamily: OSW, fontWeight: 700, fontSize: 200, lineHeight: 0.9, color: TEALC, opacity: eo(f, tDrop, 10) * m }}>TEAM<br />PLAYER</div>
        <FaceDisc x={cx} y={m > 0 ? 430 + 230 * m : 430} r={170 - 40 * m} src="chovy.png" col={m > 0.5 ? ORANGE : JX.gold} o={eo(f, 4, 8)} />
        <FaceDisc x={1400} y={660} r={130} src="chovy.png" col={TEALC} o={eo(f, tDrop, 10) * m} />
        <div style={{ position: "absolute", left: 0, width: 1920, top: 70, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 60, letterSpacing: 2, color: "#F2F2EE", opacity: eo(f, tMeta, 10) * m }}>WHICH CHOVY?</div>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, tRob + 6, 10) * m }}>
          <line x1={960} x2={960} y1={560} y2={960} stroke="rgba(255,255,255,0.35)" strokeWidth={2} /></svg>
        {[["CS A MINUTE", "9.5", "7.7", 590], ["SHARE OF GEN.G'S CS", "26.8%", "22.5%", 790]].map(([lab, a, b, y], i) => (
          <div key={i}>
            <div style={{ position: "absolute", left: 640, width: 300, top: y as number, textAlign: "right", opacity: eo(f, tRob + 8 + i * 6, 8) * m }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 84, lineHeight: 1, color: ORANGE }}>{a}</div>
              <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 20, color: TICK }}>{lab} · NORMAL</div></div>
            <div style={{ position: "absolute", left: 980, width: 300, top: y as number, textAlign: "left", opacity: eo(f, tDrop + 8 + i * 6, 8) * m }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 84, lineHeight: 1, color: TEALC }}>{b}</div>
              <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 20, color: TICK }}>{lab} · THIS FINAL</div></div>
          </div>))}
      </div>
      <Subs show={sub} ids={["E1", "M1n", "BLn"]} texts={CEND.texts} clock={CEND} />
    </JxGround>
  );
};

/* ===== [C4] "So what makes someone like Faker so clutch?" (ay 9.7 P31: the question gets a graphic; Rengar from "This year").
 * Ref: GPH4nK5sQ-8 g13 head card (face disc under a box title, flat ground). */
const CQ = voClock9(["C4"]);
const CQN = voClock9(["C4n"]);
export const G99_C4Q_DUR = CQ.dur + 15;
export const FakerClutchQ99: React.FC<{ sub?: boolean; alt?: boolean }> = ({ sub = true, alt = false }) => {
  const f = useCurrentFrame();
  const w = safe(alt ? CQN : CQ);
  const tCl = alt ? w(0, "games") : w(0, "clutch");  // 9 Dec (c35, option A): "So how does someone like Faker show up for big games?"
  return (
    <JxGround>
      <BoxTitle t={alt ? "HOW DOES FAKER SHOW UP?" : "WHAT MAKES FAKER CLUTCH?"} o={eo(f, 2, 8)} cx={960} y={110} />
      <FaceDisc x={960} y={600} r={250} src="faker.png" col={JX.red} o={eo(f, 0, 10)} />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 880, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 120, lineHeight: 1, color: JX.gold, opacity: eo(f, tCl, 8), transform: `scale(${0.9 + 0.1 * io(f, tCl, 10)})` }}>?</div>
      <Subs show={sub} ids={[alt ? "C4n" : "C4"]} texts={(alt ? CQN : CQ).texts} clock={alt ? CQN : CQ} />
    </JxGround>
  );
};

/* ===== [38b] 9.9: G94 RatonesRace without the LEC games (data d94_ratones.json rows before the LEC: 51 behind at 15, won 32, model expected 13.5). Ref as G94 (Jxmy E-F0qcmdWRA g01). */
import RATJ99 from "../data/d94_ratones.json";
import { Concrete as Concrete99 } from "./lk";
const RATS99 = (RATJ99 as { lg: string; wc: number; ec: number }[]).filter((r) => r.lg !== "LEC");
const CR = voClock9(["38b"]);  // 9.9 (ay V18): every Los Ratones game outside the LEC (the LEC comes later)
export const G94_38B_DUR99 = CR.dur + 15;
export const RatonesRace99: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const tTr = CR.wa(0, "tracked"), tHund = CR.wa(0, "hundred"), tFifty = CR.wa(0, "fifty"), tWon = CR.wa(0, "thirty"), tNorm = CR.wa(0, "fourteen");
  const X0 = 300, X1 = 1700, Y0 = 900, YS = 11.4 * 61 / 51; // 9.7 (ay N34): the y axis runs to the 61 games played, not 40
  const RATS = RATS99, n = RATS.length, vx = (i: number) => X0 + ((X1 - X0) * i) / n, vy = (v: number) => Y0 - v * YS;
  const pW = interpolate(f, [10, Math.max(40, tWon + 16)], [0, 1], clamp) * n  /* fix list A6 (10 Dec): the line starts drawing at once, never empty axes */, pE = io(f, tNorm - 10, 40) * n;  // 9.9 sweep (council gap 5): draw from "tracked", no 9 s of empty axes; label above the line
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
  const bands: [string, string, number, number][] = [["NLC", "NLC 2025", 0, 14], ["EM", "EMEA MASTERS 2025", 14, 51]];
  return (
    <AbsoluteFill>
      <Concrete99 />
      {/* QA T4 (9.7): no footage under the voice any more, so the question ("just luck?") opens on the Los Ratones logo,
          gone before the first line draws on "tracked" */}
      {(() => { const tL = CR.wa(0, "luck"), o = interpolate(f, [tL - 6, tL + 6, tTr - 12, tTr], [0, 0.9, 0.9, 0], clamp);
        return o > 0 && false ? <Img src={staticFile("logos/Los_Ratones.png")} style={{ position: "absolute", left: 960 - 180, top: 360, width: 360, height: 360, objectFit: "contain", filter: "invert(1)", opacity: o }} /> : null; })()}
      {/* 9.6 (ay T249/T251): title without a box (left, two weights), a plain-words key, the Los Ratones logo riding the head
          of its own line, both lines named at their ends, and the gap between them shaded and counted */}
      <div style={{ position: "absolute", left: 120, top: 40, opacity: eo(f, 0, 8) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 84, letterSpacing: 2, color: JX.ink, lineHeight: 1 }}>LOS RATONES <span style={{ color: JX.gold }}>FROM BEHIND</span></div>
        <div style={{ marginTop: 10, width: 760, height: 4, background: JX.gold }} />
      </div>
      {/* 9.7 (ay N34: "no one's reading all of that"): the explanation line under the title is gone */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, 2, 8) }}>
        {[0, 10, 20, 30, 40, 50].map((v) => (<g key={v}><line x1={X0} x2={X1} y1={vy(v)} y2={vy(v)} stroke="rgba(255,255,255,0.09)" strokeWidth={2} />
          <text x={X0 - 22} y={vy(v) + 8} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={22} fill={JX.mute}>{v}</text></g>))}
        <text x={X0 - 90} y={vy(30)} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.mute} transform={`rotate(-90 ${X0 - 90} ${vy(30)})`}>WINS</text>
        <line x1={X0} x2={X1} y1={vy(51)} y2={vy(51)} stroke={JX.ink} strokeOpacity={0.55} strokeWidth={3} strokeDasharray="14 10" opacity={eo(f, tFifty, 8)} />
        <text x={X1} y={vy(51) - 14} textAnchor="end" fontFamily={OSW} fontWeight={700} fontSize={34} fill={JX.ink} opacity={eo(f, tFifty, 8)}>51 GAMES BEHIND</text>
        {bands.map(([k, lab, a, b], i) => (
          <g key={k} opacity={eo(f, tHund + i * 6, 8)}>
            <rect x={vx(a) + 3} y={Y0 + 18} width={vx(b) - vx(a) - 6} height={5} fill="#5A5F66" />
            <text x={(vx(a) + vx(b)) / 2} y={Y0 + 54} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{lab}</text>
          </g>))}
        <text x={X1} y={Y0 + 90} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute} opacity={eo(f, tFifty, 8)}>51 GAMES BEHIND AT 15 MIN, IN ORDER ▶</text>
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
          <div style={{ position: "absolute", left: wx - 760, width: 700, top: wy - 112, textAlign: "right", whiteSpace: "nowrap", fontFamily: OSW, fontWeight: 700, fontSize: 52, color: JX.gold, opacity: eo(f, tWon, 8) }}>LOS RATONES WON {Math.round(RATS[Math.max(0, Math.min(n, Math.floor(pW)) - 1)]?.wc ?? 0)}</div>
          <div style={{ position: "absolute", left: ex - 430, width: 420, top: ey + 22, textAlign: "right", whiteSpace: "nowrap", fontFamily: OSW, fontWeight: 700, fontSize: 40, color: "#BFC3C9", opacity: eo(f, tNorm + 30, 8) }}>A NORMAL TEAM · 14</div>
          {/* 9.7 (ay N34): an arrow between the two line ends with +22 (37 vs about 15), instead of "+22 MORE COMEBACKS" */}
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: gapO }}>
            <line x1={X1 + 40} x2={X1 + 40} y1={vy(13.5) - 6} y2={vy(32) + 22} stroke={JX.gold} strokeWidth={5} />
            <path d="M -12 0 L 12 0 L 0 -20 Z" fill={JX.gold} transform={`translate(${X1 + 40} ${vy(32) + 20})`} />
          </svg>
          <div style={{ position: "absolute", left: X1 + 58, top: (vy(13.5) + vy(32)) / 2 - 34, fontFamily: OSW, fontWeight: 700, fontSize: 60, color: JX.gold, opacity: gapO }}>+18</div>
        </>);
      })()}
      <Subs show={sub} ids={["38b"]} texts={CR.texts} clock={CR} />
    </AbsoluteFill>
  );
};


/* ===== [F3, 9.9] late game score (ay V23 on 9.8: "why is Jayce −12 and Ziggs −10? Is the study right? ... champion photos
 * placed on a scale, Machine LoL style, no bars").
 * REF (open while building): MachineLoLing video frames, video-research/machineloling-frames/01m40-portraits-on-axis.png
 *  (portraits standing on a % axis, red-to-green tinted plot band, ticks under the band, axis label centred under) and
 *  01m48-portrait-histogram.png (every champion as a small portrait stacked into a histogram on the same axis, the named one
 *  big at top right). Phase 2: 15m40-rank-error-bars.png (ring markers with error bars on the same tinted band).
 * Method (models-v3/c25_scaling_after15.py, MachineLoLing's "team gold at parity" idea): late score = how much more often the
 *  champion's team wins than Elo + team gold at 15 minutes says (points), shrunk n/(n+150); 165 champion-roles with 150+ games
 *  2017-26. Phase 2 (c25b, scores out-of-fold): a 1-SD scaling edge over the enemy in fearless 2025-26 is worth +3.9 (2.0 to 5.7)
 *  in other games and +0.8 (−3.8 to 5.4) in game 3s and 5s (498 games). */
import LATE from "../data/d25_late.json";
const CF3B = voClock9(["F3"]);
export const G99_F3B_DUR = CF3B.dur + 15;
type LRow = [string, string, number, number];
export const ScalingLate99: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CF3B);
  const tScore = Math.min(w(0, "score"), 40), tNorm = w(0, "normal"), tJust = w(0, "just");
  const ph1 = io(f, tNorm - 6, 10), ph2 = io(f, tNorm + 4, 12); // 9.9: phase 1 leaves fully before phase 2 comes in (no overlap)
  const MIN = -7, MAX = 7, L = 200, R = 1720, AXY = 900, PS = 40, ST = 42;
  const X = (v: number) => L + ((v - MIN) / (MAX - MIN)) * (R - L);
  const rows = [...(LATE as LRow[])].sort((a, b) => a[2] - b[2]);
  const bins: Record<string, number> = {};
  const pts = rows.map((r) => { const b = Math.round(r[2] * 2) / 2; const k = (bins[b] = (bins[b] ?? 0) + 1) - 1; return { r, b, k, x: X(b), y: AXY - 22 - k * ST - PS / 2 }; });
  const CALL: [string, string, string, number, number][] = [
    ["Kassadin", "Mid", "kassadin", -78, 390], ["Twitch", "Bot", "twitch", 0, 600], ["Ornn", "Top", "ornn", 78, 390],
    ["Jayce", "Top", "jayce", -72, 600], ["Renekton", "Top", "renekton", 72, 600]];
  const MIN2 = -4, MAX2 = 8, X2 = (v: number) => L + ((v - MIN2) / (MAX2 - MIN2)) * (R - L); // phase 2 axis
  const tFirst = w(0, "kassadin");
  const dim = f >= tFirst ? 0.42 + 0.58 * (1 - eo(f, tFirst, 8)) : 1;
  const band = (o: number) => { // the neutral middle of the tint sits on the zero line in both phases
    const z = 100 * ((L + ((0 - MIN2) / (MAX2 - MIN2)) * (R - L)) * ph2 + X(0) * (1 - ph2) - (L - 30)) / (R - L + 60);
    return <div style={{ position: "absolute", left: L - 30, width: R - L + 60, top: 170, height: AXY - 170, opacity: o * 0.9,
      background: `linear-gradient(90deg, rgba(120,36,42,0.55) 0%, rgba(40,40,40,0.15) ${z.toFixed(1)}%, rgba(36,96,70,0.55) 100%)` }} />; };
  return (
    <JxGround>
      {band(eo(f, 2, 12))}
      <BoxTitle t="LATE GAME SCORE" o={eo(f, 0, 8) * (1 - ph1)} cx={960} y={28} />
      <BoxTitle t="OUT-SCALING THE ENEMY" o={ph2} cx={960} y={28} />
      {/* phase 1 axis */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, 4, 10) * (1 - ph1) }}>
        {Array.from({ length: 15 }, (_, i) => i - 7).filter((t) => t % 2 === 0 || t === 0).map((t) => <g key={t}>
          <line x1={X(t)} x2={X(t)} y1={170} y2={AXY} stroke={t === 0 ? "rgba(255,255,255,0.6)" : GRIDL} strokeWidth={t === 0 ? 2 : 2} />
          <text x={X(t)} y={AXY + 36} textAnchor="middle" fontFamily={INTER} fontWeight={600} fontSize={24} fill={TICK}>{t > 0 ? `+${t}` : t < 0 ? `−${-t}` : "0"}</text></g>)}
        <text x={960} y={AXY + 82} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={25} fill={TICK} letterSpacing={1}>WINS ABOVE WHAT ITS GOLD AT 15 MINUTES SAYS (%)</text>
        <text x={L - 10} y={AXY + 82} textAnchor="start" fontFamily={INTER} fontWeight={800} fontSize={22} fill="#D98A8F">← FALLS OFF</text>
        <text x={R + 10} y={AXY + 82} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={22} fill="#8FD1B0">SCALES →</text>
      </svg>
      {/* every champion-role, stacked */}
      {pts.map((p, i) => {
        const named = CALL.some(([c, r]) => c === p.r[0] && r === p.r[1]);
        const o = eo(f, tScore + ((p.b - MIN) / (MAX - MIN)) * 26, 6) * (1 - ph1);
        return <div key={i} style={{ position: "absolute", left: p.x - PS / 2, top: p.y - PS / 2, width: PS, height: PS, borderRadius: 6, overflow: "hidden",
          border: `2px solid ${named && f >= tFirst ? "#FFFFFF" : "rgba(255,255,255,0.35)"}`, boxSizing: "border-box", opacity: o * (named ? 1 : dim) }}>
          <Img src={staticFile(`champions/${p.r[0]}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /></div>;
      })}
      {/* named champions: a big portrait above its own small one, name + score */}
      {CALL.map(([c, r, cue, dx, cy]) => {
        const p = pts.find((q) => q.r[0] === c && q.r[1] === r)!; const t = w(0, cue); const o = eo(f, t, 8) * (1 - ph1);
        const cx = p.x + dx, v = p.r[2];
        return <div key={c + r} style={{ opacity: o }}>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}><line x1={cx} y1={cy + 96} x2={p.x} y2={p.y - PS / 2 - 2} stroke="rgba(255,255,255,0.8)" strokeWidth={2.5} /></svg>
          <div style={{ position: "absolute", left: cx - 42, top: cy - 42, width: 84, height: 84, borderRadius: 10, overflow: "hidden", border: `3px solid ${v > 0 ? "#8FD1B0" : "#D98A8F"}`, boxSizing: "border-box", transform: `scale(${0.85 + 0.15 * o})` }}>
            <Img src={staticFile(`champions/${c}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /></div>
          <div style={{ position: "absolute", left: cx - 90, width: 180, top: cy + 46, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 22, letterSpacing: 1, color: "#FFFFFF", lineHeight: 1.05 }}>
            {c.toUpperCase()}<br /><span style={{ fontFamily: INTER, fontWeight: 900, fontSize: 26, color: v > 0 ? "#8FD1B0" : "#D98A8F" }}>{v > 0 ? "+" : "−"}{Math.abs(v).toFixed(1)}</span></div>
        </div>;
      })}
      {/* phase 2: what a big scaling edge is worth, ring + error bar on the same tinted band */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: ph2 }}>
        {Array.from({ length: 13 }, (_, i) => i - 4).filter((t) => t % 2 === 0).map((t) => <g key={"b" + t}>
          <line x1={X2(t)} x2={X2(t)} y1={170} y2={AXY} stroke={t === 0 ? "rgba(255,255,255,0.6)" : GRIDL} strokeWidth={2} />
          <text x={X2(t)} y={AXY + 36} textAnchor="middle" fontFamily={INTER} fontWeight={600} fontSize={24} fill={TICK}>{t > 0 ? `+${t}` : t < 0 ? `−${-t}` : "0"}</text></g>)}
        <text x={960} y={AXY + 82} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={25} fill={TICK} letterSpacing={1}>EXTRA WIN CHANCE FROM A BIG SCALING EDGE (%) · FEARLESS 2025-26</text>
      </svg>
      {[["NORMAL GAMES", "3,164 GAMES", 3.9, 2.0, 5.7, tNorm + 6, 400], ["GAME 3s + GAME 5s", "498 GAMES", 0.8, -3.8, 5.4, tJust, 650]].map(([n, g, v, lo, hi, t, y]) => {
        const o = eo(f, t as number, 10) * ph2, gr = io(f, (t as number) + 4, 14);
        const xv = X2(v as number), xl = X2(v as number) + (X2(lo as number) - xv) * gr, xh = xv + (X2(hi as number) - xv) * gr, yy = y as number;
        const col = (v as number) > 2 ? "#8FD1B0" : "#E8E8E4";
        return <div key={n as string} style={{ opacity: o }}>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
            <line x1={xl} x2={xh} y1={yy} y2={yy} stroke={col} strokeWidth={4} />
            <line x1={xl} x2={xl} y1={yy - 18} y2={yy + 18} stroke={col} strokeWidth={4} /><line x1={xh} x2={xh} y1={yy - 18} y2={yy + 18} stroke={col} strokeWidth={4} />
            <circle cx={xv} cy={yy} r={22} fill="#1C1D1C" stroke={col} strokeWidth={6} />
          </svg>
          <div style={{ position: "absolute", left: xv - 150, width: 300, top: yy - 110, textAlign: "center", fontFamily: INTER, fontWeight: 900, fontSize: 56, color: col, lineHeight: 1 }}>+{(v as number).toFixed(1)}%</div>
          <div style={{ position: "absolute", left: L - 20, width: 520, top: yy + 34, fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: "#FFFFFF", lineHeight: 1.1 }}>{n as string}
            <div style={{ fontFamily: INTER, fontWeight: 700, fontSize: 22, letterSpacing: 1, color: TICK }}>{g as string}</div></div>
        </div>;
      })}
      <div style={{ position: "absolute", right: 60, top: 120, fontFamily: INTER, fontWeight: 700, fontSize: 20, letterSpacing: 1, color: TICK, opacity: eo(f, tScore, 10) * (1 - ph1) }}>IDEA: MACHINELOLING</div>
      <Subs show={sub} ids={["F3"]} texts={CF3B.texts} clock={CF3B} />
    </JxGround>
  );
};

/* ===== [TC1-TC3, 9.9] two versions of Chovy (ay V13 on 9.8: replace the 6:30 metamorphosis part with a knight clip + a model
 * comparing old CS-robot Chovy with the new team-player Chovy, then ay's own closing words).
 * REF (open while building): Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g05 head-to-head "ADVANCED STATS" board,
 *  video-research/jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g05_head-to-head_advanced-stats-board-wipe-in/frames/f_04m29.75s.jpg.
 *  Measured [F]: two full-height player photos on team-colour panels left and right (~28% width each), name in small caps
 *  at the top of each panel; a dark centre column with a thin-underlined title; one row per stat: left value right-aligned,
 *  label centred, right value left-aligned, a green tick on the better side; heavy white numbers ~ 2x the label size.
 * Ours: only the three stats the voice names, revealed top to bottom on their words (wins above Elo, gold at 15, damage share),
 *  games under each photo, "ABOUT THE SAME" on "same", the question on "robot". Data: models-v3/c26_two_chovys.json
 *  (old 2024 to 1 Mar 2026, 308 games; new 3 Apr to 14 Nov 2026, 93 games; new minus old −1.9 per 100, 95% range −12.1 to +8.2). */
const CTC = voClock9(["TC1", "TC2", "TC3"]);
export const G99_TC_DUR = CTC.dur + 15;
export const TwoChovy99: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CTC);
  const tOld = w(0, "old"), tNew = w(0, "new"), tSame = w(1, "same"), tRobot = w(2, "robot");
  // 9.9 sweep (penguin + MachineLoLing: a new state every few seconds, dim the rest, light one): the range on "luck",
  // the old side dims on "metamorphosis", "MADE THE WORLDS FINAL" on "final", then robot / team player light in turn
  const tLuck = w(1, "luck"), tMeta = w(2, "metamorph"), tFin = w(2, "final"), tTeam = w(2, "team"), tCom = w(2, "comments");
  const dimOld = 0.62 * (eo(f, tMeta, 10) * (1 - eo(f, tRobot, 8)) + eo(f, tTeam, 8) * (1 - eo(f, tCom, 10)));
  const dimNew = 0.62 * eo(f, tRobot, 8) * (1 - eo(f, tTeam, 8));
  const PW = 540;
  const panel = (left: boolean, t: number) => {
    const o = io(f, t, 14);
    return <div style={{ position: "absolute", top: 0, height: 1080, width: PW, left: left ? -PW * (1 - o) : 1920 - PW * o, background: left ? "#3A2E12" : "#2A2A2A", overflow: "hidden" }}>
      <Img src={staticFile(`cards/${left ? "chovy_w24_desk.jpg" : "chovy_w26_sf.jpg"}`)} style={{ position: "absolute", top: 120, left: 0, width: PW, height: 960, objectFit: "cover", objectPosition: left ? "52% 30%" : "58% 25%" }} />
      <div style={{ position: "absolute", top: 0, left: 0, width: PW, height: 120, background: left ? "#3A2E12" : "#2A2A2A" }} />
      <div style={{ position: "absolute", top: 30, width: PW, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 3, color: "#FFFFFF" }}>{left ? "OLD CHOVY" : "NEW CHOVY"}</div>
      <div style={{ position: "absolute", top: 78, width: PW, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 22, letterSpacing: 1, color: "#D8D8D2" }}>{left ? "2024 TO MARCH 2026 · 308 GAMES" : "SINCE APRIL 2026 · 93 GAMES"}</div>
      <div style={{ position: "absolute", inset: 0, background: "#000", opacity: left ? dimOld : dimNew }} />
      {left ? <div style={{ position: "absolute", bottom: 60, width: PW, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 52, letterSpacing: 3, color: "#FFFFFF", textShadow: "0 2px 0 #000", opacity: eo(f, tRobot, 8) * (1 - dimOld) }}>THE ROBOT</div>
        : <div style={{ position: "absolute", bottom: 60, width: PW, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 2, color: "#FFFFFF", textShadow: "0 2px 0 #000" }}>
            <div style={{ opacity: eo(f, tFin, 8) * (1 - eo(f, tRobot, 6)) }}>MADE THE WORLDS FINAL</div>
            <div style={{ marginTop: -52, fontSize: 52, letterSpacing: 3, opacity: eo(f, tTeam, 8) }}>TEAM PLAYER</div></div>}
    </div>;
  };
  const ROWS: [string, string, string, number, number, number][] = [
    // label, old, new, which side is better (-1 old, 1 new, 0 none), cue old, cue new
    ["WINS ABOVE ELO", "+3.2", "+1.3", -1, w(1, "three"), w(1, "one")],
    ["GOLD LEAD AT 15", "+315", "+201", -1, w(1, "gold"), w(1, "gold") + 6],
    ["DAMAGE SHARE", "28.3%", "25.9%", -1, w(1, "damage"), w(1, "damage") + 6],
  ];
  const tick = (o: number) => <svg width={44} height={44} style={{ opacity: o }}><circle cx={22} cy={22} r={20} fill="#2FA84F" /><path d="M12 22 L19 29 L32 15" stroke="#FFFFFF" strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>;
  const CL = PW, CW = 1920 - 2 * PW;
  return (
    <JxGround>
      <div style={{ position: "absolute", left: CL, width: CW, top: 0, height: 1080, background: "#161716" }} />
      {panel(true, tOld)}{panel(false, tNew)}
      <div style={{ position: "absolute", left: CL, width: CW, top: 40, textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 64, letterSpacing: 1, color: "#FFFFFF", opacity: eo(f, tOld, 10) }}>TWO CHOVYS</div>
      <div style={{ position: "absolute", left: CL + 150, width: CW - 300, top: 130, height: 2, background: "rgba(255,255,255,0.7)", opacity: eo(f, tOld, 10) }} />
      {ROWS.map(([lab, a, b, best, ta, tb], i) => {
        const y = 250 + i * 150, oa = eo(f, ta, 8), ob = eo(f, tb, 8);
        return <div key={lab}>
          <div style={{ position: "absolute", left: CL, width: CW, top: y + 22, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 26, letterSpacing: 1, color: "#CFCFCA", opacity: oa, lineHeight: 1.1 }}>{lab}{i === 0 && <div style={{ fontWeight: 600, fontSize: 18, color: TICK }}>PER 100 GAMES</div>}</div>
          <div style={{ position: "absolute", left: CL + 20, width: 230, top: y, textAlign: "right", fontFamily: INTER, fontWeight: 900, fontSize: 56, color: "#FFFFFF", opacity: oa }}>{a}</div>
          <div style={{ position: "absolute", left: CL + CW - 250, width: 230, top: y, textAlign: "left", fontFamily: INTER, fontWeight: 900, fontSize: 56, color: "#FFFFFF", opacity: ob }}>{b}</div>
          {best !== 0 && <div style={{ position: "absolute", top: y + 12, left: best < 0 ? CL + 12 : CL + CW - 56 }}>{tick(eo(f, Math.max(ta, tb) + 6, 8))}</div>}
        </div>;
      })}
      {(() => { // M20-style range: new minus old, −1.9 per 100 with its 95% range −12.1 to +8.2 (c26), crosses zero = could be luck
        const o = eo(f, tLuck, 10), AX0 = CL + 90, AX1 = CL + CW - 90, xv = (v: number) => AX0 + ((v + 15) / 30) * (AX1 - AX0), y = 690;
        const g = io(f, tLuck, 16);
        return <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: o }}>
          <line x1={AX0} x2={AX1} y1={y} y2={y} stroke="rgba(255,255,255,0.25)" strokeWidth={2} />
          <line x1={xv(0)} x2={xv(0)} y1={y - 30} y2={y + 30} stroke="#FFFFFF" strokeWidth={3} />
          <line x1={xv(-1.9) + (xv(-12.1) - xv(-1.9)) * g} x2={xv(-1.9) + (xv(8.2) - xv(-1.9)) * g} y1={y} y2={y} stroke={JX.gold} strokeWidth={8} strokeLinecap="round" />
          <circle cx={xv(-1.9)} cy={y} r={13} fill={JX.gold} />
          <text x={xv(-12.1)} y={y + 44} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={22} fill={JX.mute} opacity={g}>−12</text>
          <text x={xv(8.2)} y={y + 44} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={22} fill={JX.mute} opacity={g}>+8</text>
          <text x={xv(0)} y={y - 42} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={22} fill="#FFFFFF">NO DIFFERENCE</text>
          <text x={(AX0 + AX1) / 2} y={y + 84} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={22} fill="#CFCFCA" opacity={g}>NEW MINUS OLD: −1.9 WINS PER 100 (95% RANGE)</text>
        </svg>; })()}
      <div style={{ position: "absolute", left: CL + 110, width: CW - 220, top: 800, textAlign: "center", padding: "14px 0", border: `4px solid ${JX.gold}`, fontFamily: OSW, fontWeight: 700, fontSize: 50, letterSpacing: 3, color: JX.gold, opacity: eo(f, tSame, 8), transform: `scale(${1.08 - 0.08 * eo(f, tSame, 8)})` }}>ABOUT THE SAME</div>
      <div style={{ position: "absolute", left: CL, width: CW, top: 930, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 54, letterSpacing: 2, color: "#FFFFFF", opacity: eo(f, tCom, 8) }}>ROBOT OR TEAM PLAYER?</div>
      <Subs show={sub} ids={["TC1", "TC2", "TC3"]} texts={CTC.texts} clock={CTC} />
    </JxGround>
  );
};
