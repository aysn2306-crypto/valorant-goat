// Draft 10 graphics (9 Dec night, ay 14:51 notes AA1-AA16 + SCRIPT-NEW-9DEC.md). Every graphic copies a pro frame opened
// while building (video-research/jxmy-graphs/videos/...), picked by data shape; rows in quality-bar/REF-REGISTRY.csv.
//  P1n  WinLine      NKrTSqZXOI8 g09 line + italic dotted-arrow annotations   data models-v3/c38-final-curves (A3 method)
//  P2n  WpaBars      Rlyp8PLqFS0 g07 diverging bars, face at each bar end       audit-9dec A3 (Chovy -2.0 -2.9 -10.1 -24.7, normal +6.2)
//  PR2  Board        GPH4nK5sQ-8 g01 two-player box score board, ticks           models-v3/c36-lane-pressure-final
//  PS/SF Positions   eatF7QHwga4 g06 grouped pills, face on each pill top        audit-9dec a6/a7 + c36 semi rows
//  8c0k EloBars      eatF7QHwga4 g08 tall pill bars with logos + side panel      models-v2 Elo (K 28): BLG 1755.6, KOI 1597.6, e 0.287
//  PSY  Study        LAB-29 paper card layout (E-F0qcmdWRA x02) + GPH4nK5sQ-8 g06 dot on a scale   overnight-9dec/STAT-CHECK.md (-0.6, -2.7 to +1.4, n 1,815)
//  R3n  Regions      Rlyp8PLqFS0 g07 diverging bars (flags in the face slot)     audit-9dec/a4_regions_oos.json
//  R5n  T1Bars       eatF7QHwga4 g08 pill bars with logos                        a4 (T1 +20.3, other LCK +1.2, Gen.G -4.5)
//  RT   RestBars     eatF7QHwga4 g06 pills + 95% whiskers                        models-v3/c37-rest-before-worlds/p7_rest.json
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER } from "./jx";
import { Concrete, Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";
import CURVE from "../data/g10_g4curve.json";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const safe = (c: ReturnType<typeof voClock9>) => (i: number, t: string, n = 1) => { try { return c.wa(i, t, n); } catch { return 99999; } };
const sg = (v: number, d = 1) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(d)}`;
const ITAL: React.CSSProperties = { fontFamily: INTER, fontWeight: 800, fontStyle: "italic", letterSpacing: 1, color: JX.ink };
const GREEN = "#2F6B3A", RED = "#8E2430", BLGC = "#3FA9E0", GENC = "#B8955A";

const Face: React.FC<{ x: number; y: number; r: number; src: string; col: string; o?: number }> = ({ x, y, r, src, col, o = 1 }) => (
  <div style={{ position: "absolute", left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: "50%", overflow: "hidden", border: `3px solid ${col}`, boxSizing: "border-box", opacity: o, background: "#22262A" }}>
    <Img src={staticFile(`players/${src}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 22%" }} /></div>
);
const Logo: React.FC<{ x: number; y: number; s: number; src: string; o?: number }> = ({ x, y, s, src, o = 1 }) => (
  <Img src={staticFile(`logos/${src}`)} style={{ position: "absolute", left: x - s / 2, top: y - s / 2, width: s, height: s, objectFit: "contain", opacity: o }} />
);

/* ============================== P1n: the whole-game model, explained on game 4 ============================== */
const C1 = voClock9(["P1n"]);
export const G10_P1_DUR = C1.dur + 15;
type Pt = { t: number; p: number; ch: number; kn: number };
const PTS: Pt[] = [{ t: 0, p: 50, ch: 0, kn: 0 }, ...(CURVE.points as Pt[]), { t: 42.97, p: 0, ch: -24.69, kn: 20.38 }];
export const WinLine: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C1);
  const tGold = w(0, "gold"), tWhole = w(0, "whole"), tUp = w(0, "up"), tSplit = w(0, "splits"), tShare = w(0, "shares");
  const L = 190, R = 1480, T = 250, B = 880, TMAX = 45;
  const X = (t: number) => L + (t / TMAX) * (R - L), Y = (p: number) => B - (p / 100) * (B - T);
  const head = eo(f, 0, 10);
  // the line: to 15 min on "Gold", on to the end on "whole"
  const tNow = interpolate(f, [6, 6 + 36], [0, 15], clamp) + interpolate(f, [tWhole, tWhole + 75], [0, 42.97 - 15], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const vis = PTS.filter((p) => p.t <= tNow);
  const nxt = PTS.find((p) => p.t > tNow);
  const last = vis[vis.length - 1];
  const tip = nxt && last ? { t: tNow, p: last.p + ((nxt.p - last.p) * (tNow - last.t)) / (nxt.t - last.t) } : last;
  const d = [...vis, ...(tip && tip !== last ? [tip] : [])].map((p, i) => `${i ? "L" : "M"} ${X(p.t).toFixed(1)} ${Y(p.p).toFixed(1)}`).join(" ");
  const g15 = eo(f, tGold, 10) * (1 - 0.6 * eo(f, tUp, 10));
  // jumps tagged on "splits": the player with the biggest share of that minute's change (A3 credit)
  const TAGS = [
    { t: 12.0, who: "VIPER", v: -11.3, dx: -150, dy: -120 },
    { t: 18.0, who: "CHOVY", v: -10.2, dx: 60, dy: -150 },
    { t: 20.01, who: "KNIGHT", v: +6.2, dx: -170, dy: 120 },
    { t: 27.01, who: "RULER", v: -8.4, dx: 120, dy: -110 },
  ];
  const at = (t: number) => PTS.reduce((a, p) => (Math.abs(p.t - t) < Math.abs(a.t - t) ? p : a), PTS[0]);
  const cnt = interpolate(f, [Math.min(tShare, tSplit + 20), Math.min(tShare, tSplit + 20) + 40], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill style={{ background: "#0B0B0C" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 48, textAlign: "center", ...ITAL, fontSize: 60, opacity: head }}>GEN.G'S CHANCE OF WINNING, FINAL GAME 4</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g opacity={head}>
          <line x1={L} y1={B} x2={R} y2={B} stroke="rgba(255,255,255,0.7)" strokeWidth={2} />
          <line x1={L} y1={T} x2={L} y2={B} stroke="rgba(255,255,255,0.7)" strokeWidth={2} />
          <line x1={L} y1={Y(50)} x2={R} y2={Y(50)} stroke="rgba(255,255,255,0.18)" strokeWidth={2} strokeDasharray="6 8" />
          {[0, 25, 50, 75, 100].map((p) => <text key={p} x={L - 18} y={Y(p) + 9} textAnchor="end" fill="#BDBDBD" fontFamily={INTER} fontSize={24} fontWeight={600}>{p}%</text>)}
          {[0, 5, 10, 15, 20, 25, 30, 35, 40].map((t) => <text key={t} x={X(t)} y={B + 40} textAnchor="middle" fill="#BDBDBD" fontFamily={INTER} fontSize={24} fontWeight={600}>{t}</text>)}
          <text x={(L + R) / 2} y={B + 88} textAnchor="middle" fill="#E6E6E6" fontFamily={INTER} fontSize={26} fontWeight={600} letterSpacing={3}>GAME MINUTE</text>
        </g>
        <g opacity={g15}>
          <line x1={X(15)} y1={T - 10} x2={X(15)} y2={B} stroke={JX.gold} strokeWidth={3} strokeDasharray="10 8" />
        </g>
        <path d={d} fill="none" stroke="#F2F2EE" strokeWidth={4} strokeLinejoin="round" />
        {TAGS.map((g, i) => {
          const o = eo(f, tSplit + i * 9, 8); const pt = at(g.t);
          const x0 = X(pt.t), y0 = Y(pt.p), x1 = x0 + g.dx, y1 = y0 + g.dy;
          return (
            <g key={i} opacity={o}>
              <circle cx={x0} cy={y0} r={9} fill={g.v < 0 ? "#E0524A" : "#3BD16F"} />
              <line x1={x1} y1={y1 + (g.dy < 0 ? 18 : -40)} x2={x0 + (g.dx > 0 ? 8 : -8)} y2={y0 + (g.dy < 0 ? -12 : 12)} stroke="#E6E6E6" strokeWidth={2.5} strokeDasharray="5 6" />
            </g>);
        })}
      </svg>
      <div style={{ position: "absolute", left: X(15) - 160, width: 320, top: T - 62, textAlign: "center", ...ITAL, fontSize: 24, color: JX.gold, opacity: g15 }}>GOLD AT 15 STOPS HERE</div>
      <div style={{ position: "absolute", left: X(41.9) - 230, width: 200, top: Y(70) - 70, textAlign: "right", ...ITAL, fontSize: 22, color: BLGC, opacity: eo(f, tWhole + 72, 8) }}>BLG BARON 41:53</div>
      <div style={{ position: "absolute", left: X(42.97) - 120, width: 160, top: Y(0) - 52, textAlign: "center", ...ITAL, fontSize: 24, color: BLGC, opacity: eo(f, tWhole + 75, 8) }}>BLG WIN</div>
      {TAGS.map((g, i) => {
        const o = eo(f, tSplit + i * 9, 8); const pt = at(g.t);
        const x1 = X(pt.t) + g.dx, y1 = Y(pt.p) + g.dy;
        return (
          <div key={i} style={{ position: "absolute", left: x1 - 130, width: 260, top: y1 - (g.dy < 0 ? 40 : 30), textAlign: "center", opacity: o }}>
            <span style={{ ...ITAL, fontSize: 30 }}>{g.who} </span><span style={{ ...ITAL, fontSize: 30, color: g.v < 0 ? "#E0524A" : "#3BD16F" }}>{sg(g.v)}%</span>
          </div>);
      })}
      {/* whole-game totals, like a box score of win shares */}
      <div style={{ position: "absolute", left: 1540, top: 330, width: 330, opacity: eo(f, Math.min(tShare, tSplit + 20), 10) }}>
        <div style={{ ...ITAL, fontSize: 24, color: JX.mute, marginBottom: 18, textAlign: "center" }}>WHOLE GAME</div>
        {[{ n: "CHOVY", src: "chovy.png", v: -24.69 * (cnt > 0.97 ? 1 : cnt), col: GENC }, { n: "KNIGHT", src: "knight.png", v: 20.38 * (cnt > 0.97 ? 1 : cnt), col: BLGC }].map((r, i) => (
          <div key={i} style={{ position: "relative", height: 170, marginBottom: 20, background: "rgba(255,255,255,0.05)" }}>
            <Face x={70} y={85} r={52} src={r.src} col={r.col} />
            <div style={{ position: "absolute", left: 140, top: 30, ...ITAL, fontSize: 28 }}>{r.n}</div>
            <div style={{ position: "absolute", left: 140, top: 68, fontFamily: OSW, fontWeight: 700, fontSize: 56, color: r.v < 0 ? "#E0524A" : "#3BD16F", fontVariantNumeric: "tabular-nums" }}>{sg(r.v)}%</div>
          </div>))}
        <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: 20, color: JX.mute, textAlign: "center" }}>WIN CHANCE ADDED</div>
      </div>
      <Subs show={sub} ids={["P1n"]} texts={C1.texts} clock={C1} />
    </AbsoluteFill>
  );
};

/* ============================== P2n: Chovy's normal vs the four games of the final ============================== */
const C2 = voClock9(["P2n"]);
export const G10_P2_DUR = C2.dur + 15;
export const WpaBars: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C2);
  const tNorm = Math.min(w(0, "normally"), 12), tFin = w(0, "final"), tTen = w(0, "nine"), tFour = w(0, "four");
  const head = eo(f, 0, 10);
  const MIN = -26, MAX = 10, L = 300, R = 1640;
  const X = (v: number) => L + ((v - MIN) / (MAX - MIN)) * (R - L);
  const ROWS = [
    { n: "NORMAL, AT INTERNATIONALS", v: 6.2, t: tNorm, sub: "118 GAMES" },
    { n: "FINAL, GAME 1", v: -1.99, t: tFin }, { n: "FINAL, GAME 2", v: -2.93, t: tFin + 8 },
    { n: "FINAL, GAME 3", v: -10.06, t: tFin + 16 }, { n: "FINAL, GAME 4", v: -24.69, t: tFin + 24 },
  ];
  const Y0 = 330, H = 64, GAP = 52;
  const g4 = eo(f, tFour, 10);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="CHOVY: WIN CHANCE ADDED PER GAME" sub="WHOLE GAME, WORLDS 2021 TO 2026 AND MSI, IN POINTS" o={head} cx={960} y={34} />
      {Array.from({ length: (MAX - MIN) / 2 + 1 }, (_, i) => MIN + i * 2).map((v) => (
        <React.Fragment key={v}>
          <div style={{ position: "absolute", left: X(v) - 40, width: 80, top: 262, textAlign: "center", fontFamily: INTER, fontWeight: 600, fontSize: 20, color: v === 0 ? JX.ink : JX.mute, opacity: head }}>{v === 0 ? "0" : sg(v, 0)}</div>
          <div style={{ position: "absolute", left: X(v), top: 300, width: 1, height: 600, background: v === 0 ? "rgba(255,255,255,0.8)" : "rgba(255,255,255,0.06)", opacity: head }} />
        </React.Fragment>))}
      {ROWS.map((r, i) => {
        const g = io(f, r.t, 16), o = eo(f, r.t, 6);
        const y = Y0 + i * (H + GAP) + (i > 0 ? 30 : 0);
        const x0 = X(0), x1 = X(r.v * g);
        const lit = i === 4 ? 1 : 1 - 0.55 * g4;
        return (
          <div key={i} style={{ opacity: o * lit }}>
            <div style={{ position: "absolute", left: Math.min(x0, x1), width: Math.abs(x1 - x0), top: y, height: H, background: r.v < 0 ? RED : GREEN }} />
            <div style={{ position: "absolute", left: r.v < 0 ? x0 + 16 : x0 - 616, width: 600, top: y + 16, textAlign: r.v < 0 ? "left" : "right", fontFamily: INTER, fontWeight: 800, fontSize: 26, letterSpacing: 1, color: JX.ink }}>{r.n}</div>
            <div style={{ position: "absolute", left: r.v < 0 ? x1 - 150 : x1 + 66, width: 140, top: y + 8, textAlign: r.v < 0 ? "right" : "left", fontFamily: OSW, fontWeight: 700, fontSize: 44, color: JX.ink, opacity: eo(f, r.t + 12, 6) }}>{sg(r.v)}%</div>
            <Face x={x1 + (r.v < 0 ? -2 : 2)} y={y - 10} r={30} src="chovy.png" col={r.v < 0 ? "#E0524A" : "#3BD16F"} o={eo(f, r.t + 10, 6)} />
          </div>);
      })}
      {/* the final's average */}
      <div style={{ opacity: eo(f, tTen, 10) * (1 - 0.55 * g4) }}>
        <div style={{ position: "absolute", left: X(-9.9) - 2, top: Y0 + H + GAP + 10, width: 4, height: 4 * (H + GAP) - 10, background: JX.gold }} />
        <div style={{ position: "absolute", left: X(-9.9) - 340, width: 320, top: Y0 + H + GAP + 40, textAlign: "right", fontFamily: OSW, fontWeight: 700, fontSize: 36, color: JX.gold }}>FINAL AVERAGE −9.9%</div>
      </div>
      <div style={{ position: "absolute", left: X(-24.69) - 10, top: Y0 + 4 * (H + GAP) + 30 + H + 16, fontFamily: OSW, fontWeight: 700, fontSize: 40, color: "#F05A50", opacity: back2(f, tFour + 4) }}>HIS WORST OF 118 INTERNATIONAL GAMES SINCE 2021</div>
      <Subs show={sub} ids={["P2n"]} texts={C2.texts} clock={C2} />
    </AbsoluteFill>
  );
};
const back2 = (f: number, a: number) => interpolate(f, [a, a + 10], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });

/* ============================== PR2: Chovy vs knight, the box score of the final ============================== */
const C3 = voClock9(["PR2"]);
export const G10_PR2_DUR = C3.dur + 15;
const Tick: React.FC<{ o: number }> = ({ o }) => (
  <div style={{ width: 40, height: 40, borderRadius: "50%", background: "#2BB34B", display: "inline-flex", alignItems: "center", justifyContent: "center", opacity: o, transform: `scale(${0.6 + 0.4 * o})` }}>
    <svg width={24} height={24}><path d="M 4 12 L 10 18 L 20 6" stroke="#fff" strokeWidth={4} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></div>
);
export const Board: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C3);
  const tDie = Math.min(w(0, "died"), 50), tSolo = w(0, "solo"), tPl = w(0, "plates"), tKp = w(0, "eighty"), tG4 = w(0, "four", 3), tGold = w(0, "twelve");
  const head = eo(f, 0, 10);
  const wipe = io(f, tG4 - 4, 14);
  type Row = { k: string; a: string; b: string; an?: string; bn?: string; tick?: "a" | "b"; t: number; red?: "a" };
  const A: Row[] = [
    { k: "DEATHS BEFORE 14", a: "1", b: "2", tick: "a", t: tDie },
    { k: "SOLO KILLS", a: "0", b: "0", t: tSolo },
    { k: "PLATES BEFORE 14", a: "4", b: "8", an: "1.0 A GAME", bn: "2.0 A GAME", tick: "b", t: tPl },
    { k: "KILL SHARE", a: "64%", b: "82%", an: "NORMAL 63%", bn: "NORMAL 71%", tick: "b", t: tKp },
  ];
  const B4: Row[] = [
    { k: "CS AT 14", a: "154", b: "151", tick: "a", t: tG4 + 10 },
    { k: "DEATHS BEFORE 15", a: "0", b: "0", t: tG4 + 18 },
    { k: "GOLD AT 15", a: "−1,209", b: "+1,209", tick: "b", t: tGold, red: "a" },
  ];
  const rows = (rs: Row[], o: number) => rs.map((r, i) => {
    const ro = eo(f, r.t, 8) * o;
    const y = 300 + i * 120;
    return (
      <div key={r.k} style={{ position: "absolute", left: 560, width: 800, top: y, height: 100, opacity: ro }}>
        <div style={{ position: "absolute", left: 0, width: 300, top: 18, textAlign: "right", display: "flex", justifyContent: "flex-end", alignItems: "center", gap: 14 }}>
          {r.tick === "a" && <Tick o={eo(f, r.t + 8, 6) * o} />}
          {r.an && <span style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 20, color: JX.mute }}>({r.an})</span>}
          <span style={{ fontFamily: INTER, fontWeight: 900, fontSize: 60, color: r.red === "a" ? "#F05A50" : JX.ink }}>{r.a}</span>
        </div>
        <div style={{ position: "absolute", left: 300, width: 200, top: 34, textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 26, letterSpacing: 1, color: "#DADADA", lineHeight: 1.1 }}>{r.k}</div>
        <div style={{ position: "absolute", left: 500, width: 300, top: 18, display: "flex", alignItems: "center", gap: 14 }}>
          <span style={{ fontFamily: INTER, fontWeight: 900, fontSize: 60, color: JX.ink }}>{r.b}</span>
          {r.bn && <span style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 20, color: JX.mute }}>({r.bn})</span>}
          {r.tick === "b" && <Tick o={eo(f, r.t + 8, 6) * o} />}
        </div>
      </div>);
  });
  return (
    <AbsoluteFill style={{ background: "#141414" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 80, height: 1080, background: GENC }} />
      <div style={{ position: "absolute", left: 1840, top: 0, width: 80, height: 1080, background: BLGC }} />
      <div style={{ position: "absolute", left: 80, top: 0, width: 470, height: 1080, background: "#1E1E1E" }} />
      <div style={{ position: "absolute", left: 1370, top: 0, width: 470, height: 1080, background: "#1E1E1E" }} />
      <Img src={staticFile("players/chovy.png")} style={{ position: "absolute", left: 30, top: 330, width: 750, height: 750, objectFit: "cover", opacity: head }} />
      <Img src={staticFile("players/knight.png")} style={{ position: "absolute", left: 1140, top: 330, width: 750, height: 750, objectFit: "cover", opacity: head }} />
      <div style={{ position: "absolute", left: 80, width: 470, top: 40, textAlign: "center", fontFamily: OSW, fontWeight: 600, fontSize: 40, letterSpacing: 2, color: JX.ink, opacity: head }}>CHOVY</div>
      <div style={{ position: "absolute", left: 1370, width: 470, top: 40, textAlign: "center", fontFamily: OSW, fontWeight: 600, fontSize: 40, letterSpacing: 2, color: JX.ink, opacity: head }}>KNIGHT</div>
      <div style={{ position: "absolute", left: 560, width: 800, top: 40, textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 64, letterSpacing: 2, color: JX.ink, opacity: head }}>
        <span style={{ opacity: 1 - wipe }}>THE WORLDS 2026 FINAL</span>
        <span style={{ position: "absolute", left: 0, width: 800, opacity: wipe }}>GAME 4</span>
      </div>
      <div style={{ position: "absolute", left: 660, width: 600, top: 128, height: 2, background: "rgba(255,255,255,0.5)", opacity: head }} />
      <div style={{ position: "absolute", left: 560, width: 800, top: 150, textAlign: "center", fontFamily: INTER, fontWeight: 600, fontSize: 22, letterSpacing: 2, color: JX.mute, opacity: head }}>
        <span style={{ opacity: 1 - wipe }}>ALL 4 GAMES, MID LANE</span><span style={{ position: "absolute", left: 0, width: 800, opacity: wipe }}>CHOVY'S AKALI VS KNIGHT'S TWISTED FATE</span></div>
      {rows(A, 1 - wipe)}
      {rows(B4, wipe)}
      <Subs show={sub} ids={["PR2"]} texts={C3.texts} clock={C3} />
    </AbsoluteFill>
  );
};

/* ============================== PS + SF: where Chovy was, normal vs the final (vs the semi) ============================== */
const C4 = voClock9(["PS", "SF"]);
export const G10_PS_DUR = C4.dur + 15;
export const Positions: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C4);
  const tRoam = Math.min(w(0, "roamed"), 12), tGrp = w(0, "grouped"), tSide = w(0, "side"), tCs = w(0, "cs"), tAllow = w(0, "allow"), tSemi = w(1, "semifinal"), tSwept = w(1, "swept");
  const head = eo(f, 0, 10);
  const BASE = 900, TOPY = 330;
  const G = [
    { k: "ROAMING IN LANE", s: "BEFORE 15 MIN", v: [16, 12, null], max: 50, u: "%", t: tRoam },
    { k: "GROUPED WITH TEAM", s: "AFTER 15 MIN", v: [34, 46, 46], max: 50, u: "%", t: tGrp },
    { k: "ON A SIDE WAVE", s: "AFTER 15 MIN", v: [39, 29, 31], max: 50, u: "%", t: tSide },
    { k: "CS A MINUTE", s: "AFTER 15 MIN", v: [8.7, 6.5, 6.6], max: 10, u: "", t: tCs },
  ];
  const COL = ["#8E97A3", "#C8443C", JX.gold], LAB = ["NORMAL", "FINAL", "SEMI"];
  const BW = 86, GW = 3 * BW + 2 * 20;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="WHERE CHOVY WAS ON THE MAP" sub="RIOT POSITION DATA, SHARE OF MINUTES, WORLDS AND MSI" o={head} cx={960} y={34} />
      {G.map((g, gi) => {
        const gx = 170 + gi * 420;
        return (
          <div key={gi} style={{ opacity: eo(f, g.t, 8) }}>
            <div style={{ position: "absolute", left: gx - 20, width: GW + 40, top: BASE + 18, textAlign: "center", fontFamily: OSW, fontWeight: 600, fontSize: 30, color: JX.ink, letterSpacing: 1 }}>{g.k}</div>
            <div style={{ position: "absolute", left: gx - 20, width: GW + 40, top: BASE + 60, textAlign: "center", fontFamily: INTER, fontWeight: 600, fontSize: 20, color: JX.mute, letterSpacing: 1 }}>{g.s}</div>
            {g.v.map((v, k) => {
              if (v === null) return null;
              const tk = k === 2 ? tSemi + gi * 3 : g.t + k * 8;
              const gr = io(f, tk, 16), h = (v / g.max) * (BASE - TOPY) * gr;
              const x = gx + k * (BW + 20);
              const dim = k === 2 || f < tSemi ? 1 : 1 - 0.3 * eo(f, tSemi, 10);
              return (
                <div key={k} style={{ opacity: eo(f, tk, 6) * dim }}>
                  <div style={{ position: "absolute", left: x, top: BASE - h, width: BW, height: h, borderRadius: `${BW / 2}px ${BW / 2}px 0 0`, background: `linear-gradient(180deg, ${COL[k]} 0%, rgba(20,20,22,0.9) 100%)` }} />
                  <div style={{ position: "absolute", left: x - 20, width: BW + 40, top: BASE - h + 46, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 36, color: "#fff" }}>{v}{g.u}</div>
                  <div style={{ position: "absolute", left: x - 20, width: BW + 40, top: BASE - h + 90, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 15, color: "#eee", letterSpacing: 1 }}>{LAB[k]}</div>
                  <Face x={x + BW / 2} y={BASE - h - 4} r={34} src="chovy.png" col={COL[k]} o={eo(f, tk + 10, 6)} />
                </div>);
            })}
            {gi === 3 && (() => {
              // ~40% of the drop is game state (audit a7 score effects); the rest is down to him
              const o = eo(f, tAllow, 10) * (f < tSemi ? 1 : 1 - eo(f, tSemi, 10));
              const x = gx + (BW + 20), hFin = (6.5 / 10) * (BASE - TOPY), hState = (0.9 / 10) * (BASE - TOPY), hNorm = (8.7 / 10) * (BASE - TOPY);
              return (
                <div style={{ opacity: o }}>
                  <div style={{ position: "absolute", left: x, top: BASE - hFin - hState, width: BW, height: hState, border: "2px dashed rgba(255,255,255,0.6)", boxSizing: "border-box", background: "repeating-linear-gradient(45deg, rgba(255,255,255,0.15) 0 6px, transparent 6px 14px)" }} />
                  <div style={{ position: "absolute", left: x + BW + 6, top: BASE - hFin - hState - 6, fontFamily: INTER, fontWeight: 800, fontSize: 17, color: "#ddd", lineHeight: 1.2 }}>HOW THE<br />GAMES WENT</div>
                  <div style={{ position: "absolute", left: x + BW + 6, top: BASE - hNorm + 6, width: 120, fontFamily: INTER, fontWeight: 800, fontSize: 17, color: "#F05A50", lineHeight: 1.2 }}>DOWN<br />TO HIM</div>
                </div>);
            })()}
          </div>);
      })}
      <div style={{ position: "absolute", left: 1290, top: 1000, fontFamily: INTER, fontWeight: 700, fontSize: 22, color: JX.gold, opacity: eo(f, tSwept, 10) }}>SEMIFINAL: GEN.G 3-0 INVICTUS GAMING</div>
      <Subs show={sub} ids={["PS", "SF"]} texts={C4.texts} clock={C4} />
    </AbsoluteFill>
  );
};

/* ============================== 8c0k: BLG vs Movistar KOI, Elo before the upset ============================== */
const C5 = voClock9(["8c0k"]);
export const G10_ELO_DUR = C5.dur + 15;
export const EloBars: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C5);
  const tRat = Math.min(w(0, "rating"), 6), tBlg = w(0, "seventeen"), tKoi = w(0, "fifteen"), tPct = w(0, "twenty"), tWon = w(0, "won");
  const head = eo(f, 0, 10);
  const MIN = 1400, MAX = 1800, BASE = 960, TOPY = 230;
  const Y = (v: number) => BASE - ((v - MIN) / (MAX - MIN)) * (BASE - TOPY);
  const mv = io(f, tWon + 6, 24);
  const bars = [
    { n: "BLG", logo: "Bilibili_Gaming.png", v0: 1755.6, v1: 1735.6, col: BLGC, x: 360, t: tBlg },
    { n: "KOI", logo: "Movistar_KOI.png", v0: 1597.6, v1: 1617.6, col: "#7A5BC9", x: 760, t: tKoi },
  ];
  const BW = 190;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="BLG VS MOVISTAR KOI" sub="ELO BEFORE THEIR FIRST GAME AT WORLDS 2026" o={head} cx={700} y={34} />
      {[1400, 1450, 1500, 1550, 1600, 1650, 1700, 1750, 1800].map((v) => (
        <React.Fragment key={v}>
          <div style={{ position: "absolute", left: 120, width: 90, top: Y(v) - 14, textAlign: "right", fontFamily: INTER, fontWeight: 600, fontSize: 20, color: JX.mute, opacity: eo(f, tRat, 10) }}>{v.toLocaleString("en-GB")}</div>
          <div style={{ position: "absolute", left: 230, top: Y(v), width: 950, height: 1, background: "rgba(255,255,255,0.07)", opacity: eo(f, tRat, 10) }} />
        </React.Fragment>))}
      <div style={{ position: "absolute", left: 40, top: 560, transform: "rotate(-90deg)", transformOrigin: "left top", fontFamily: INTER, fontWeight: 800, fontSize: 22, letterSpacing: 2, color: JX.mute, opacity: eo(f, tRat, 10) }}>ELO RATING</div>
      {/* QA T4: while the Elo idea is explained, two grey ghost bars (every team has a rating), then the gap between them (who should win) */}
      {(() => {
        const tTeam = Math.min(tRat + 4, tBlg - 60), tGap = Math.min(w(0, "gap"), tBlg - 30);
        const gh = eo(f, tTeam, 10) * (1 - eo(f, tBlg - 4, 10)), gp = eo(f, tGap, 10) * (1 - eo(f, tBlg - 4, 10));
        const ghosts = [{ x: 360, v: 1720, g: io(f, tTeam, 16) }, { x: 760, v: 1600, g: io(f, tTeam + 6, 16) }];
        return (
          <>
            {ghosts.map((q, i) => { const top = Y(MIN + (q.v - MIN) * q.g); return (
              <div key={i} style={{ opacity: gh }}>
                <div style={{ position: "absolute", left: q.x, top, width: BW, height: BASE - top, borderRadius: `${BW / 2}px ${BW / 2}px 0 0`, border: "3px dashed rgba(255,255,255,0.28)", borderBottom: "none", boxSizing: "border-box", background: "linear-gradient(180deg, rgba(255,255,255,0.22) 0%, rgba(255,255,255,0.05) 100%)" }} />
                <div style={{ position: "absolute", left: q.x, width: BW, top: top + 60, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 30, letterSpacing: 2, color: JX.mute, opacity: Math.max(0, Math.min(1, (q.g - 0.7) / 0.3)) }}>{i === 0 ? "TEAM A" : "TEAM B"}</div>
              </div>); })}
            <div style={{ opacity: gp }}>
              <div style={{ position: "absolute", left: 360 + BW, top: Y(1720), width: 760 - 360 - BW + BW / 2, height: 0, borderTop: "2px dashed rgba(255,255,255,0.35)" }} />
              <div style={{ position: "absolute", left: 760 + BW / 2 - 2, top: Y(1720), width: 4, height: (Y(1600) - Y(1720)) * io(f, tGap, 14), background: JX.gold }} />
              <div style={{ position: "absolute", left: 760 + BW / 2 + 22, top: (Y(1720) + Y(1600)) / 2 - 40, fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.gold, lineHeight: 1.05 }}>THE GAP<br /><span style={{ fontFamily: INTER, fontWeight: 800, fontSize: 22, letterSpacing: 2, color: JX.mute }}>= WHO SHOULD WIN</span></div>
            </div>
          </>);
      })()}
      {bars.map((b, i) => {
        const g = io(f, b.t, 18), v = MIN + (b.v0 + (b.v1 - b.v0) * mv - MIN) * g, top = Y(v);
        return (
          <div key={i} style={{ opacity: eo(f, b.t, 6) }}>
            <div style={{ position: "absolute", left: b.x, top, width: BW, height: BASE - top, borderRadius: `${BW / 2}px ${BW / 2}px 0 0`, background: `linear-gradient(180deg, ${b.col} 0%, rgba(20,20,22,0.92) 100%)` }} />
            <Logo x={b.x + BW / 2} y={top + 90} s={120} src={b.logo} />
            <div style={{ position: "absolute", left: b.x, width: BW, top: top + 160, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 54, color: "#fff", fontVariantNumeric: "tabular-nums" }}>{Math.round(v).toLocaleString("en-GB")}</div>
            <div style={{ position: "absolute", left: b.x + BW + 14, top: top - 10, fontFamily: OSW, fontWeight: 700, fontSize: 44, color: i === 0 ? "#F05A50" : "#3BD16F", opacity: eo(f, tWon + 20, 8) }}>{i === 0 ? "−20" : "+20"}</div>
          </div>);
      })}
      {/* side panel: the chance Elo gave each team */}
      <div style={{ position: "absolute", left: 1300, top: 120, width: 520, height: 860, background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.08)", opacity: eo(f, tPct, 10) }}>
        <div style={{ position: "absolute", left: 0, width: 520, top: 40, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 22, letterSpacing: 2, color: JX.mute }}>CHANCE TO WIN, BY ELO</div>
        {[{ logo: "Bilibili_Gaming.png", p: "71%", col: JX.ink }, { logo: "Movistar_KOI.png", p: "29%", col: JX.gold }].map((r, i) => (
          <div key={i} style={{ position: "absolute", left: 0, width: 520, top: 140 + i * 300 }}>
            <Logo x={130} y={90} s={140} src={r.logo} />
            <div style={{ position: "absolute", left: 230, top: 30, fontFamily: OSW, fontWeight: 700, fontSize: 110, color: r.col }}>{r.p}</div>
          </div>))}
        <div style={{ position: "absolute", left: 0, width: 520, top: 720, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 52, color: "#3BD16F", opacity: eo(f, tWon, 10) }}>KOI WON</div>
      </div>
      <Subs show={sub} ids={["8c0k"]} texts={C5.texts} clock={C5} />
    </AbsoluteFill>
  );
};

/* ============================== PSY: the adversity study, then our own number ============================== */
const C6 = voClock9(["PSY"]);
export const G10_PSY_DUR = C6.dur + 15;
export const Study: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C6);
  const tFound = Math.min(w(0, "found"), 70), tLeague = w(0, "league"), tNo = w(0, "better", 2), tSee = w(0, "numbers");
  const card = eo(f, 0, 12) * (1 - io(f, tLeague - 4, 14));
  const ours = io(f, tLeague - 4, 14);
  const SERIF = "Liberation Serif, Georgia, Times New Roman, serif";
  const MIN = -6, MAX = 6, L = 260, R = 1660, AY = 600;
  const X = (v: number) => L + ((v - MIN) / (MAX - MIN)) * (R - L);
  const V = -0.6, LO = -2.7, HI = 1.4;
  return (
    <AbsoluteFill>
      <Concrete />
      {/* the paper's citation card (title, authors, journal; the finding in our words, highlighted) */}
      <div style={{ position: "absolute", left: 360, top: 130, width: 1200, height: 760, background: "#FBFAF6", boxShadow: "0 30px 80px rgba(0,0,0,0.5)", opacity: card, transform: `translateY(${(1 - eo(f, 0, 14)) * 120}px)` }}>
        <div style={{ position: "absolute", left: 80, right: 80, top: 70, fontFamily: SERIF, fontSize: 26, color: "#555" }}>Journal of Personality and Social Psychology, 2010, Vol. 99, No. 6, 1025–1041</div>
        <div style={{ position: "absolute", left: 80, right: 80, top: 150, fontFamily: SERIF, fontWeight: 700, fontSize: 54, lineHeight: 1.2, color: "#111" }}>Whatever Does Not Kill Us: Cumulative Lifetime Adversity, Vulnerability, and Resilience</div>
        <div style={{ position: "absolute", left: 80, right: 80, top: 370, fontFamily: SERIF, fontStyle: "italic", fontSize: 32, color: "#333" }}>Mark D. Seery, E. Alison Holman and Roxane Cohen Silver</div>
        <div style={{ position: "absolute", left: 80, right: 80, top: 470, fontFamily: SERIF, fontSize: 32, lineHeight: 1.45, color: "#222" }}>
          2,398 adults followed over several years. People with <span style={{ background: `linear-gradient(90deg, rgba(226,174,58,0.6) ${interpolate(f, [tFound, tFound + 30], [0, 100], clamp)}%, transparent 0)` }}>some lifetime adversity were less affected by new stress than people with none</span>, or people with a lot.
        </div>
      </div>
      {/* our number (overnight-9dec/STAT-CHECK.md: Worlds and MSI series 2014-26, n 1,815) */}
      <div style={{ opacity: ours }}>
        <BoxTitle t="ALREADY LOST AT THE SAME EVENT" sub="WORLDS AND MSI 2014 TO 2026: SERIES WON ABOVE ELO, PER 100" o={1} cx={960} y={34} />
        <div style={{ position: "absolute", left: L, top: AY, width: R - L, height: 3, background: "rgba(255,255,255,0.4)" }} />
        {[-6, -4, -2, 0, 2, 4, 6].map((v) => (
          <React.Fragment key={v}>
            <div style={{ position: "absolute", left: X(v) - 1, top: AY - 14, width: 2, height: 30, background: v === 0 ? "#fff" : "rgba(255,255,255,0.5)" }} />
            <div style={{ position: "absolute", left: X(v) - 50, width: 100, top: AY + 30, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 26, color: v === 0 ? JX.ink : JX.mute }}>{v === 0 ? "0" : sg(v, 0)}</div>
          </React.Fragment>))}
        <div style={{ position: "absolute", left: X(LO), top: AY - 9, width: (X(HI) - X(LO)) * io(f, tNo + 8, 18), height: 18, background: "rgba(226,174,58,0.45)", borderRadius: 9 }} />
        <div style={{ position: "absolute", left: X(LO) - 120, width: 240, top: AY - 90, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 22, color: JX.mute, opacity: eo(f, tNo + 20, 8) }}>COULD BE −2.7</div>
        <div style={{ position: "absolute", left: X(HI) - 120, width: 240, top: AY - 90, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 22, color: JX.mute, opacity: eo(f, tNo + 20, 8) }}>COULD BE +1.4</div>
        <div style={{ position: "absolute", left: X(V) - 26, top: AY - 26, width: 52, height: 52, borderRadius: "50%", background: JX.gold, border: "4px solid #fff", boxSizing: "border-box", transform: `scale(${eo(f, tNo - 4, 10)})` }} />
        <div style={{ position: "absolute", left: X(V) - 150, width: 300, top: AY - 210, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 96, color: JX.ink, opacity: eo(f, tNo, 8) }}>−0.6</div>
        <div style={{ position: "absolute", left: 0, width: 1920, top: AY + 150, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 36, color: JX.gold, opacity: eo(f, tSee, 10) }}>NO BETTER THAN ELO EXPECTED</div>
        <div style={{ position: "absolute", left: 0, width: 1920, top: AY + 220, textAlign: "center", fontFamily: INTER, fontWeight: 600, fontSize: 22, color: JX.mute }}>1,815 SERIES. TEAMS THAT HAD ALREADY LOST A GAME OR SERIES EARLIER AT THE SAME EVENT. 95% RANGE SHOWN</div>
      </div>
      <Subs show={sub} ids={["PSY"]} texts={C6.texts} clock={C6} />
    </AbsoluteFill>
  );
};

/* ============================== R3n: regions vs Elo, then Elo that knows each region ============================== */
const C7 = voClock9(["R3n"]);
export const G10_R3_DUR = C7.dur + 15;
export const Regions: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C7);
  const tLck = Math.min(w(0, "lck"), 30), tWest = w(0, "west"), tGave = w(0, "gave"), tGone = w(0, "disappear"), tHalf = w(0, "half");
  const head = eo(f, 0, 10);
  const m = io(f, tGone - 4, 30);
  const MIN = -8, MAX = 12, L = 420, R = 1720;
  const X = (v: number) => L + ((v - MIN) / (MAX - MIN)) * (R - L);
  const ROWS = [
    { n: "LCK", fl: "kr", a: 9.3, b: 0.5, t: tLck }, { n: "LPL", fl: "cn", a: 5.5, b: 2.5, t: tLck + 10 },
    { n: "LEC", fl: "eu", a: -2.5, b: -0.1, t: tWest }, { n: "LCS", fl: "us", a: -5.2, b: -0.9, t: tWest + 6 },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="WINS ABOVE ELO AT WORLDS AND MSI" sub="PER 100 GAMES AGAINST OTHER REGIONS, 2017 TO 2026" o={head} cx={960} y={34} />
      {Array.from({ length: 11 }, (_, i) => MIN + i * 2).map((v) => (
        <React.Fragment key={v}>
          <div style={{ position: "absolute", left: X(v) - 40, width: 80, top: 250, textAlign: "center", fontFamily: INTER, fontWeight: 600, fontSize: 20, color: v === 0 ? JX.ink : JX.mute, opacity: head }}>{v === 0 ? "0" : sg(v, 0)}</div>
          <div style={{ position: "absolute", left: X(v), top: 290, width: 1, height: 640, background: v === 0 ? "rgba(255,255,255,0.8)" : "rgba(255,255,255,0.06)", opacity: head }} />
        </React.Fragment>))}
      {ROWS.map((r, i) => {
        const g = io(f, r.t, 16), v = (r.a + (r.b - r.a) * m) * g;
        const y = 340 + i * 145, x0 = X(0), x1 = X(v);
        const lit = r.n === "LCK" ? 1 : 1 - 0.5 * eo(f, tHalf, 10);
        return (
          <div key={i} style={{ opacity: eo(f, r.t, 6) * lit }}>
            <Img src={staticFile(`flags/${r.fl}.svg`)} style={{ position: "absolute", left: 120, top: y + 4, width: 96, height: 72, border: "2px solid rgba(255,255,255,0.35)" }} />
            <div style={{ position: "absolute", left: 236, top: y + 6, fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.ink }}>{r.n}</div>
            <div style={{ position: "absolute", left: Math.min(x0, x1), width: Math.max(2, Math.abs(x1 - x0)), top: y, height: 80, background: v < 0 ? RED : GREEN }} />
            <div style={{ position: "absolute", left: v < 0 ? x1 - 170 : x1 + 16, width: 150, top: y + 10, textAlign: v < 0 ? "right" : "left", fontFamily: OSW, fontWeight: 700, fontSize: 50, color: JX.ink, opacity: eo(f, r.t + 10, 6) }}>{sg(v)}</div>
          </div>);
      })}
      <div style={{ position: "absolute", left: 0, width: 1920, top: 950, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 30, letterSpacing: 1, color: JX.gold, opacity: eo(f, tGave, 10) }}>ELO + EACH REGION'S RECORD AT EARLIER INTERNATIONALS</div>
      <Subs show={sub} ids={["R3n"]} texts={C7.texts} clock={C7} />
    </AbsoluteFill>
  );
};

/* ============================== R5n: T1 vs the rest of the LCK at Worlds ============================== */
const C8 = voClock9(["R5n"]);
export const G10_R5_DUR = C8.dur + 15;
export const T1Bars: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C8);
  const tT1 = Math.min(w(0, "t1"), 30), tRest = w(0, "rest"), tGen = w(0, "gen.g");
  const head = eo(f, 0, 10);
  const MIN = -10, MAX = 25, BASE = 900, TOPY = 280;
  const Z = BASE - ((0 - MIN) / (MAX - MIN)) * (BASE - TOPY);
  const Y = (v: number) => BASE - ((v - MIN) / (MAX - MIN)) * (BASE - TOPY);
  const bars = [
    { n: "T1", logo: "T1.png", v: 20.3, col: "#E2012D", t: tT1 },
    { n: "REST OF THE LCK", logo: null, v: 1.2, col: "#8E97A3", t: tRest },
    { n: "GEN.G", logo: "GenG.png", v: -4.5, col: GENC, t: tGen },
  ];
  const BW = 200;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="AT WORLDS, AGAINST OTHER REGIONS" sub="WINS ABOVE REGION-CORRECTED ELO, PER 100 GAMES, 2017 TO 2026" o={head} cx={960} y={34} />
      {[-10, -5, 0, 5, 10, 15, 20, 25].map((v) => (
        <React.Fragment key={v}>
          <div style={{ position: "absolute", left: 230, width: 80, top: Y(v) - 14, textAlign: "right", fontFamily: INTER, fontWeight: 600, fontSize: 20, color: v === 0 ? JX.ink : JX.mute, opacity: head }}>{v === 0 ? "0" : sg(v, 0)}</div>
          <div style={{ position: "absolute", left: 330, top: Y(v), width: 1300, height: v === 0 ? 2 : 1, background: v === 0 ? "rgba(255,255,255,0.7)" : "rgba(255,255,255,0.07)", opacity: head }} />
        </React.Fragment>))}
      {bars.map((b, i) => {
        const g = io(f, b.t, 18), v = b.v * g, y1 = Y(v), x = 460 + i * 420;
        const top = Math.min(Z, y1), h = Math.max(2, Math.abs(Z - y1));
        return (
          <div key={i} style={{ opacity: eo(f, b.t, 6) }}>
            <div style={{ position: "absolute", left: x, top, width: BW, height: h, borderRadius: v >= 0 ? `${BW / 2}px ${BW / 2}px 0 0` : `0 0 ${BW / 2}px ${BW / 2}px`, background: v >= 0 ? `linear-gradient(180deg, ${b.col} 0%, rgba(20,20,22,0.9) 100%)` : `linear-gradient(0deg, ${b.col} 0%, rgba(20,20,22,0.9) 100%)` }} />
            <div style={{ position: "absolute", left: x - 40, width: BW + 80, top: v >= 0 ? y1 - 76 : y1 + 12, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.ink }}>{sg(v)}</div>
            {b.logo ? <Logo x={x + BW / 2} y={BASE + 70} s={100} src={b.logo} /> : <div style={{ position: "absolute", left: x + BW / 2 - 50, top: BASE + 20, width: 100, height: 100, borderRadius: "50%", background: "#2A2C30", border: "3px solid rgba(255,255,255,0.3)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: OSW, fontWeight: 700, fontSize: 30, color: JX.mute }}>LCK</div>}
            <div style={{ position: "absolute", left: x - 100, width: BW + 200, top: BASE + 128, textAlign: "center", fontFamily: OSW, fontWeight: 600, fontSize: 32, color: JX.ink, letterSpacing: 1 }}>{b.n}</div>
          </div>);
      })}
      <Subs show={sub} ids={["R5n"]} texts={C8.texts} clock={C8} />
    </AbsoluteFill>
  );
};

/* ============================== RT: days off before Worlds ============================== */
const C9 = voClock9(["RT"]);
export const G10_RT_DUR = C9.dur + 15;
export const RestBars: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C9);
  const tTook = Math.min(w(0, "took"), 36), tLong = w(0, "long"), tDiff = w(0, "difference");
  const head = eo(f, 0, 10);
  const MIN = -10, MAX = 10, BASE = 860, TOPY = 280;
  const Y = (v: number) => BASE - ((v - MIN) / (MAX - MIN)) * (BASE - TOPY);
  const B = [
    { n: "UNDER 3 WEEKS", s: "23 TEAMS", v: 3.0, ci: [-2.4, 8.6] }, { n: "3 TO 5 WEEKS", s: "68 TEAMS", v: 1.4, ci: [-2.7, 5.1] },
    { n: "5 TO 8 WEEKS", s: "50 TEAMS", v: 3.5, ci: [-0.5, 7.6] }, { n: "OVER 8 WEEKS", s: "8 TEAMS", v: -1.4, ci: [-9.0, 3.8] },
  ];
  const BW = 150;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="DAYS OFF BEFORE WORLDS" sub="149 TEAMS FROM THE BIG FOUR LEAGUES, 2016 TO 2026: WINS ABOVE ELO AT WORLDS, PER 100" o={head} cx={960} y={34} />
      {[-10, -5, 0, 5, 10].map((v) => (
        <React.Fragment key={v}>
          <div style={{ position: "absolute", left: 200, width: 80, top: Y(v) - 14, textAlign: "right", fontFamily: INTER, fontWeight: 600, fontSize: 20, color: v === 0 ? JX.ink : JX.mute, opacity: head }}>{v === 0 ? "0" : sg(v, 0)}</div>
          <div style={{ position: "absolute", left: 300, top: Y(v), width: 1360, height: v === 0 ? 2 : 1, background: v === 0 ? "rgba(255,255,255,0.7)" : "rgba(255,255,255,0.07)", opacity: head }} />
        </React.Fragment>))}
      {B.map((b, i) => {
        const t = 10 + i * 7, g = io(f, t, 16), v = b.v * g, x = 400 + i * 330;
        const top = Math.min(Y(0), Y(v)), h = Math.max(2, Math.abs(Y(0) - Y(v)));
        return (
          <div key={i} style={{ opacity: eo(f, t, 6) }}>
            <div style={{ position: "absolute", left: x, top, width: BW, height: h, borderRadius: v >= 0 ? "10px 10px 0 0" : "0 0 10px 10px", background: v >= 0 ? "linear-gradient(180deg, #A9B1BC 0%, rgba(60,62,66,0.9) 100%)" : "linear-gradient(0deg, #A9B1BC 0%, rgba(60,62,66,0.9) 100%)" }} />
            <div style={{ position: "absolute", left: x + BW / 2 - 2, top: Y(b.ci[1]), width: 4, height: Y(b.ci[0]) - Y(b.ci[1]), background: "rgba(255,255,255,0.75)", opacity: eo(f, t + 12, 8) }} />
            {[b.ci[0], b.ci[1]].map((c, k) => <div key={k} style={{ position: "absolute", left: x + BW / 2 - 18, top: Y(c) - 2, width: 36, height: 4, background: "rgba(255,255,255,0.75)", opacity: eo(f, t + 12, 8) }} />)}
            <div style={{ position: "absolute", left: x - 40, width: BW + 80, top: Y(b.ci[1]) - 60, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink, opacity: eo(f, t + 14, 8) }}>{sg(b.v)}</div>
            <div style={{ position: "absolute", left: x - 60, width: BW + 120, top: BASE + 40, textAlign: "center", fontFamily: OSW, fontWeight: 600, fontSize: 30, color: JX.ink }}>{b.n}</div>
            <div style={{ position: "absolute", left: x - 60, width: BW + 120, top: BASE + 84, textAlign: "center", fontFamily: INTER, fontWeight: 600, fontSize: 20, color: JX.mute }}>{b.s}</div>
          </div>);
      })}
      <div style={{ position: "absolute", left: 120, top: 760, transform: "rotate(-90deg)", transformOrigin: "left top", fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 2, color: JX.mute, opacity: head, whiteSpace: "nowrap" }}>WINS ABOVE ELO, PER 100 GAMES</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 1000, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.gold, opacity: eo(f, tDiff, 10) }}>EVERY RANGE CROSSES ZERO: NO REAL DIFFERENCE</div>
      <Subs show={sub} ids={["RT"]} texts={C9.texts} clock={C9} />
    </AbsoluteFill>
  );
};
