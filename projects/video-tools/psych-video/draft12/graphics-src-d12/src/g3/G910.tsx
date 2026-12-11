// Final cut graphics (7 Dec 2026, ay "can we just finish this video?").
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { JX } from "./jx";
import { Subs, clamp, BEBAS } from "./lk";
import { voClock9 } from "./P9";
import { LgBg } from "./G98";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const safe = (c: ReturnType<typeof voClock9>) => (i: number, t: string, n = 1) => { try { return c.wa(i, t, n); } catch { return 99999; } };
const TEAL = "#3FD0B5", WHITE = "#F2F2EE", GREYT = "#9AA1AB", BAR = "#26272B", DIM = "#4A4D53";
const SERIF = "Liberation Serif, Georgia, Times New Roman, serif", SANS = "Liberation Sans, Arial, Helvetica, sans-serif";

/* ===== [C4s] the taper study with its real result (ay P32 on 9.7, V27 on 9.8, W4 on 9.9: "you can't just say better
 * performance ... the viewer doesn't take anything away"). Source: Bosquet, Montpetit, Arvisais & Mujika (2007), Med Sci
 * Sports Exerc 39(8):1358-65, abstract (footage/plan99/V27): 27 of 182 studies; best = 2-week taper, training volume cut
 * 41-60% (effect 0.72 SD, P<0.001), intensity and frequency kept. 0.72 SD from the middle of a normal field = better than
 * 76.4% of it (Cohen's U3). Paper card as in TaperCard (REF Jxmy E-F0 x03 1:27 paper title + marker sweep), then the field
 * as a histogram with one athlete marked (REF MachineLoLing scaling f_26-25.jpg "Champions by Scaling": bars, a zero line,
 * two colours either side, an icon on one bar). */
const CT = voClock9(["C4sn"]);
export const G910_C4S_DUR = CT.dur + 30;
const norm = (z: number) => Math.exp(-z * z / 2);
const BINS = Array.from({ length: 17 }, (_, i) => -2.8 + i * 0.35);  // bin centres in SD
export const TaperField: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CT);
  const tR = w(0, "review"), tCut = w(0, "cut"), tWk = w(0, "weeks"), tH = w(0, "hard"), tAv = w(0, "average"), tS = w(0, "seventy");
  const up = io(f, Math.min(tR, 10), 16), out = io(f, tCut - 6, 14);
  const sweep = interpolate(f, [tR + 8, tR + 32], [0, 100], clamp);
  const X0 = 300, XS = 1320 / 6, BY = 900, HS = 330;  // z from -3 to 3 across 1320 px
  const zx = (z: number) => X0 + (z + 3) * XS;
  const grow = io(f, Math.min(tAv - 18, tCut + 10), 24);  // fix list A6: the field is drawn as the page leaves, not 7 s later
  const mz = 0.72 * io(f, tS - 4, 26);  // the athlete slides from 0 to +0.72 SD
  const chip = (t: number) => eo(f, t, 8);
  return (
    <AbsoluteFill>
      <LgBg />
      <div style={{ position: "absolute", left: 360, top: 250, width: 1200, height: 520, background: "#FFFFFF", opacity: up * (1 - out), transform: `translateY(${(1 - up) * 200 - out * 120}px)` }}>
        <div style={{ position: "absolute", left: 90, right: 90, top: 80, fontFamily: SANS, fontSize: 26, color: "#6B6B66" }}>Medicine &amp; Science in Sports &amp; Exercise, 2007 · 27 studies</div>
        <div style={{ position: "absolute", left: 90, right: 90, top: 140, fontFamily: SERIF, fontWeight: 700, fontSize: 64, lineHeight: 1.18, color: "#151515" }}>
          <span style={{ backgroundImage: `linear-gradient(90deg, ${JX.gold} ${sweep}%, transparent ${sweep}%)`, padding: "0 4px" }}>Effects of tapering on performance:</span> a meta-analysis</div>
        <div style={{ position: "absolute", left: 90, right: 90, top: 390, fontFamily: SERIF, fontStyle: "italic", fontSize: 34, color: "#33332F" }}>Bosquet, Montpetit, Arvisais &amp; Mujika</div>
      </div>
      <div style={{ opacity: out }}>
        <div style={{ position: "absolute", left: 120, top: 62, fontFamily: BEBAS, fontSize: 84, letterSpacing: 2, color: WHITE, lineHeight: 1 }}>THE LAST TWO WEEKS</div>
        {/* what they changed: three chips, one per spoken part */}
        {[{ t: tCut, s: "TRAINING VOLUME", v: "−41 TO 60%" }, { t: tWk, s: "FOR", v: "2 WEEKS" }, { t: tH, s: "INTENSITY", v: "THE SAME" }].map((c, i) => (
          <div key={c.s} style={{ position: "absolute", left: 120 + i * 560, top: 190, width: 520, height: 120, border: `3px solid ${i === 0 ? TEAL : "#5A5E66"}`, background: BAR, opacity: chip(c.t), transform: `translateY(${(1 - chip(c.t)) * 20}px)`, boxSizing: "border-box", padding: "18px 26px" }}>
            <div style={{ fontFamily: BEBAS, fontSize: 32, letterSpacing: 1.5, color: GREYT, lineHeight: 1 }}>{c.s}</div>
            <div style={{ fontFamily: BEBAS, fontSize: 58, letterSpacing: 1.5, color: i === 0 ? TEAL : WHITE, lineHeight: 1.1 }}>{c.v}</div>
          </div>))}
        {/* the field: every athlete in a competition, as a histogram; the ones our athlete beats turn teal */}
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, Math.min(tAv - 18, tCut + 10), 10) }}>
          {BINS.map((z, i) => { const h = HS * norm(z) * grow, x = zx(z) - XS * 0.35 / 2 + 2, wB = XS * 0.35 - 4;
            // polish (overnight): each bin turns teal over 6 frames as the marker passes it, and the field dims over 8 frames
            const mzAt = (g: number) => 0.72 * io(g, tS - 4, 26);
            const tealAmt = [0, 1, 2, 3, 4, 5].reduce((a, k) => a + (z + 0.175 <= mzAt(f - k) && f - k >= tS - 4 ? 1 : 0), 0) / 6;
            const dimAmt = io(f, tAv, 8);
            return <g key={i}><rect x={x} y={BY - h} width={wB} height={h} fill="#6E747B" />
              <rect x={x} y={BY - h} width={wB} height={h} fill={DIM} opacity={dimAmt} />
              <rect x={x} y={BY - h} width={wB} height={h} fill={TEAL} opacity={tealAmt} /></g>; })}
          <line x1={X0 - 20} x2={X0 + 1340} y1={BY} y2={BY} stroke={WHITE} strokeWidth={3} />
          <line x1={zx(0)} x2={zx(0)} y1={BY - HS - 30} y2={BY} stroke={WHITE} strokeOpacity={0.6} strokeWidth={3} strokeDasharray="12 9" />
          <text x={zx(0)} y={BY + 44} textAnchor="middle" fontFamily={BEBAS} fontSize={36} fill={GREYT}>AVERAGE</text>
          <text x={zx(-2.4)} y={BY + 44} textAnchor="middle" fontFamily={BEBAS} fontSize={32} fill={GREYT}>WORSE</text>
          <text x={zx(2.4)} y={BY + 44} textAnchor="middle" fontFamily={BEBAS} fontSize={32} fill={GREYT}>BETTER</text>
          {/* the athlete */}
          <g opacity={eo(f, tAv, 8)}>
            <line x1={zx(mz)} x2={zx(mz)} y1={BY - HS - 70} y2={BY} stroke={JX.gold} strokeWidth={6} />
            <circle cx={zx(mz)} cy={BY - HS - 82} r={18} fill={JX.gold} />
          </g>
        </svg>
        <div style={{ position: "absolute", left: zx(mz) - 400, width: 800, top: BY - HS - 170, textAlign: "center", fontFamily: BEBAS, fontSize: 52, letterSpacing: 1.5, color: JX.gold, opacity: eo(f, tAv, 8), lineHeight: 1 }}>
          {f < tS ? "AN AVERAGE ATHLETE" : "AFTER THE TAPER"}</div>
        <div style={{ position: "absolute", left: zx(0.72) + 40, top: BY - 250, fontFamily: BEBAS, fontSize: 64, letterSpacing: 1.5, color: TEAL, opacity: eo(f, tS + 22, 10), lineHeight: 1, whiteSpace: "nowrap" }}>BETTER THAN 76%</div>
      </div>
      <Subs show={sub} ids={["C4sn"]} texts={CT.texts} clock={CT} />
    </AbsoluteFill>
  );
};

/* ===== [E5 idea, overnight 7-8 Dec, NOT in the final until ay says] DRX's win chance ticking over the real Elder fight,
 * Worlds 2022 final game 5. Footage: footage/plan99/C31 (1080p, game clock 40:45 at 0 s, no cuts before 15.5 s, no replays).
 * Numbers: models-v3/c31c_graph_curves.csv play 94 (5-second curve, the same model as the line: 39.1% at 40:00, 84.4% at 42:00).
 * REF (open while building): video-research/win-chance-panel-refs/02_jxmy_sharks-vs-pistons_win-pct (Jxmy 4lbvnNVGd-I 4:31:
 * logo, small italic caps label, big italic cream number with one decimal) and 03b (the broadcast bar's team colours). */
import { OffthreadVideo, Img, staticFile } from "remotion";
const C31_PTS: [number, number][] = [[-5, 49.4], [0, 50.7], [5, 51.9], [10, 55.0], [15, 57.9], [20, 58.9], [25, 60.3], [30, 62.3], [35, 63.4], [40, 64.5], [45, 65.5], [50, 66.6], [55, 68.1], [60, 69.0], [65, 70.4], [70, 83.0], [75, 84.4], [80, 85.1]];
export const G910_E5W_DUR = 71 * 30;
export const G10_E5W_DUR = 77 * 30;  // draft 10: runs on to game 42:00 (84.4%)
const CREAM = "#EFE6D2";
export const ElderWinChance10: React.FC<{ sub?: boolean }> = () => <ElderWinChance v10 />;
export const ElderWinChance: React.FC<{ sub?: boolean; v10?: boolean }> = ({ v10 = false }) => {
  const f = useCurrentFrame(), t = f / 30;
  const live = interpolate(t, C31_PTS.map((p) => p[0]), C31_PTS.map((p) => p[1]), { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  // draft 10 (screen check 9 Dec): the voice says "thirty nine" before the Elder; hold 39.1% (game 40:00) until the
  // Elder is taken (clip 10 s), then count over 1 s to the live number and follow the game clock
  const sw = interpolate(t, [10, 11], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const v = v10 ? 39.1 + (live - 39.1) * sw : live;
  const pre = v10 && t < 10;
  const o = eo(f, 4 * 30, 10);
  const clock = 40 * 60 + 45 + t, mm = Math.floor(clock / 60), ss = Math.floor(clock % 60);
  return (
    <AbsoluteFill>
      <OffthreadVideo src={staticFile("footage/c31_full.mp4")} muted style={{ position: "absolute", inset: 0, width: 1920, height: 1080 }} />
      <div style={{ position: "absolute", left: 96, top: v10 ? 300 : 150, width: 430, padding: "22px 28px 24px", background: "rgba(14,15,18,0.86)", borderLeft: "6px solid #4FA3FF", opacity: o, transform: `translateX(${(1 - o) * -30}px)`, boxSizing: "border-box" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <Img src={staticFile("logos/DRX2022.png")} style={{ width: 64, height: 64, objectFit: "contain" }} />
          <div style={{ fontFamily: SANS, fontStyle: "italic", fontWeight: 700, fontSize: 24, letterSpacing: 1, color: CREAM }}>DRX WIN CHANCE</div>
        </div>
        <div style={{ fontFamily: SANS, fontStyle: "italic", fontWeight: 700, fontSize: 96, lineHeight: 1, color: CREAM, marginTop: 12, fontVariantNumeric: "tabular-nums" }}>{v.toFixed(1)}%</div>
        <div style={{ display: "flex", justifyContent: "space-between", marginTop: 12, fontFamily: SANS, fontStyle: "italic", fontSize: 20, color: GREYT }}>
          <span>{pre ? "" : "AT 40:00: 39.1%"}</span><span style={{ fontVariantNumeric: "tabular-nums" }}>{pre ? "GAME 40:00" : `GAME ${mm}:${String(ss).padStart(2, "0")}`}</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};
