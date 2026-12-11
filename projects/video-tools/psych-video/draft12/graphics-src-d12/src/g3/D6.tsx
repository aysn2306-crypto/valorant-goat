// Draft 6 graphics (2 Dec 2026), from ay's 38 notes on draft 5 (draft-v5/AY-NOTES-DRAFT5.md) and the SCREEN lines of
// script/DRAFT-6.md. Rules: a named real reference for each; text only while it's said; colours mean something
// (green = better than expected / ahead, red = worse / behind; COMFORT blue and FIRST TIME orange everywhere; team
// identity carried by logos and face rings); faces and logos on graphs; a % gap is never "points"; every clip finishes
// its animation and then holds to the end of its line. Timing: draft-v6/vo/timing.csv through voClock (vo_d6.json).
// Logos: Leaguepedia square logos (assets/logos, public/logos, not pushed). Card photos: frames of our footage
// (public/cards, not pushed).
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Concrete, Subs, TitleTag, clamp, easeOut, k, voClock, voClock7 } from "./lk";
import { Face, INTER, JTitle, JX, OSW, SidePanel, Tiny } from "./jx";
import { voClock9 } from "./P9";

const COMFORT = JX.blue, FIRST = JX.bad, UP = JX.good, DOWN = JX.red;
const ease = (f: number, a: number, n = 18) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: easeOut });
const Logo: React.FC<{ src: string; x: number; y: number; s: number; o?: number; invert?: boolean }> = ({ src, x, y, s, o = 1, invert }) => (
  <Img src={staticFile(`logos/${src}`)} style={{ position: "absolute", left: x - s / 2, top: y - s / 2, width: s, height: s, objectFit: "contain", opacity: o,
    filter: invert ? "invert(1)" : undefined, transform: `scale(${0.8 + 0.2 * o})` }} />
);
const Big: React.FC<{ children: React.ReactNode; size: number; col?: string; style?: React.CSSProperties }> = ({ children, size, col = JX.ink, style }) => (
  <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: size, lineHeight: 1, color: col, ...style }}>{children}</div>
);
const pct = (v: number, d = 1) => `${v.toFixed(d)}%`;

/* ================================================= [4] six reasons =================================================
 * Ref: Jxmy trading cards, "He's Already The Best Player In The World" (Olkif7sxGvA) 7:46-7:55
 * (video-research/jxmy-cards/cards, MOTION.md): each card flips back to front in about 8 frames as its word is said, then
 * holds; the same flip as the League video's six-part cards (samples/Samples.tsx SCards). A real frame on every card. */
const C4 = voClock(["4"]);
export const L4_DUR = C4.dur + 24;
const CRED = "#C9412F", CBLUE = "#3B78C4", CYEL = "#F1C232", CREAM = "#EFE8D6";
const CARDS = [
  { name: "PLAYER", img: "player.jpg", pos: "50% 30%", cue: "player" },
  { name: "PRESSURE", img: "pressure.jpg", pos: "50% 35%", cue: "pressure" },
  { name: "EXPECTATIONS", img: "expectations.jpg", pos: "42% 30%", cue: "weight" },
  { name: "PEAKING", img: "peaking.jpg", pos: "62% 30%", cue: "peaking" },
  { name: "MOMENTUM", img: "momentum.jpg", pos: "35% 30%", cue: "momentum" },
  { name: "THE PICK", img: "pick.jpg", pos: "50% 38%", cue: "champion" },
];
const CardFace: React.FC<{ c: (typeof CARDS)[number]; w: number; h: number }> = ({ c, w, h }) => {
  const pad = 13, plateH = 92;
  return (
    <div style={{ width: w, height: h, background: CRED, borderRadius: 6, position: "relative", overflow: "hidden", boxShadow: "0 18px 40px rgba(0,0,0,0.55)" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: h * 0.64, height: 16, background: CREAM }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: h * 0.64 + 16, height: 16, background: CBLUE }} />
      <div style={{ position: "absolute", left: pad, top: pad, width: w - 2 * pad, height: h - 2 * pad, borderRadius: 20, border: `7px solid ${CYEL}`, background: CRED, overflow: "hidden", boxSizing: "border-box" }}>
        <Img src={staticFile(`cards/${c.img}`)} style={{ position: "absolute", left: 0, top: 0, width: "100%", height: h - 2 * pad - plateH - 14, objectFit: "cover", objectPosition: c.pos }} />
        <div style={{ position: "absolute", left: 6, right: 6, bottom: 6, height: plateH, borderRadius: 12, background: CBLUE, border: `4px solid ${CYEL}`, boxSizing: "border-box",
          display: "flex", alignItems: "center", justifyContent: "center" }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: c.name.length > 10 ? 30 : 36, letterSpacing: 1.5, color: CREAM }}>{c.name}</div>
        </div>
      </div>
    </div>
  );
};
const CardBack: React.FC<{ w: number; h: number }> = ({ w, h }) => (
  <div style={{ width: w, height: h, borderRadius: 6, background: `repeating-linear-gradient(45deg, ${CBLUE} 0 14px, #2F64A8 14px 28px)`, border: `10px solid ${CRED}`, boxSizing: "border-box" }} />
);
const Flip: React.FC<{ at: number; w: number; h: number; children: React.ReactNode }> = ({ at, w, h, children }) => {
  const f = useCurrentFrame() - at;
  if (f < 0) return null;
  const rot = interpolate(f, [0, 8], [180, 0], { ...clamp, easing: easeOut });
  const s = interpolate(f, [0, 8, 16], [1.16, 1.03, 1], clamp);
  const o = interpolate(f, [0, 6], [0.45, 1], clamp);
  return (
    <div style={{ perspective: 1400, width: w, height: h }}>
      <div style={{ transform: `rotateY(${rot}deg) scale(${s})`, opacity: o, width: w, height: h }}>
        {rot > 90 ? <div style={{ transform: "scaleX(-1)" }}><CardBack w={w} h={h} /></div> : children}
      </div>
    </div>
  );
};
export const SixCards: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C4;
  const w = 270, h = 430, gap = 30, x0 = (1920 - (6 * w + 5 * gap)) / 2;
  return (
    <AbsoluteFill>
      <Concrete />
      <JTitle title="SIX POSSIBLE REASONS" o={k(f, wa(0, "player") - 6, 8)} x={960 - 360} y={110} />
      {CARDS.map((c, i) => (
        <div key={c.name} style={{ position: "absolute", left: x0 + i * (w + gap), top: 330 }}>
          <Flip at={wa(0, c.cue) - 2} w={w} h={h}><CardFace c={c} w={w} h={h} /></Flip>
        </div>
      ))}
      <Subs show={sub} ids={["4"]} texts={C4.texts} clock={C4} />
    </AbsoluteFill>
  );
};

/* ================================================= [6]-[7] lane at 15 =================================================
 * Ref: Jxmy diverging bars with faces, "Luka Doncic Is The Worst Defender" (Rlyp8PLqFS0) g07 impact-on-team-defense-build
 * (a face and name per row, bars left or right of zero, value at the bar end, one row at a time).
 * Data: analysis/draft6/lane_final.csv (Oracle's Elixir golddiffat15; season = 2026 league games, final = the 4 games). */
const C67 = voClock(["6", "7"]);
export const L6_7_DUR = C67.dur + 24;
const LANE = [
  { n: "CHOVY", src: "chovy.png", team: "GenG.png", ring: JX.gold, s: 288, fi: -520 },
  { n: "CANYON", src: "canyon.png", team: "GenG.png", ring: JX.gold, s: 60, fi: -330 },
  { n: "KIIN", src: "kiin.png", team: "GenG.png", ring: JX.gold, s: 302, fi: -320 },
  { n: "RULER", src: "ruler.png", team: "GenG.png", ring: JX.gold, s: 95, fi: 700 },
  { n: "KNIGHT", src: "knight.png", team: "Bilibili_Gaming.png", ring: JX.blue, s: 488, fi: 520 },
  { n: "BIN", src: "bin.png", team: "Bilibili_Gaming.png", ring: JX.blue, s: 371, fi: 320 },
];
const LZX = 1060, LPX = 0.52, LRY = 250, LRH = 116;
export const LaneBars: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C67;
  const head = k(f, 0, 10);
  const cue = [
    { s: wa(0, "year"), fi: wa(0, "final") },
    { s: wa(0, "canyon"), fi: wa(0, "canyon") + 14 },
    { s: wa(0, "kiin"), fi: wa(0, "kiin") + 14 },
    { s: wa(0, "ruler"), fi: wa(0, "ruler") + 14 },
    { s: wa(1, "knight"), fi: wa(1, "again") },
    { s: wa(1, "knight") + 12, fi: wa(1, "again") + 12 },
  ];
  const blg = k(f, cue[4].s - 6, 10);
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="GOLD LEAD AT 15 MIN" sub="AGAINST THE PLAYER OPPOSITE · ALL YEAR VS THE WORLDS FINAL" o={head} x={110} />
      <div style={{ position: "absolute", right: 120, top: 70, display: "flex", gap: 26, alignItems: "center", opacity: head }}>
        <Tiny col={JX.grey} size={20}>▮ ALL YEAR</Tiny><Tiny col={UP} size={20}>▮ FINAL, AHEAD</Tiny><Tiny col={DOWN} size={20}>▮ FINAL, BEHIND</Tiny>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        <line x1={LZX} x2={LZX} y1={LRY - 30} y2={LRY + 6 * LRH} stroke="#fff" strokeOpacity={0.5} strokeWidth={3} />
        {[-500, 500].map((v) => <g key={v}><line x1={LZX + v * LPX} x2={LZX + v * LPX} y1={LRY - 30} y2={LRY + 6 * LRH} stroke="#fff" strokeOpacity={0.07} strokeWidth={2} />
          <text x={LZX + v * LPX} y={LRY - 40} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={18} fill={JX.mute}>{v > 0 ? "+500" : "−500"}</text></g>)}
        <text x={LZX} y={LRY - 40} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={18} fill={JX.mute}>0</text>
      </svg>
      <Logo src="GenG.png" x={150} y={LRY + 2 * LRH} s={90} o={head} />
      <Logo src="Bilibili_Gaming.png" x={150} y={LRY + 5 * LRH} s={90} o={blg} />
      {LANE.map((r, i) => {
        const y = LRY + i * LRH + 14;
        const ts = ease(f, cue[i].s), tf = ease(f, cue[i].fi);
        const ro = k(f, cue[i].s - 4, 8);
        const bar = (v: number, t: number, top: number, hh: number, col: string, big: boolean) => {
          const wv = Math.abs(v) * LPX * t, left = v >= 0 ? LZX : LZX - wv;
          const r0 = hh / 2;
          return t <= 0 ? null : (
            <>
              <div style={{ position: "absolute", left, top, width: wv, height: hh, background: `linear-gradient(${v >= 0 ? 90 : 270}deg, ${col}40, ${col} 85%)`,
                borderRadius: v >= 0 ? `0 ${r0}px ${r0}px 0` : `${r0}px 0 0 ${r0}px` }} />
              <div style={{ position: "absolute", top: top + hh / 2 - (big ? 24 : 16), ...(v >= 0 ? { left: LZX + wv + 12 } : { left: LZX - wv - 140, width: 128, textAlign: "right" }), opacity: t }}>
                <Big size={big ? 46 : 30} col={big ? col : JX.mute}>{v > 0 ? "+" : "−"}{Math.abs(Math.round(v * t))}</Big>
              </div>
            </>
          );
        };
        return (
          <React.Fragment key={r.n}>
            <Face x={290} y={y + 42} r={42} col={r.ring} src={r.src} s={ro} />
            <div style={{ position: "absolute", left: 350, top: y + 22, opacity: ro }}><Big size={40}>{r.n}</Big></div>
            {bar(r.s, ts, y + 6, 26, JX.grey, false)}
            {bar(r.fi, tf, y + 38, 44, r.fi >= 0 ? UP : DOWN, true)}
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["6", "7"]} texts={C67.texts} clock={C67} />
    </AbsoluteFill>
  );
};

/* ================================================= [7b] damage share =================================================
 * Ref: Jxmy pill bars with a face on top, "This MVP Race Makes No Sense" (eatF7QHwga4) g08 wins-contributed.
 * Data: lane_final.csv damageshare: season 0.251, final 0.264. */
const C7B = voClock(["7b"]);
export const L7B_DUR = C7B.dur + 24;
export const DamageShare: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C7B;
  const head = k(f, 0, 10);
  const BZ = 900, PP = 22, BW = 230;
  const bars = [{ t: "ALL YEAR", v: 25.1, col: JX.grey, x: 640, at: wa(0, "share") }, { t: "FINAL", v: 26.4, col: JX.gold, x: 1050, at: wa(0, "final") }];
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="CHOVY'S SHARE OF GEN.G'S DAMAGE" o={head} x={110} />
      <Face x={1560} y={330} r={110} col={JX.gold} src="chovy.png" s={head} />
      <Logo src="GenG.png" x={1560} y={520} s={90} o={head} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {[0, 10, 20, 30].map((v) => <g key={v}><line x1={520} x2={1380} y1={BZ - v * PP} y2={BZ - v * PP} stroke="#fff" strokeOpacity={v ? 0.07 : 0.5} strokeWidth={2} />
          <text x={500} y={BZ - v * PP + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v}%</text></g>)}
      </svg>
      {bars.map((b, i) => {
        const t = ease(f, b.at, 20), hh = b.v * PP * t;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: b.x, top: BZ - hh, width: BW, height: hh, borderRadius: `${BW / 2}px ${BW / 2}px 0 0`,
              background: `linear-gradient(180deg, ${b.col}, ${b.col}d0 35%, ${b.col}40 85%, ${b.col}10)` }} />
            <div style={{ position: "absolute", left: b.x, width: BW, top: BZ - hh + 40, textAlign: "center", opacity: t }}><Big size={84}>{Math.round(b.v * t)}%</Big></div>
            <div style={{ position: "absolute", left: b.x - 40, width: BW + 80, top: BZ + 16, textAlign: "center", opacity: k(f, b.at, 8) }}><Big size={40} col={i ? JX.gold : JX.ink}>{b.t}</Big></div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["7b"]} texts={C7B.texts} clock={C7B} />
    </AbsoluteFill>
  );
};

/* ================================================= [E1] Elo explainer =================================================
 * Ref: j3m, "The Elo rating system" (inXUp5j107I) 0:22 (rating ticks after a game: green up, red down) and 3:04 (points
 * move from loser to winner); video-research/refs-1127/j3m_ticks_0022.jpg, chart-refs-2/05. The bar is the broadcast
 * win-chance bar. Real numbers: our Elo (K 28, 25% pull each year) through the Worlds 2026 final, game by game:
 * game 1 Gen.G 1926 v BLG 1818 (65%), Gen.G won -> 1935 / 1808; game 2 BLG won -> 1916 / 1827; game 3 chance 63%. */
const CE = voClock(["E1"]);
export const LE1_DUR = CE.dur + 24;
export const EloExplainer: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CE;
  const head = k(f, 0, 10);
  const rate = k(f, wa(0, "rating"), 10);
  const g1 = ease(f, wa(0, "win"), 16), g2 = ease(f, wa(0, "lose"), 16);
  const gen = 1926 + 9 * g1 - 19 * g2, blg = 1818 - 10 * g1 + 19 * g2;
  const flash = (a: number) => interpolate(f, [a, a + 4, a + 26], [0, 1, 0], clamp);
  const fw = flash(wa(0, "win")), fl = flash(wa(0, "lose"));
  const gapO = k(f, wa(0, "gap"), 10);
  const bar = ease(f, wa(0, "likely"), 24);
  const p = 0.5 + (0.626 - 0.5) * bar;
  const sixty = k(f, wa(0, "sixty"), 8), forty = k(f, wa(0, "forty"), 8);
  const chip = (t: string, a: number, b: number) => {
    const o = interpolate(f, [a, a + 6, b - 6, b], [0, 1, 1, 0], clamp);
    return <div style={{ position: "absolute", left: 0, width: 1920, top: 300, textAlign: "center", opacity: o }}>
      <span style={{ background: JX.box, color: JX.dark, fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 1.5, padding: "6px 24px", borderRadius: 30 }}>{t}</span></div>;
  };
  const BX = 360, BWID = 1200, BY = 800;
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="ELO" sub="WORLDS 2026 FINAL, GAME BY GAME" o={head} x={960 - 200} />
      <Logo src="GenG.png" x={560} y={460} s={230} o={head} />
      <Logo src="Bilibili_Gaming.png" x={1360} y={460} s={230} o={head} />
      {[{ x: 560, v: gen, fl: fw, col: UP, fl2: fl, col2: DOWN }, { x: 1360, v: blg, fl: fw, col: DOWN, fl2: fl, col2: UP }].map((s, i) => (
        <div key={i} style={{ position: "absolute", left: s.x - 200, width: 400, top: 600, textAlign: "center", opacity: rate }}>
          <Tiny col={JX.mute} size={18}>RATING</Tiny>
          <Big size={110} col={s.fl > 0.05 ? s.col : s.fl2 > 0.05 ? s.col2 : JX.ink} style={{ transform: `scale(${1 + 0.08 * Math.max(s.fl, s.fl2)})` }}>{Math.round(s.v)}</Big>
        </div>
      ))}
      {chip("GAME 1: GEN.G WIN", wa(0, "win") - 4, wa(0, "lose") - 4)}
      {chip("GAME 2: BLG WIN", wa(0, "lose") - 4, wa(0, "gap") - 4)}
      <div style={{ position: "absolute", left: 760, width: 400, top: 650, textAlign: "center", opacity: gapO * (1 - bar * 0.0) }}>
        <Tiny col={JX.mute} size={18}>GAP</Tiny><Big size={64}>{Math.round(gen - blg)}</Big>
      </div>
      <div style={{ position: "absolute", left: BX, top: BY + 70, width: BWID, height: 70, borderRadius: 35, overflow: "hidden", opacity: k(f, wa(0, "likely") - 4, 8), background: "rgba(255,255,255,0.06)" }}>
        <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${p * 100}%`, background: `linear-gradient(90deg, ${JX.gold}60, ${JX.gold})` }} />
        <div style={{ position: "absolute", right: 0, top: 0, bottom: 0, width: `${(1 - p) * 100}%`, background: `linear-gradient(270deg, ${JX.blue}60, ${JX.blue})`, boxShadow: forty > 0 ? `inset 0 0 0 ${5 * forty}px ${JX.ink}` : undefined, borderRadius: "0 35px 35px 0" }} />
        <div style={{ position: "absolute", left: `${p * 100}%`, top: -6, bottom: -6, width: 4, background: JX.ink }} />
      </div>
      <div style={{ position: "absolute", left: BX + 24, top: BY + 78, opacity: bar }}><Big size={52} col={JX.dark} style={{ transform: `scale(${1 + 0.12 * sixty})`, transformOrigin: "0 50%" }}>{Math.round(p * 100)}%</Big></div>
      <div style={{ position: "absolute", left: BX + BWID - 124, width: 100, textAlign: "right", top: BY + 78, opacity: bar }}><Big size={52} style={{ transform: `scale(${1 + 0.12 * forty})`, transformOrigin: "100% 50%" }}>{100 - Math.round(p * 100)}%</Big></div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: BY + 20, textAlign: "center", opacity: k(f, wa(0, "likely") - 4, 8) }}><Tiny col={JX.mute} size={18}>CHANCE TO WIN GAME 3</Tiny></div>
      <Subs show={sub} ids={["E1"]} texts={CE.texts} clock={CE} />
    </AbsoluteFill>
  );
};

/* ================================================= [30] penalties =================================================
 * Ref: Jxmy court zones, "I Added A 4 Point Line To The NBA" (XyihDTdpF8w) g03, 5:00-5:12: the playing area drawn flat,
 * one zone sweeps in with its colour and its number lands, then the next. Ours: a goal from the penalty spot split
 * down the middle. Numbers: Jordet (script [30]; CHECK on the paper). */
const C30 = voClock(["30"]);
export const L30_DUR = C30.dur + 24;
export const PenaltyGoal: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C30;
  const head = k(f, 0, 10);
  const L = 400, R = 1520, TOP = 250, GR = 790, MID = (L + R) / 2;
  const sw1 = ease(f, wa(0, "scoring"), 20), n1 = k(f, wa(0, "ninety"), 10);
  const sw2 = ease(f, wa(0, "missing"), 20), n2 = k(f, wa(0, "sixty"), 10);
  const half = (x0: number, t: number, col: string, fromLeft: boolean) => {
    const w = (MID - L) * t;
    return <div style={{ position: "absolute", left: fromLeft ? x0 : x0 + (MID - L) - w, top: TOP, width: w, height: GR - TOP, background: `${col}`, opacity: 0.62 }} />;
  };
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="PENALTY SHOOTOUTS" sub="HOW OFTEN THE KICK WENT IN" o={head} x={960 - 290} />
      {/* grass */}
      <div style={{ position: "absolute", left: 0, right: 0, top: GR, bottom: 0, background: "linear-gradient(180deg, #2f5a35, #1b3320)", opacity: head }} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {/* net */}
        {Array.from({ length: 29 }, (_, i) => <line key={"v" + i} x1={L + (i * (R - L)) / 28} x2={L + (i * (R - L)) / 28} y1={TOP} y2={GR} stroke="#fff" strokeOpacity={0.09} strokeWidth={2} />)}
        {Array.from({ length: 14 }, (_, i) => <line key={"h" + i} x1={L} x2={R} y1={TOP + (i * (GR - TOP)) / 13} y2={TOP + (i * (GR - TOP)) / 13} stroke="#fff" strokeOpacity={0.09} strokeWidth={2} />)}
        <line x1={0} x2={1920} y1={GR} y2={GR} stroke="#fff" strokeOpacity={0.8} strokeWidth={5} />
      </svg>
      {half(L, sw1, UP, true)}
      {half(MID, sw2, DOWN, false)}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        <path d={`M${L} ${GR} L${L} ${TOP} L${R} ${TOP} L${R} ${GR}`} fill="none" stroke="#F4F4F0" strokeWidth={22} strokeLinejoin="miter" />
        <line x1={MID} x2={MID} y1={TOP + 14} y2={GR} stroke="#fff" strokeOpacity={0.75} strokeWidth={4} strokeDasharray="18 14" />
        <circle cx={MID} cy={985} r={30} fill="#F4F4F0" />
        <path d={`M${MID - 9} ${972} l18 0 l6 15 l-15 11 l-15 -11 z`} fill="#16181C" />
      </svg>
      {[{ x: L, o: sw1, n: n1, t: "SCORE TO WIN", v: "92%" }, { x: MID, o: sw2, n: n2, t: "MISS AND YOU LOSE", v: "62%" }].map((h, i) => (
        <div key={i} style={{ position: "absolute", left: h.x, width: MID - L, top: TOP + 90, textAlign: "center", opacity: h.o }}>
          <Big size={58} style={{ letterSpacing: 2, textShadow: "0 2px 8px rgba(0,0,0,0.5)" }}>{h.t}</Big>
          <Big size={200} style={{ marginTop: 30, opacity: h.n, transform: `scale(${0.85 + 0.15 * h.n})`, textShadow: "0 4px 14px rgba(0,0,0,0.45)" }}>{h.v}</Big>
        </div>
      ))}
      <Subs show={sub} ids={["30"]} texts={C30.texts} clock={C30} />
    </AbsoluteFill>
  );
};

/* ================================================= [35]-[40] Los Ratones =================================================
 * Ref: Jxmy one bar per game under the record, "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I)
 * g05, 4:41-4:56: wins up green, losses down red. One graph that changes: first the results, then the same bars re-grow
 * to the gold lead at 15 (colour keeps the result), never two views on screen at once.
 * Data: sources/FACTS-LOG.md (1 Dec evening): Leaguepedia results, Oracle's Elixir team gold at 15; win chance
 * 1 / (1 + e^(-0.566 x lead in thousands)). Fact-check 2 Dec (models-v2/m6_winprob15.json): from the 10 games behind a normal
 * team wins 2.8, five or more about 1 in 9 (11%); VIT +2,994 -> 86%. */
// ay draft 7 notes 19/20 (R1/R2): no calendar, this graph from line 35, with the win chance under every bar back (draft 5's
// row, never asked to change). Clocked on the draft 7 lines; m6 win chance per game (models-v2/m6_winprob15.json).
// 9.1: clocked to the draft 9 voice (vo_p9.json) so the bars land on the current words
const CR = voClock9(["35", "36", "37", "38", "39", "40"]);
// council 9 (3 Dec): one baseline, the lane model (c17_los_ratones_games_at_15.csv), same as lines 38-39
const WINP = [40, 7, 10, 9, 21, 25, 16, 25, 23, 34, 88];
export const L35_40_DUR6 = CR.dur + 24;
// Logos (ay draft 6 note 20): Leaguepedia square logos; KC Blue uses Karmine Corp's logo, so it carries a small "BLUE" tag.
const RG: { opp: string; logo?: string; inv?: boolean; tag?: string; w: boolean; gd: number }[] = [
  { opp: "FNC", logo: "Fnatic.png", w: false, gd: -320 }, { opp: "KCB", logo: "Karmine_Corp_Blue.png", tag: "BLUE", w: false, gd: -2741 },
  { opp: "KC", logo: "Karmine_Corp.png", w: false, gd: -2628 }, { opp: "GX", logo: "GIANTX.png", inv: true, w: false, gd: -3119 },
  { opp: "TH", logo: "Team_Heretics.png", w: true, gd: -2898 }, { opp: "SHF", logo: "Shifters.png", w: true, gd: -2431 },
  { opp: "MKOI", logo: "Movistar_KOI.png", w: true, gd: -1362 }, { opp: "G2", logo: "G2_Esports.png", w: true, gd: -1018 },
  { opp: "NAVI", logo: "Natus_Vincere.png", w: false, gd: -1127 }, { opp: "SK", logo: "SK_Gaming.png", inv: true, w: true, gd: -2069 },
  { opp: "VIT", logo: "Team_Vitality.png", w: false, gd: 2994 },
];
const RX0 = 330, RSL = 128, RBW = 88, RZY = 590, RPPG = 0.072, RFIX = 120;
const CR37 = voClock7(["37", "38", "39", "40"]);
export const L37_40_DUR6 = CR37.dur + 24;
export const RatonesStrip: React.FC<{ sub?: boolean; from37?: boolean }> = ({ sub = true, from37 = false }) => {
  const f = useCurrentFrame();
  // from37: the calendar (L35-36) has already shown the first 8 games, so those bars stand from frame 0
  const C = from37 ? CR37 : CR, o = from37 ? 2 : 0;
  const wa = (i: number, t: string, n?: number) => C.wa(i - o, t, n);
  const sw = (i: number, t: string, n?: number) => { try { return wa(i, t, n); } catch { return 99999; } };
  const starts = [0, 0, ...C.starts.slice(from37 ? 0 : 2)];
  const end = (i: number) => C.end(i - o);
  const head = from37 ? 1 : k(f, 0, 10);
  const land = (from37 ? [0, 1, 2, 3, 4, 5, 6, 7].map(() => -30) : [0, 1, 2, 3].map((i) => sw(0, "lost") + 2 + i * 6)
    .concat([0, 1, 2, 3].map((i) => sw(1, "won") + 2 + i * 6)))
    .concat([0, 6, 12].map((d) => starts[2] + (from37 ? 12 : 2) + d));
  const goldAt = sw(2, "gold");
  const g = (i: number) => ease(f, goldAt + i * 3, 18);
  const tenOf = interpolate(f, [sw(2, "ten"), sw(2, "ten") + 8, end(2), end(2) + 8], [0, 1, 1, 0], clamp);
  const every = interpolate(f, [sw(2, "every"), sw(2, "every") + 8, end(2), end(2) + 8], [0, 1, 1, 0], clamp);
  const exp = interpolate(f, [sw(3, "two"), sw(3, "two") + 10, starts[4], starts[4] + 8], [0, 1, 1, 0], clamp);
  const act = interpolate(f, [sw(3, "five", 2), sw(3, "five", 2) + 10, starts[4], starts[4] + 8], [0, 1, 1, 0], clamp);
  const nine = interpolate(f, [sw(3, "thirty"), sw(3, "thirty") + 10, starts[4], starts[4] + 8], [0, 1, 1, 0], clamp);
  const vit = k(f, sw(4, "ahead"), 10), eighty = k(f, sw(4, "eighty"), 10);
  const lostV = k(f, sw(5, "lost"), 10), ninth = k(f, sw(5, "missed"), 10);
  const gk = g(5);
  let w = 0, l = 0;
  RG.forEach((r, i) => { if (f >= land[i] && i < 10) { if (r.w) w++; else l++; } });
  if (f >= sw(5, "lost")) l++;
  return (
    <AbsoluteFill>
      <Concrete />
      <Logo src="Los_Ratones.png" x={170} y={130} s={120} o={head} invert />
      <div style={{ position: "absolute", left: 250, top: 78, opacity: head }}><Big size={60}>LOS RATONES</Big><Tiny col={JX.mute} size={20}>LEC VERSUS 2026, GAME BY GAME</Tiny></div>
      <div style={{ position: "absolute", right: 130, top: 70, textAlign: "right", opacity: head }}>
        <Big size={110}>{w} - {l}</Big><Tiny col={JX.mute} size={18}>WINS · LOSSES</Tiny>
      </div>
      {/* [38] expected vs actual */}
      <div style={{ position: "absolute", left: 680, top: 66, display: "flex", gap: 50, alignItems: "flex-end" }}>
        <div style={{ textAlign: "center", opacity: exp }}><Big size={100} col={JX.grey}>≈ 2</Big><Tiny col={JX.mute} size={18}>THE MODEL EXPECTED</Tiny></div>
        <div style={{ textAlign: "center", opacity: act }}><Big size={100} col={UP}>5</Big><Tiny col={JX.mute} size={18}>LOS RATONES WON</Tiny></div>
        <div style={{ textAlign: "center", opacity: nine }}><Big size={100} col={JX.ink}>1 IN 30</Big><Tiny col={JX.mute} size={18}>HOW OFTEN THAT HAPPENS</Tiny></div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={RX0 - 40} x2={RX0 + 11 * RSL} y1={RZY} y2={RZY} stroke="#fff" strokeOpacity={0.6 * head} strokeWidth={3} />
        {[3000, 2000, 1000, -1000, -2000, -3000].map((v) => (
          <g key={v} opacity={gk * 0.9}>
            <line x1={RX0 - 40} x2={RX0 + 11 * RSL} y1={RZY - v * RPPG} y2={RZY - v * RPPG} stroke="#fff" strokeOpacity={0.07} strokeWidth={2} />
            <text x={RX0 - 54} y={RZY - v * RPPG + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={18} fill={JX.mute}>{v > 0 ? `+${v / 1000}K` : `−${-v / 1000}K`}</text>
          </g>))}
      </svg>
      <div style={{ position: "absolute", left: 70, top: RZY - 14, opacity: head * (1 - gk) }}><Tiny col={JX.mute} size={18}>WON ↑<br />LOST ↓</Tiny></div>
      <div style={{ position: "absolute", left: 40, top: 300, width: 200, textAlign: "right", opacity: gk }}><Tiny col={JX.ink} size={20}>GOLD AHEAD<br />AT 15 MIN</Tiny></div>
      {RG.map((r, i) => {
        const t = ease(f, land[i], 12);
        if (t <= 0) return null;
        const last = i === 10;
        const fixed = (last ? 0 : r.w ? RFIX : -RFIX) * t;
        const gh = r.gd * RPPG;
        const hv = fixed + (gh - fixed) * g(i);
        const col = last ? (lostV > 0.5 ? DOWN : JX.grey) : r.w ? UP : DOWN;
        const x = RX0 + i * RSL;
        const top = hv >= 0 ? RZY - hv : RZY, hh = Math.abs(hv);
        const lit = r.w ? every : 0;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: x, top, width: RBW, height: Math.max(hh, last && hh < 4 ? 4 : 0), opacity: t,
              borderRadius: hv >= 0 ? `${RBW / 2}px ${RBW / 2}px 0 0` : `0 0 ${RBW / 2}px ${RBW / 2}px`,
              background: `linear-gradient(${hv >= 0 ? 180 : 0}deg, ${col}, ${col}c8 45%, ${col}50)`,
              outline: lit > 0.05 || (last && vit > 0.05) ? `${5 * Math.max(lit, last ? vit : 0)}px solid ${JX.ink}` : undefined, outlineOffset: 3 }} />
            {/* ay draft 6 note 22: the result is written in the bar, not only its colour */}
            {(!last || lostV > 0.5) && (() => {
              const inside = hh >= 64, ly = hv >= 0 ? (inside ? RZY - hh + 10 : RZY - hh - 52) : (inside ? RZY + hh - 54 : RZY + hh + 8);
              return <div style={{ position: "absolute", left: x, width: RBW, top: ly, textAlign: "center", opacity: t }}>
                <Big size={44} col={inside ? "#101114" : col}>{last ? "L" : r.w ? "W" : "L"}</Big></div>;
            })()}
            {r.tag && <div style={{ position: "absolute", left: x - 20, width: RBW + 40, top: 918, textAlign: "center", opacity: t }}><Tiny col={JX.mute} size={16}>{r.tag}</Tiny></div>}
            {r.logo ? <Logo src={r.logo} x={x + RBW / 2} y={880} s={70} o={t} invert={r.inv} /> :
              <div style={{ position: "absolute", left: x - 20, width: RBW + 40, top: 866, textAlign: "center", opacity: t }}><Tiny col={JX.mute} size={20}>{r.opp}</Tiny></div>}
          </React.Fragment>
        );
      })}
      {/* ay draft 7 note 20: the model's win chance at 15 under each game (draft 5 row), on "chance" in line 38 */}
      <div style={{ position: "absolute", left: 0, width: RX0 - 30, top: 962, textAlign: "right", opacity: k(f, sw(3, "chance"), 8) }}><Tiny col={JX.mute} size={18}>WIN CHANCE<br />AT 15 MIN</Tiny></div>
      {RG.map((r, i) => {
        const s = k(f, sw(3, "chance") + i * 3, 8);
        const hot = i === 10 ? eighty : 0;
        return <div key={"wc" + i} style={{ position: "absolute", left: RX0 + i * RSL - 20, width: RBW + 40, top: 952, textAlign: "center", opacity: s }}>
          <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 38, color: hot > 0.5 ? "#101114" : JX.ink, background: hot > 0.5 ? UP : "rgba(242,242,238,0.10)", padding: "2px 12px" }}>{WINP[i]}%</span>
        </div>;
      })}
      {/* "10 OF 11" only while it's said */}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 960, textAlign: "center", opacity: tenOf }}>
        <span style={{ background: DOWN, color: "#fff", fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 1.5, padding: "6px 30px", borderRadius: 40 }}>BEHIND AT 15 IN 10 OF 11</span>
      </div>
      {/* [39] VIT: +2,994 and the win chance */}
      <div style={{ position: "absolute", left: RX0 + 10 * RSL - 150, width: RBW + 300, top: RZY - 2994 * RPPG - 76, textAlign: "center", opacity: vit }}><Big size={50}>+2,994</Big></div>
      <div style={{ position: "absolute", left: RX0 + 10 * RSL - 330, top: RZY - 2994 * RPPG - 12, textAlign: "right", width: 300, opacity: eighty }}>
        <Tiny col={JX.mute} size={18}>WIN CHANCE</Tiny><Big size={80} col={UP}>88%</Big>
      </div>
      <div style={{ position: "absolute", left: 860, top: 50, opacity: ninth }}><Big size={130} col={DOWN}>9TH</Big><Tiny col={JX.mute} size={18}>MISSED PLAYOFFS</Tiny></div>
      <Subs show={sub} ids={from37 ? ["37", "38", "39", "40"] : ["35", "36", "37", "38", "39", "40"]} texts={C.texts} clock={C} />
    </AbsoluteFill>
  );
};

/* [35]-[40] draft 9.8: RatonesStrip (9.6, ref Jxmy 4lbvnNVGd-I g05 bars per game) clocked to the 9.7 lines 35, 37, 38r, 39, 40 */
const CR98 = voClock9(["35", "37", "38r", "39", "40"]);
export const L35_40_DUR98 = CR98.dur + 24;
export const RatonesStrip98: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const from37 = false;
  const f = useCurrentFrame();
  // from37: the calendar (L35-36) has already shown the first 8 games, so those bars stand from frame 0
  const C = CR98, o = 0;
  const wa = (i: number, t: string, n?: number) => C.wa(i - o, t, n);
  const sw = (i: number, t: string, n?: number) => { try { return wa(i, t, n); } catch { return 99999; } };
  const starts = [0, 0, ...C.starts.slice(from37 ? 0 : 2)];
  const end = (i: number) => C.end(i - o);
  const head = from37 ? 1 : k(f, 0, 10);
  // 9.8 (ay 9.7 P21): the 9.6 graph back; only the "won 5 of the next 6" fix kept: the first four losses land on "lost",
  // the next six on "won five of their next six", Vitality only when line 39 names it
  const land = [0, 1, 2, 3].map((i) => sw(0, "lost") + 2 + i * 6)
    .concat([0, 1, 2, 3, 4, 5].map((i) => sw(0, "won") + 2 + i * 5))
    .concat([sw(3, "vitality")]);
  const goldAt = sw(1, "gold");
  const g = (i: number) => ease(f, goldAt + i * 3, 18);
  const tenOf = interpolate(f, [sw(1, "ten"), sw(1, "ten") + 8, end(1), end(1) + 8], [0, 1, 1, 0], clamp);
  const every = interpolate(f, [sw(1, "every"), sw(1, "every") + 8, end(1), end(1) + 8], [0, 1, 1, 0], clamp);
  const exp = interpolate(f, [sw(2, "two"), sw(2, "two") + 10, end(2) + 4, end(2) + 4 + 8], [0, 1, 1, 0], clamp);
  const act = interpolate(f, [sw(2, "five", 2), sw(2, "five", 2) + 10, end(2) + 4, end(2) + 4 + 8], [0, 1, 1, 0], clamp);
  const nine = interpolate(f, [sw(2, "thirty"), sw(2, "thirty") + 10, end(2) + 4, end(2) + 4 + 8], [0, 1, 1, 0], clamp);
  const vit = k(f, sw(3, "ahead"), 10), eighty = k(f, sw(3, "eighty"), 10);
  const lostV = k(f, sw(4, "lost"), 10), ninth = k(f, sw(4, "missed"), 10);
  const gk = g(5);
  let w = 0, l = 0;
  RG.forEach((r, i) => { if (f >= land[i] && i < 10) { if (r.w) w++; else l++; } });
  if (f >= sw(4, "lost")) l++;
  return (
    <AbsoluteFill>
      <Concrete />
      <Logo src="Los_Ratones.png" x={170} y={130} s={120} o={head} invert />
      <div style={{ position: "absolute", left: 250, top: 78, opacity: head }}><Big size={60}>LOS RATONES</Big><Tiny col={JX.mute} size={20}>LEC VERSUS 2026, GAME BY GAME</Tiny></div>
      <div style={{ position: "absolute", right: 130, top: 70, textAlign: "right", opacity: head }}>
        <Big size={110}>{w} - {l}</Big><Tiny col={JX.mute} size={18}>WINS · LOSSES</Tiny>
      </div>
      {/* [38] expected vs actual */}
      <div style={{ position: "absolute", left: 680, top: 66, display: "flex", gap: 50, alignItems: "flex-end" }}>
        <div style={{ textAlign: "center", opacity: exp }}><Big size={100} col={JX.grey}>≈ 2</Big><Tiny col={JX.mute} size={18}>THE MODEL EXPECTED</Tiny></div>
        <div style={{ textAlign: "center", opacity: act }}><Big size={100} col={UP}>5</Big><Tiny col={JX.mute} size={18}>LOS RATONES WON</Tiny></div>
        <div style={{ textAlign: "center", opacity: nine }}><Big size={100} col={JX.ink}>1 IN 30</Big><Tiny col={JX.mute} size={18}>HOW OFTEN THAT HAPPENS</Tiny></div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={RX0 - 40} x2={RX0 + 11 * RSL} y1={RZY} y2={RZY} stroke="#fff" strokeOpacity={0.6 * head} strokeWidth={3} />
        {[3000, 2000, 1000, -1000, -2000, -3000].map((v) => (
          <g key={v} opacity={gk * 0.9}>
            <line x1={RX0 - 40} x2={RX0 + 11 * RSL} y1={RZY - v * RPPG} y2={RZY - v * RPPG} stroke="#fff" strokeOpacity={0.07} strokeWidth={2} />
            <text x={RX0 - 54} y={RZY - v * RPPG + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={18} fill={JX.mute}>{v > 0 ? `+${v / 1000}K` : `−${-v / 1000}K`}</text>
          </g>))}
      </svg>
      <div style={{ position: "absolute", left: 70, top: RZY - 14, opacity: head * (1 - gk) }}><Tiny col={JX.mute} size={18}>WON ↑<br />LOST ↓</Tiny></div>
      <div style={{ position: "absolute", left: 40, top: 300, width: 200, textAlign: "right", opacity: gk }}><Tiny col={JX.ink} size={20}>GOLD AHEAD<br />AT 15 MIN</Tiny></div>
      {/* 9.8 QA T4: the ten LEC opponents wait faintly from "LEC" so the strip isn't empty for 6 s before "lost" */}
      {RG.map((r, i) => {
        if (i >= 10) return null;
        const o = 0.7 * k(f, Math.min(sw(0, "lec"), 4) + i * 2, 8) * (1 - ease(f, land[i], 12));  // fix list A6 (10 Dec): the opponents are there from the first frames
        if (o <= 0) return null;
        const x = RX0 + i * RSL;
        return r.logo ? <Logo key={"pre" + i} src={r.logo} x={x + RBW / 2} y={880} s={70} o={o} invert={r.inv} /> :
          <div key={"pre" + i} style={{ position: "absolute", left: x - 20, width: RBW + 40, top: 866, textAlign: "center", opacity: o }}><Tiny col={JX.mute} size={20}>{r.opp}</Tiny></div>;
      })}
      {RG.map((r, i) => {
        const t = ease(f, land[i], 12);
        if (t <= 0) return null;
        const last = i === 10;
        const fixed = (last ? 0 : r.w ? RFIX : -RFIX) * t;
        const gh = r.gd * RPPG;
        const hv = fixed + (gh - fixed) * g(i);
        const col = last ? (lostV > 0.5 ? DOWN : JX.grey) : r.w ? UP : DOWN;
        const x = RX0 + i * RSL;
        const top = hv >= 0 ? RZY - hv : RZY, hh = Math.abs(hv);
        const lit = r.w ? every : 0;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: x, top, width: RBW, height: Math.max(hh, last && hh < 4 ? 4 : 0), opacity: t,
              borderRadius: hv >= 0 ? `${RBW / 2}px ${RBW / 2}px 0 0` : `0 0 ${RBW / 2}px ${RBW / 2}px`,
              background: `linear-gradient(${hv >= 0 ? 180 : 0}deg, ${col}, ${col}c8 45%, ${col}50)`,
              outline: lit > 0.05 || (last && vit > 0.05) ? `${5 * Math.max(lit, last ? vit : 0)}px solid ${JX.ink}` : undefined, outlineOffset: 3 }} />
            {/* ay draft 6 note 22: the result is written in the bar, not only its colour */}
            {(!last || lostV > 0.5) && (() => {
              const inside = hh >= 64, ly = hv >= 0 ? (inside ? RZY - hh + 10 : RZY - hh - 52) : (inside ? RZY + hh - 54 : RZY + hh + 8);
              return <div style={{ position: "absolute", left: x, width: RBW, top: ly, textAlign: "center", opacity: t }}>
                <Big size={44} col={inside ? "#101114" : col}>{last ? "L" : r.w ? "W" : "L"}</Big></div>;
            })()}
            {r.tag && <div style={{ position: "absolute", left: x - 20, width: RBW + 40, top: 918, textAlign: "center", opacity: t }}><Tiny col={JX.mute} size={16}>{r.tag}</Tiny></div>}
            {r.logo ? <Logo src={r.logo} x={x + RBW / 2} y={880} s={70} o={t} invert={r.inv} /> :
              <div style={{ position: "absolute", left: x - 20, width: RBW + 40, top: 866, textAlign: "center", opacity: t }}><Tiny col={JX.mute} size={20}>{r.opp}</Tiny></div>}
          </React.Fragment>
        );
      })}
      {/* ay draft 7 note 20: the model's win chance at 15 under each game (draft 5 row), on "chance" in line 38 */}
      <div style={{ position: "absolute", left: 0, width: RX0 - 30, top: 962, textAlign: "right", opacity: k(f, sw(2, "chance"), 8) }}><Tiny col={JX.mute} size={18}>WIN CHANCE<br />AT 15 MIN</Tiny></div>
      {RG.map((r, i) => {
        const s = i === 10 ? k(f, land[10], 8) : k(f, sw(2, "chance") + i * 3, 8);
        const hot = i === 10 ? eighty : 0;
        return <div key={"wc" + i} style={{ position: "absolute", left: RX0 + i * RSL - 20, width: RBW + 40, top: 952, textAlign: "center", opacity: s }}>
          <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 38, color: hot > 0.5 ? "#101114" : JX.ink, background: hot > 0.5 ? UP : "rgba(242,242,238,0.10)", padding: "2px 12px" }}>{WINP[i]}%</span>
        </div>;
      })}
      {/* "10 OF 11" only while it's said */}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 960, textAlign: "center", opacity: tenOf }}>
        <span style={{ background: DOWN, color: "#fff", fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 1.5, padding: "6px 30px", borderRadius: 40 }}>BEHIND AT 15 IN 10 OF 11</span>
      </div>
      {/* [39] VIT: +2,994 and the win chance */}
      <div style={{ position: "absolute", left: RX0 + 10 * RSL - 150, width: RBW + 300, top: RZY - 2994 * RPPG - 76, textAlign: "center", opacity: vit }}><Big size={50}>+2,994</Big></div>
      <div style={{ position: "absolute", left: RX0 + 10 * RSL - 330, top: RZY - 2994 * RPPG - 12, textAlign: "right", width: 300, opacity: eighty }}>
        <Tiny col={JX.mute} size={18}>WIN CHANCE</Tiny><Big size={80} col={UP}>88%</Big>
      </div>
      <div style={{ position: "absolute", left: 860, top: 50, opacity: ninth }}><Big size={130} col={DOWN}>9TH</Big><Tiny col={JX.mute} size={18}>MISSED PLAYOFFS</Tiny></div>
      <Subs show={sub} ids={["35", "37", "38r", "39", "40"]} texts={C.texts} clock={C} />
    </AbsoluteFill>
  );
};

/* ================================================= [P2]-[P3] peaking =================================================
 * P2 ref: Jxmy expectation vs performance slope, "This MVP Race Makes No Sense" (eatF7QHwga4) g07: two columns, a
 * line between, badge at each end, green when better than expected.
 * P3 ref: Jxmy diverging bars, "We Are Witnessing The Worst Pro Sports Team" (4lbvnNVGd-I) g05 / Rlyp8PLqFS0 g07.
 * Data: analysis/draft6/peaking.json + peaking.py per year (Worlds games vs the other LCK teams at the same Worlds,
 * per 100): Gen.G 2022 -27.1, 2023 -14.0, 2024 -18.4, 2025 -17.7; T1 +2.4, +26.9, +33.0, +1.8.
 * (Gen.G's own season -> Worlds slope is +3.7 -> +4.6, i.e. NOT the opposite of T1's, so it isn't drawn.) */
const CP = voClock(["P2", "P3"]);
export const LP2_3_DUR = CP.dur + 24;
// models-v2/m9_peaking.json (2 Dec, overrides peaking.json): vs other same-league teams at the same Worlds, per 100
const PY = [{ y: 2022, g: -34.8, t: 3.2 }, { y: 2023, g: -17.6, t: 40.8 }, { y: 2024, g: -25.2, t: 49.1 }, { y: 2025, g: -22.4, t: 3.0 }];
export const Peaking: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa, starts } = CP;
  const sw = starts[1];
  const p1 = 1 - k(f, sw, 8), p2 = k(f, sw + 6, 10);
  const head = k(f, 0, 10);
  const a = k(f, wa(0, "regular"), 10), b = ease(f, wa(0, "worlds"), 20), s17 = k(f, wa(0, "seventeen"), 8);
  // P2 (fact-check 2 Dec): part of +17 is Korea being under-rated; against the other Korean teams at the same Worlds T1 are +8.3 (m9)
  const dim = 1 - 0.55 * k(f, wa(0, "korea"), 12), kr = ease(f, wa(0, "korean"), 20), krL = k(f, wa(0, "korean") + 14, 8), ahead = k(f, wa(0, "ahead"), 8);
  const XL = 640, XR = 1280, Y0 = 640, PPU = 14;
  const yv = (v: number) => Y0 - v * PPU;
  const gb = ease(f, wa(1, "worse"), 20), tb = ease(f, wa(1, "better"), 20);
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ opacity: p1 }}>
        <TitleTag title="T1: WHEN DO THEY PEAK?" sub="GAMES WON ABOVE WHAT OUR MODEL EXPECTS, PER 100" o={head} x={110} />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          {[20, 10, 0, -10].map((v) => <g key={v} opacity={head}><line x1={440} x2={1480} y1={yv(v)} y2={yv(v)} stroke="#fff" strokeOpacity={v ? 0.07 : 0.5} strokeWidth={v ? 2 : 3} strokeDasharray={v ? undefined : "14 10"} />
            <text x={420} y={yv(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v > 0 ? `+${v}` : v ? `−${-v}` : "0"}</text></g>)}
          <line x1={XL} y1={yv(-1.1)} x2={XL + (XR - XL) * b} y2={yv(-1.1 + (17.5 + 1.1) * b)} stroke={UP} strokeWidth={8} strokeLinecap="round" opacity={dim} />
          {kr > 0 && <line x1={XL} y1={yv(-1.1)} x2={XL + (XR - XL) * kr} y2={yv(-1.1 + (8.3 + 1.1) * kr)} stroke={UP} strokeWidth={8} strokeLinecap="round" />}
        </svg>
        <div style={{ position: "absolute", left: 1490, top: yv(0) - 38, opacity: head }}><Tiny col={JX.mute} size={18}>WHAT THE<br />MODEL EXPECTS</Tiny></div>
        <Logo src="T1.png" x={XL} y={yv(-1.1)} s={110} o={a} />
        <Logo src="T1.png" x={XR} y={yv(17.5)} s={110} o={k(f, wa(0, "worlds") + 14, 8) * dim} />
        <Logo src="T1.png" x={XR} y={yv(8.3)} s={110} o={krL} />
        <div style={{ position: "absolute", left: XR + 80, top: yv(8.3) - 92, opacity: krL }}>
          <Big size={70} col={ahead > 0.5 ? UP : JX.ink}>+8</Big><Tiny col={JX.ink} size={18}>AGAINST THE OTHER<br />KOREAN TEAMS</Tiny></div>
        <div style={{ position: "absolute", left: XL - 200, width: 400, top: 830, textAlign: "center", opacity: a }}><Big size={46}>REGULAR SEASON</Big><Big size={70} col={DOWN}>−1</Big></div>
        <div style={{ position: "absolute", left: XR - 200, width: 400, top: 830, textAlign: "center", opacity: k(f, wa(0, "worlds"), 8) }}><Big size={46}>WORLDS</Big><Big size={70} col={UP} style={{ opacity: s17 * dim }}>+17</Big></div>
      </div>
      {/* P3 as a heatmap table (rebuilt 2 Dec for variety). Ref: Jxmy "This Is The Only Way To Settle This Debate"
          (XMaPrXzclaQ) g05: a table whose cells are coloured by value, a row per subject, a column per measure. */}
      <div style={{ opacity: p2 }}>
        <TitleTag title="AT WORLDS, AGAINST THE OTHER KOREAN TEAMS" sub="GAMES WON ABOVE WHAT OUR MODEL EXPECTS, PER 100" o={p2} x={110} />
        {PY.map((r, c) => (
          <div key={r.y} style={{ position: "absolute", left: 560 + c * 300, width: 280, top: 300, textAlign: "center" }}><Big size={60}>{r.y}</Big></div>
        ))}
        {[{ logo: "GenG.png", key: "g" as const, t: gb, y: 400 }, { logo: "T1.png", key: "t" as const, t: tb, y: 640 }].map((row) => (
          <React.Fragment key={row.logo}>
            <Logo src={row.logo} x={400} y={row.y + 110} s={150} o={p2} />
            {PY.map((r, c) => {
              const v = r[row.key], t = ease(f, (row.key === "g" ? wa(1, "worse") : wa(1, "better")) + c * 5, 12);
              const col = v >= 0 ? UP : DOWN, a = Math.min(1, 0.3 + Math.abs(v) / 36), hex = Math.round(a * 255).toString(16).padStart(2, "0");
              return (
                <div key={c} style={{ position: "absolute", left: 560 + c * 300, top: row.y, width: 280, height: 220, borderRadius: 14, opacity: t,
                  background: `${col}${hex}`, border: `4px solid ${col}`, boxSizing: "border-box",
                  display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${0.9 + 0.1 * t})` }}>
                  <Big size={88} col={JX.ink}>{v > 0 ? "+" : "−"}{Math.abs(Math.round(v))}</Big>
                </div>
              );
            })}
          </React.Fragment>
        ))}
      </div>
      <Subs show={sub} ids={["P2", "P3"]} texts={CP.texts} clock={CP} />
    </AbsoluteFill>
  );
};

/* ================================================= [P2]-[P3c] peaking, one graph (ay draft 7 notes 23/24) =================================================
 * Restore of the draft 6 P2 graph above ("T1: when do they peak?": regular season and Worlds columns, logos at their values;
 * ref eatF7QHwga4 g07 expectation vs performance), changed only as ay asked: the line between the logos is gone (draft 6
 * note 23, the logos stay on the graph) and Gen.G's regular season and Worlds go on the same graph (draft 7 note 24, draft 6
 * note 24: one graph, not two). Data: models-v2/m9_peaking.json, per 100 games, 2015-2026: T1 regular season -1.1, Worlds
 * +17.5, Worlds vs the other Korean teams +8.3; Gen.G regular season +3.7, Worlds vs the other Korean teams -6.2.
 * Clock: the draft 6 P2+P3 words for now (the draft 8 P2/P3 lines are being rewritten; retime on lines-draft8.json). */
export const PeakingOne: React.FC<{ sub?: boolean; C?: ReturnType<typeof voClock> }> = ({ sub = true, C = CP }) => {
  const f = useCurrentFrame();
  const { wa } = C;
  const head = k(f, 0, 10);
  const XL = 760, XR = 1280, Y0 = 640, PPU = 14, DX = 75;
  const yv = (v: number) => Y0 - v * PPU;
  const tReg = k(f, wa(0, "regular"), 10), tW = k(f, wa(0, "worlds") + 6, 10), s17 = k(f, wa(0, "seventeen"), 8);
  const dim = 1 - 0.65 * k(f, wa(0, "korea"), 12), krL = k(f, wa(0, "korean"), 10), ahead = k(f, wa(0, "ahead"), 8);
  const gReg = k(f, wa(1, "best"), 10), gW = k(f, wa(1, "worse"), 10), tBet = k(f, wa(1, "better"), 10);
  const lab = (x: number, v: number, o: number, col: string, right: boolean, txt: string) => (
    <div style={{ position: "absolute", left: right ? x + 62 : x - 62 - 160, width: 160, top: yv(v) - 40, textAlign: right ? "left" : "right", opacity: o }}><Big size={64} col={col}>{txt}</Big></div>);
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="T1 AND GEN.G: WHEN DO THEY PEAK?" sub="GAMES WON ABOVE WHAT OUR MODEL EXPECTS, PER 100, 2015 TO 2026" o={head} x={110} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[20, 10, 0, -10].map((v) => <g key={v} opacity={head}><line x1={440} x2={1480} y1={yv(v)} y2={yv(v)} stroke="#fff" strokeOpacity={v ? 0.07 : 0.5} strokeWidth={v ? 2 : 3} strokeDasharray={v ? undefined : "14 10"} />
          <text x={420} y={yv(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v > 0 ? `+${v}` : v ? `−${-v}` : "0"}</text></g>)}
      </svg>
      <div style={{ position: "absolute", left: 1490, top: yv(0) - 38, opacity: head }}><Tiny col={JX.mute} size={18}>WHAT THE<br />MODEL EXPECTS</Tiny></div>
      {/* T1, left of each column */}
      <Logo src="T1.png" x={XL - DX} y={yv(-1.1)} s={100} o={tReg} />
      {lab(XL - DX, -1.1, tReg, DOWN, false, "−1")}
      <Logo src="T1.png" x={XR - DX} y={yv(17.5)} s={100} o={tW * dim} />
      {lab(XR - DX, 17.5, s17 * dim, UP, false, "+17")}
      <Logo src="T1.png" x={XR - DX} y={yv(8.3)} s={100} o={krL} />
      {lab(XR - DX, 8.3, krL, ahead > 0.5 || tBet > 0.5 ? UP : JX.ink, false, "+8")}
      {/* Gen.G, right of each column */}
      <Logo src="GenG.png" x={XL + DX} y={yv(3.7)} s={100} o={gReg} />
      {lab(XL + DX, 3.7, gReg, UP, true, "+4")}
      <Logo src="GenG.png" x={XR + DX} y={yv(-6.2)} s={100} o={gW} />
      {lab(XR + DX, -6.2, gW, DOWN, true, "−6")}
      <div style={{ position: "absolute", left: XL - 260, width: 520, top: 850, textAlign: "center", opacity: tReg }}><Big size={46}>REGULAR SEASON</Big></div>
      <div style={{ position: "absolute", left: XR - 300, width: 600, top: 850, textAlign: "center", opacity: tW }}>
        <Big size={46}>WORLDS</Big>
        <div style={{ opacity: krL }}><Tiny col={JX.ink} size={20}>AGAINST THE OTHER KOREAN TEAMS</Tiny></div>
      </div>
      <Subs show={sub} ids={["P2", "P3"]} texts={C.texts} clock={C} />
    </AbsoluteFill>
  );
};

/* ================================================= [P3b] Elo rank going into Worlds =================================================
 * Ref: Jxmy week-by-week leaderboard, "This MVP Race Makes No Sense" (eatF7QHwga4) g14 bump chart (a row per week,
 * logos at their rank). Data: analysis/draft6/favourite.json (rank by our Elo on the day each Worlds started). */
const CB = voClock(["P3b"]);
export const LP3B_DUR = CB.dur + 24;
// pl = where they finished at that Worlds (Leaguepedia TournamentResults; 3.5 = 3rd-4th, 6.5 = 5th-8th).
// ay draft 6 note 25: the graphic is liked; after "still" it flips from the Elo rank to where they placed, title with it.
const WR = [{ y: 2022, g: 1, t: 6, gp: 3.5, tp: 2, won: false }, { y: 2023, g: 2, t: 8, gp: 6.5, tp: 1, won: true }, { y: 2024, g: 1, t: 10, gp: 3.5, tp: 1, won: true },
  { y: 2025, g: 1, t: 5, gp: 3.5, tp: 1, won: true }, { y: 2026, g: 1, t: 6, gp: 2, tp: 3.5, won: false }];
const PLACE_COLS = [{ p: 1, t: "1ST" }, { p: 2, t: "2ND" }, { p: 3.5, t: "3RD-4TH" }, { p: 6.5, t: "5TH-8TH" }];
export const WorldsRank: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CB;
  const head = k(f, 0, 10);
  const RX = (r: number) => 420 + (r - 1) * 140, Y0 = 270, RH = 128;
  const gAt = wa(0, "number"), tAt = wa(0, "fifth"), flipAt = wa(0, "still");
  const flip = k(f, flipAt, 12);
  const mv = (i: number) => ease(f, flipAt + 6 + i * 5, 22);
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="RANK GOING INTO WORLDS" sub="BY OUR MODEL'S ELO, ON THE DAY EACH WORLDS STARTED" o={head * (1 - flip)} x={110} />
      <TitleTag title="WHERE THEY PLACED AT WORLDS" sub="FINAL STANDINGS" o={flip} x={110} />
      {Array.from({ length: 10 }, (_, i) => (
        <div key={i} style={{ position: "absolute", left: RX(i + 1) - 50, width: 100, top: 200, textAlign: "center", opacity: head * (1 - flip) }}><Big size={40} col={JX.mute}>#{i + 1}</Big></div>
      ))}
      {PLACE_COLS.map((c) => (
        <div key={c.t} style={{ position: "absolute", left: RX(c.p) - 90, width: 180, top: 200, textAlign: "center", opacity: flip }}><Big size={40} col={JX.mute}>{c.t}</Big></div>
      ))}
      {WR.map((r, i) => {
        const y = Y0 + i * RH, m = mv(i);
        const lit = r.won ? flip * m : 0;
        return (
          <React.Fragment key={r.y}>
            <div style={{ position: "absolute", left: 120, top: y, width: 1700, height: RH - 18, borderRadius: 16, background: `rgba(255,255,255,${0.03 + 0.07 * lit})`, border: `3px solid rgba(226,174,58,${lit})`, opacity: head }} />
            <div style={{ position: "absolute", left: 150, top: y + 24, opacity: head }}><Big size={58}>{r.y}</Big></div>
            <Logo src="GenG.png" x={RX(r.g + (r.gp - r.g) * m)} y={y + (RH - 18) / 2} s={84} o={k(f, gAt + i * 4, 8)} />
            <Logo src="T1.png" x={RX(r.t + (r.tp - r.t) * m)} y={y + (RH - 18) / 2} s={90} o={k(f, tAt + i * 4, 8)} />
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["P3b"]} texts={CB.texts} clock={CB} />
    </AbsoluteFill>
  );
};

/* ================================================= grouped pill pairs (m56, 45-46, 48) =================================================
 * Ref: Jxmy grouped pill bars, "This MVP Race Makes No Sense" (eatF7QHwga4) g06 all-in-one metrics. */
type Pill = { label: string; v: number; col: string; at: number; show?: string };
const PillPair: React.FC<{ f: number; x: number; base: number; pp: number; bw: number; pills: Pill[]; hideVals?: number }> = ({ f, x, base, pp, bw, pills, hideVals = 0 }) => (
  <>
    {pills.map((p, j) => {
      const t = ease(f, p.at, 20), hh = p.v * pp * t, px = x + j * (bw + 26);
      return (
        <React.Fragment key={j}>
          <div style={{ position: "absolute", left: px, top: base - hh, width: bw, height: hh, borderRadius: `${bw / 2}px ${bw / 2}px 0 0`,
            background: `linear-gradient(180deg, ${p.col}, ${p.col}d0 35%, ${p.col}40 85%, ${p.col}10)` }} />
          <div style={{ position: "absolute", left: px - 20, width: bw + 40, top: base - hh + 26, textAlign: "center", opacity: t * (1 - hideVals) }}><Big size={bw > 200 ? 66 : 50}>{p.show ?? pct(p.v)}</Big></div>
          <div style={{ position: "absolute", left: px - 40, width: bw + 80, top: base + 14, textAlign: "center", opacity: k(f, p.at, 8) }}><Big size={34} col={p.col}>{p.label}</Big></div>
        </React.Fragment>
      );
    })}
  </>
);
const Gap: React.FC<{ x: number; y: number; o: number; text: string; col?: string }> = ({ x, y, o, text, col = JX.ink }) => (
  <div style={{ position: "absolute", left: x - 150, width: 300, top: y, textAlign: "center", opacity: o, transform: `scale(${0.85 + 0.15 * o})` }}>
    <span style={{ background: col, color: JX.dark, fontFamily: OSW, fontWeight: 700, fontSize: 46, padding: "4px 24px", borderRadius: 34 }}>{text}</span>
  </div>
);

/* [m56] Data: analysis/draft6/momentum_g2g.json: after a win 55.5 vs 54.0 expected; after a stomp (<27 min) 63.2 vs 59.5. */
const CM = voClock(["m56"]);
export const LM56_DUR = CM.dur + 24;
export const AfterWin: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CM;
  const head = k(f, 0, 10);
  const BZ = 860, PP = 8.2, BW = 190;
  const G = [
    { t: "AFTER WINNING THE LAST GAME", x: 420, pills: [{ label: "EXPECTED", v: 54.0, col: JX.grey, at: wa(0, "won") }, { label: "WON", v: 55.5, col: UP, at: wa(0, "more") }], gap: "+1.5%", gapAt: wa(0, "more") + 10 },
    { t: "AFTER A STOMP, UNDER 27 MIN", x: 1090, pills: [{ label: "EXPECTED", v: 59.5, col: JX.grey, at: wa(0, "stomped") }, { label: "WON", v: 63.2, col: UP, at: wa(0, "four") - 6 }], gap: "+3.7%", gapAt: wa(0, "four") + 4 },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="DOES WINNING CARRY OVER?" sub="HOW OFTEN TEAMS WON THE NEXT GAME" o={head} x={110} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {[0, 20, 40, 60].map((v) => <g key={v}><line x1={330} x2={1600} y1={BZ - v * PP} y2={BZ - v * PP} stroke="#fff" strokeOpacity={v ? 0.07 : 0.5} strokeWidth={2} />
          <text x={310} y={BZ - v * PP + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v}%</text></g>)}
      </svg>
      {G.map((g, i) => (
        <React.Fragment key={i}>
          <PillPair f={f} x={g.x} base={BZ} pp={PP} bw={BW} pills={g.pills} />
          <div style={{ position: "absolute", left: g.x - 60, width: 2 * BW + 26 + 120, top: BZ + 70, textAlign: "center", opacity: k(f, g.pills[0].at, 8) }}><Tiny col={JX.ink} size={22}>{g.t}</Tiny></div>
          <Gap x={g.x + BW + 13} y={BZ - g.pills[1].v * PP - 90} o={k(f, g.gapAt, 10)} text={g.gap} col={UP} />
        </React.Fragment>
      ))}
      <Subs show={sub} ids={["m56"]} texts={CM.texts} clock={CM} />
    </AbsoluteFill>
  );
};

/* [45]-[46] Data: analysis/lastpick/results.json: comfort 50.5%, first time 42.4% (+8.1%); with Elo taking out team
 * strength the gap is +2.3% (comfort -2.6, first time -4.8 vs expected). No bubbles (ay n33), % never "points" (n34). */
const CPK = voClock7(["45", "46"]); // draft 7: [46] is 11.01 s
export const L45_46_DUR6 = CPK.dur + 24;
export const PickBars: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CPK;
  const head = k(f, 0, 10);
  const BZ = 880, PP = 11, BW = 300, X = 620;
  const adj = ease(f, wa(1, "elo"), 24);
  const firstV = 42.4 + (48.2 - 42.4) * adj;
  const g8 = k(f, wa(0, "eight"), 10) * (1 - k(f, wa(1, "elo"), 8));
  const g2 = k(f, wa(1, "two"), 10);
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="COMFORT PICK OR FIRST TIME?" sub={adj < 0.5 ? "HOW OFTEN THE LAST PICK WON" : "ONCE TEAM STRENGTH IS TAKEN OUT"} o={head} x={110} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {[0, 20, 40, 60].map((v) => <g key={v} opacity={v === 0 ? 1 : 1 - adj}><line x1={480} x2={1440} y1={BZ - v * PP} y2={BZ - v * PP} stroke="#fff" strokeOpacity={v ? 0.07 : 0.5} strokeWidth={2} />
          <text x={460} y={BZ - v * PP + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v}%</text></g>)}
      </svg>
      <PillPair f={f} x={X} base={BZ} pp={PP} bw={BW} hideVals={adj}
        pills={[{ label: "COMFORT PICK", v: 50.5, col: COMFORT, at: wa(0, "comfort") }, { label: "FIRST TIME", v: firstV, col: FIRST, at: wa(0, "first"), show: pct(42.4) }]} />
      <Gap x={X + BW + 13} y={BZ - 50.5 * PP - 100} o={g8} text="+8.1%" />
      <Gap x={X + BW + 13} y={BZ - 50.5 * PP - 100} o={g2} text="+2.3%" />
      <Subs show={sub} ids={["45", "46"]} texts={CPK.texts} clock={CPK} />
    </AbsoluteFill>
  );
};

/* [48] Data: analysis/lastpick/results.json, game 4 or 5 of a big series: comfort -1.3%, first time -1.9% vs Elo
 * expected (gap 0.6%). Ref: Jxmy pill bars hanging from zero (eatF7QHwga4 g08, upside down as in our 8f).
 * Two clearly different labelled colours (ay n36); "not zero, but tiny". */
const C48 = voClock(["48"]);
export const L48_DUR6 = C48.dur + 24;
export const BigGameComfort: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C48;
  const head = k(f, 0, 10);
  const ZY = 380, PP = 150, BW = 280, X = [640, 1000];
  const vals = [{ label: "COMFORT PICK", v: -1.3, col: COMFORT, at: wa(0, "four") }, { label: "FIRST TIME", v: -1.9, col: FIRST, at: wa(0, "four") + 8 }];
  const gap = k(f, wa(0, "under"), 10);
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="GAME 4 OR 5 OF A BIG SERIES" sub="WINS COMPARED WITH WHAT ELO EXPECTED" o={head} x={110} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {[0, -1, -2].map((v) => <g key={v}><line x1={500} x2={1440} y1={ZY - v * PP} y2={ZY - v * PP} stroke="#fff" strokeOpacity={v ? 0.07 : 0.55} strokeWidth={v ? 2 : 3} strokeDasharray={v ? undefined : "14 10"} />
          <text x={480} y={ZY - v * PP + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v ? `−${-v}%` : "0"}</text></g>)}
      </svg>
      <div style={{ position: "absolute", left: 1460, top: ZY - 40, opacity: head }}><Tiny col={JX.mute} size={18}>WHAT ELO<br />EXPECTED</Tiny></div>
      {vals.map((b, i) => {
        const t = ease(f, b.at, 20), hh = -b.v * PP * t;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: X[i], top: ZY, width: BW, height: hh, borderRadius: `0 0 ${BW / 2}px ${BW / 2}px`, background: `linear-gradient(0deg, ${b.col}, ${b.col}d0 35%, ${b.col}40 90%)` }} />
            <div style={{ position: "absolute", left: X[i], width: BW, top: ZY + hh - 110, textAlign: "center", opacity: t }}><Big size={64}>−{Math.abs(b.v).toFixed(1)}%</Big></div>
            <div style={{ position: "absolute", left: X[i] - 40, width: BW + 80, top: ZY - 64, textAlign: "center", opacity: k(f, b.at, 8) }}><Big size={38} col={b.col}>{b.label}</Big></div>
          </React.Fragment>
        );
      })}
      <Gap x={(X[0] + X[1] + BW) / 2} y={ZY + 2.2 * PP + 60} o={gap} text="GAP: 0.6%" />
      <Subs show={sub} ids={["48"]} texts={C48.texts} clock={C48} />
    </AbsoluteFill>
  );
};

/* ================================================= [V1]-[V3b] ranking =================================================
 * Ref: Jxmy ranked bars, "We Are Witnessing The Worst Pro Sports Team" (4lbvnNVGd-I) g08 gold bars build and
 * eatF7QHwga4 g04 (a bar per row, the current one lit). ay's six labels (draft-5 note 1). */
const CVR = voClock(["V1", "V2", "V3", "V3b"]);
export const LV_DUR6 = CVR.dur + 24;
const RANK6 = ["EXPECTED TO LOSE ANYWAY", "PRESSURE", "EXPECTATIONS", "PEAKING AT THE RIGHT TIME", "MOMENTUM", "THE PICK"];
const RLEN = [1, 0.78, 0.58, 0.5, 0.3, 0.26];
export const Ranking6: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CVR;
  const head = k(f, 0, 10);
  const cue = [wa(0, "biggest"), wa(1, "second"), wa(2, "third"), wa(2, "fourth"), wa(3, "bottom"), wa(3, "champion")];
  const litGroup = [[0], [1], [2], [3], [4, 5], [4, 5]];
  const curIdx = cue.reduce((acc, c, i) => (f >= c ? i : acc), -1);
  const RY = 220, RH = 128, X0 = 330, W = 1360;
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="WHY PROS 'CHOKE', RANKED" sub="BIGGEST REASON AT THE TOP" o={head} x={110} />
      {RANK6.map((r, i) => {
        const o = ease(f, cue[i], 16);
        const lit = curIdx >= 0 && litGroup[curIdx].includes(i) ? 1 : 0;
        const y = RY + i * RH;
        return (
          <React.Fragment key={r}>
            <div style={{ position: "absolute", left: 160, top: y + 8, width: 130, textAlign: "center", opacity: o }}><Big size={86} col={lit ? JX.gold : JX.mute}>{i + 1}</Big></div>
            <div style={{ position: "absolute", left: X0, top: y + 10, width: W * RLEN[i] * o, height: RH - 26, borderRadius: (RH - 26) / 2,
              background: lit ? `linear-gradient(90deg, ${JX.gold}50, ${JX.gold})` : `linear-gradient(90deg, ${JX.grey}25, ${JX.grey}70)` }} />
            <div style={{ position: "absolute", left: X0 + 36, top: y + 26, opacity: o, whiteSpace: "nowrap" }}><Big size={58} col={JX.ink} style={{ textShadow: "0 2px 6px rgba(0,0,0,0.55)" }}>{r}</Big></div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["V1", "V2", "V3", "V3b"]} texts={CVR.texts} clock={CVR} />
    </AbsoluteFill>
  );
};

/* ================================================= [2] two Chovys =================================================
 * ay draft-5 note 9: two DIFFERENT real photos, like two different people. Ref: Jxmy head-to-head board, "The Greatest
 * MVP Race of Our Time" (GPH4nK5sQ-8) g01 (two players side by side, a big number under each).
 * Left: Chovy in the Worlds 2026 knockout trailer (lol-second-goat/footage/27_chovy_alone_in_arena.mp4 0:00.2), a
 * stand-in until a frame of the Sept 2026 KT series is downloaded on ay's PC. Right: Chovy at his desk in the final,
 * the player cam straight after his Syndra lock-in (F26 G1 draft, F26_110 1:57 = broadcast 3:47).
 * Right photo: F26_1075 at 388 s (broadcast ~24:20), the in-game player cam labelled CHOVY.
 * Numbers: 10.6 CS/min vs KT (LCK playoffs, Sept 2026), 7.7 in the final (script [2]). */
const C2 = voClock(["2"]);
export const L2_DUR = C2.dur + 24;
export const TwoChovys: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C2;
  const P = [
    { img: "chovy_kt_walkout.jpg", pos: "50% 50%", w: 780, at: wa(0, "chovy"), num: "10.6", numAt: wa(0, "ten"), tag: "VS KT IN THE LCK PLAYOFFS", col: UP },
    { img: "chovy_final_cam.jpg", pos: "50% 50%", w: 381, at: wa(0, "biggest"), num: "7.7", numAt: wa(0, "seven"), tag: "THE WORLDS FINAL", col: DOWN },
  ];
  const PW = 780, PH = 560, X = [150, 990], TOP = 110;
  return (
    <AbsoluteFill>
      <Concrete />
      {P.map((p, i) => {
        const o = ease(f, p.at - 4, 14), n = k(f, p.numAt, 10);
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: X[i] + (PW - p.w) / 2, top: TOP, width: p.w, height: PH, borderRadius: 18, overflow: "hidden", opacity: o,
              transform: `translateY(${(1 - o) * 30}px)`, border: `6px solid ${n > 0.5 ? p.col : JX.box}`, boxSizing: "border-box" }}>
              <Img src={staticFile(`cards/${p.img}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: p.pos }} />
            </div>
            <div style={{ position: "absolute", left: X[i], width: PW, top: TOP + PH + 30, textAlign: "center", opacity: n, transform: `scale(${0.9 + 0.1 * n})` }}>
              <Big size={150} col={p.col}>{p.num}<span style={{ fontSize: 60, color: JX.ink, marginLeft: 16 }}>CS/MIN</span></Big>
              <Tiny col={JX.mute} size={22} style={{ marginTop: 10 }}>{p.tag}</Tiny>
            </div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["2"]} texts={C2.texts} clock={C2} />
    </AbsoluteFill>
  );
};

/* ================================ [35]-[40] Los Ratones in the LEC, draft 9.7 (ay 9.6 notes N41/N42) ================================
 * Same graph and reference as RatonesStrip (Jxmy 4lbvnNVGd-I g05: one bar per game, wins up, losses down), which ay asked to
 * stay on the whole time: "show the first 4 losses, then the next games properly; Vitality left for when it's mentioned";
 * the 14:39 / 14:47 graphics are gone and this graph "switches to win rate / model chance per game".
 * Clock: 35, 37, 38r, 39, 40 (9.7 lines). Games land in order: the 4 losses on "four", the next 6 (W W W W L W) one by one
 * from "five"; on "gold" (37) the bars re-grow to the gold lead at 15 and "BEHIND AT 15 IN 10 OF 11" shows; on "chance"
 * (38r) they re-grow to the model's win chance at 15 (0-100%, a dashed 50% line = favourite), all ten under it; ≈2 / 5 /
 * 1 IN 30 on their words; Vitality's bar only grows on "Vitality" (39), to 88%, above the line; 9TH on "missed" (40).
 * Data: c17_los_ratones_games_at_15.csv (p15), FACTS-LOG gold at 15, Leaguepedia results LLLLWWWWLWL. */
const CR97 = voClock9(["35", "37", "38r", "39", "40"]);
export const L35_40_DUR97 = CR97.dur + 24;
export const RatonesRun97: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const sw = (i: number, t: string, n?: number) => { try { return CR97.wa(i, t, n); } catch { return 99999; } };
  const head = k(f, 0, 10);
  const t4 = sw(0, "four"), t5 = sw(0, "five"), tVit = sw(3, "vitality");
  const land = RG.map((_, i) => i < 4 ? t4 + i * 5 : i < 10 ? t5 + (i - 4) * 5 : tVit);
  const gold = ease(f, sw(1, "gold"), 18), tenOf = interpolate(f, [sw(1, "ten"), sw(1, "ten") + 8, CR97.starts[2] - 4, CR97.starts[2] + 4], [0, 1, 1, 0], clamp);
  const every = interpolate(f, [sw(1, "every"), sw(1, "every") + 8, CR97.starts[2] - 4, CR97.starts[2] + 4], [0, 1, 1, 0], clamp);
  const wc = ease(f, sw(2, "chance"), 20), fav = k(f, sw(2, "single"), 10);
  const exp = interpolate(f, [sw(2, "two"), sw(2, "two") + 10, CR97.starts[3], CR97.starts[3] + 8], [0, 1, 1, 0], clamp);
  const act = interpolate(f, [sw(2, "five", 2), sw(2, "five", 2) + 10, CR97.starts[3], CR97.starts[3] + 8], [0, 1, 1, 0], clamp);
  const one30 = interpolate(f, [sw(2, "thirty"), sw(2, "thirty") + 10, CR97.starts[3], CR97.starts[3] + 8], [0, 1, 1, 0], clamp);
  const eighty = k(f, sw(3, "eighty"), 10), lostV = k(f, sw(4, "lost"), 10), ninth = k(f, sw(4, "missed"), 10);
  const PPW = 3.6; // px per % of win chance
  let w = 0, l = 0;
  RG.forEach((r, i) => { if (f >= land[i] + 6) { if (i === 10) { if (f >= sw(4, "lost")) l++; } else if (r.w) w++; else l++; } });
  return (
    <AbsoluteFill>
      <Concrete />
      <Logo src="Los_Ratones.png" x={170} y={130} s={120} o={head} invert />
      <div style={{ position: "absolute", left: 250, top: 92, opacity: head }}><Big size={60}>LOS RATONES IN THE LEC</Big></div>
      <div style={{ position: "absolute", right: 130, top: 70, textAlign: "right", opacity: head }}>
        <Big size={110}>{w} - {l}</Big><Tiny col={JX.mute} size={18}>WINS · LOSSES</Tiny>
      </div>
      <div style={{ position: "absolute", left: 640, top: 210, display: "flex", gap: 60, alignItems: "flex-end" }}>
        <div style={{ textAlign: "center", opacity: exp }}><Big size={90} col={JX.grey}>≈ 2</Big><Tiny col={JX.mute} size={18}>THE MODEL EXPECTED</Tiny></div>
        <div style={{ textAlign: "center", opacity: act }}><Big size={90} col={UP}>5</Big><Tiny col={JX.mute} size={18}>LOS RATONES WON</Tiny></div>
        <div style={{ textAlign: "center", opacity: one30 }}><Big size={90} col={JX.ink}>1 IN 30</Big><Tiny col={JX.mute} size={18}>HOW OFTEN THAT HAPPENS</Tiny></div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={RX0 - 40} x2={RX0 + 11 * RSL} y1={RZY} y2={RZY} stroke="#fff" strokeOpacity={0.6 * head} strokeWidth={3} />
        {[3000, 2000, 1000, -1000, -2000, -3000].map((v) => (
          <g key={v} opacity={gold * (1 - wc) * 0.9}>
            <line x1={RX0 - 40} x2={RX0 + 11 * RSL} y1={RZY - v * RPPG} y2={RZY - v * RPPG} stroke="#fff" strokeOpacity={0.07} strokeWidth={2} />
            <text x={RX0 - 54} y={RZY - v * RPPG + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={18} fill={JX.mute}>{v > 0 ? `+${v / 1000}K` : `−${-v / 1000}K`}</text>
          </g>))}
        <g opacity={wc}>
          <line x1={RX0 - 40} x2={RX0 + 11 * RSL} y1={RZY - 50 * PPW} y2={RZY - 50 * PPW} stroke="#fff" strokeOpacity={0.75} strokeWidth={3} strokeDasharray="14 10" />
          <text x={RX0 - 54} y={RZY - 50 * PPW + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.ink}>50%</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: 70, top: RZY - 14, opacity: head * (1 - gold) }}><Tiny col={JX.mute} size={18}>WON ↑<br />LOST ↓</Tiny></div>
      <div style={{ position: "absolute", left: 40, top: 330, width: 200, textAlign: "right", opacity: gold * (1 - wc) }}><Tiny col={JX.ink} size={20}>GOLD AHEAD<br />AT 15 MIN</Tiny></div>
      <div style={{ position: "absolute", left: 30, top: RZY - 50 * PPW - 70, width: 210, textAlign: "right", opacity: wc }}><Tiny col={JX.ink} size={20}>CHANCE TO WIN<br />AT 15 MIN</Tiny></div>
      <div style={{ position: "absolute", left: RX0 + 10 * RSL - 350, top: RZY - 50 * PPW - 46, width: 330, textAlign: "right", opacity: wc }}><Tiny col={JX.ink} size={20}>ABOVE = FAVOURITE</Tiny></div>
      {/* QA T4 (9.7): the first ten opponents show dim on "LEC", each lights up when its result lands */}
      {RG.map((r, i) => (i < 10 && r.logo && ease(f, land[i], 12) <= 0) ? <Logo key={"pre" + i} src={r.logo} x={RX0 + i * RSL + RBW / 2} y={880} s={70} o={0.6 * k(f, sw(0, "lec") + i * 3, 8)} invert={r.inv} /> : null)}
      {RG.map((r, i) => {
        const t = ease(f, land[i], 12);
        if (t <= 0) return null;
        const last = i === 10;
        const fixed = (r.w ? RFIX : -RFIX) * t;
        const gh = r.gd * RPPG, ch = WINP[i] * PPW;
        const hv0 = fixed + (gh - fixed) * (last ? 1 : gold);
        const hv = last ? (wc > 0 ? ch * t : gh * t) : hv0 + (ch - hv0) * wc;
        const col = last ? (lostV > 0.5 ? DOWN : JX.grey) : r.w ? UP : DOWN;
        const x = RX0 + i * RSL;
        const top = hv >= 0 ? RZY - hv : RZY, hh = Math.abs(hv);
        const lit = r.w ? every : 0;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: x, top, width: RBW, height: hh, opacity: t,
              borderRadius: hv >= 0 ? `${RBW / 2}px ${RBW / 2}px 0 0` : `0 0 ${RBW / 2}px ${RBW / 2}px`,
              background: `linear-gradient(${hv >= 0 ? 180 : 0}deg, ${col}, ${col}c8 45%, ${col}50)`,
              outline: lit > 0.05 || (last && eighty > 0.05) ? `${5 * Math.max(lit, last ? eighty : 0)}px solid ${JX.ink}` : undefined, outlineOffset: 3 }} />
            {(!last || lostV > 0.5) && wc < 0.5 && (() => {
              const inside = hh >= 64, ly = hv >= 0 ? (inside ? RZY - hh + 10 : RZY - hh - 52) : (inside ? RZY + hh - 54 : RZY + hh + 8);
              return <div style={{ position: "absolute", left: x, width: RBW, top: ly, textAlign: "center", opacity: t }}>
                <Big size={44} col={inside ? "#101114" : col}>{r.w ? "W" : "L"}</Big></div>;
            })()}
            {wc >= 0.5 && <div style={{ position: "absolute", left: x - 20, width: RBW + 40, top: RZY - hh - 50, textAlign: "center", opacity: t }}>
              <Big size={38} col={last ? UP : JX.ink}>{WINP[i]}%</Big></div>}
            {r.tag && <div style={{ position: "absolute", left: x - 20, width: RBW + 40, top: 918, textAlign: "center", opacity: t }}><Tiny col={JX.mute} size={16}>{r.tag}</Tiny></div>}
            {r.logo ? <Logo src={r.logo} x={x + RBW / 2} y={880} s={70} o={i < 10 ? Math.max(t, 0.6 * k(f, sw(0, "lec") + i * 3, 8)) : t} invert={r.inv} /> :
              <div style={{ position: "absolute", left: x - 20, width: RBW + 40, top: 866, textAlign: "center", opacity: t }}><Tiny col={JX.mute} size={20}>{r.opp}</Tiny></div>}
          </React.Fragment>
        );
      })}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 960, textAlign: "center", opacity: tenOf }}>
        <span style={{ background: DOWN, color: "#fff", fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 1.5, padding: "6px 30px", borderRadius: 40 }}>BEHIND AT 15 IN 10 OF 11</span>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 960, textAlign: "center", opacity: fav * (1 - k(f, CR97.starts[3], 8)) }}>
        <span style={{ background: JX.dark, border: `3px solid ${JX.ink}`, color: JX.ink, fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 1.5, padding: "6px 30px", borderRadius: 40 }}>NOT THE FAVOURITE IN ANY OF THE 10</span>
      </div>
      <div style={{ position: "absolute", left: 860, top: 210, opacity: ninth }}><Big size={120} col={DOWN}>9TH</Big><Tiny col={JX.mute} size={18}>MISSED PLAYOFFS</Tiny></div>
      <Subs show={sub} ids={["35", "37", "38r", "39", "40"]} texts={CR97.texts} clock={CR97} />
    </AbsoluteFill>
  );
};
