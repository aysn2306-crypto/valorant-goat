// Draft 9.5 graphics (5 Dec 2026): SCRIPT-11 (the 15-18 min cut), ay 03:11 "showing the dragon logos themselves that come
// from the game" instead of words on screen, ay W6/W7 Los Ratones flips. Words: src/data/vo_p9.json (strict clock).
// Icons: Leaguepedia's copies of the in-game icons (psych-video/assets/icons-lol, public/icons-lol).
// Ref for the inputs panel: the LoL Esports broadcast top bar (psych-video/draft-v9/ref-check/ref_scorebar_W24F_G5.jpg):
// tower icon + count, gold coin + total, kills, dragon icons in a row, one team per side.
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER } from "./jx";
import { Concrete, Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";
import SHJ from "../data/c24b_shifters_curve.json";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const pop = (f: number, a: number) => interpolate(f, [a, a + 6, a + 11], [0.6, 1.08, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const T: React.FC<{ x: number; y: number; w?: number; o?: number; size?: number; col?: string; align?: "left" | "right" | "center"; font?: string; children: React.ReactNode }> = ({ x, y, w = 400, o = 1, size = 30, col = JX.ink, align = "left", font = INTER, children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: align, opacity: o, fontFamily: font, fontWeight: font === OSW ? 700 : 800, fontSize: size, color: col, lineHeight: 1.1 }}>{children}</div>
);
const ic = (n: string) => staticFile(`icons-lol/${n}.png`);
/** gold coin, drawn like the broadcast's (the in-game icon is 20 px) */
const Coin: React.FC<{ s: number }> = ({ s }) => (
  <svg width={s} height={s} viewBox="0 0 40 40"><circle cx={20} cy={20} r={18} fill="#B8862E" /><circle cx={20} cy={20} r={14} fill="#E2B652" stroke="#8C6420" strokeWidth={2} />
    <path d="M20 11 L27 20 L20 29 L13 20 Z" fill="#8C6420" opacity={0.55} /></svg>);
/** crossed swords for kills (the broadcast's kill mark) */
const Swords: React.FC<{ s: number }> = ({ s }) => (
  <svg width={s} height={s} viewBox="0 0 40 40" fill="none" stroke="#E9E4D4" strokeWidth={3.5} strokeLinecap="round">
    <path d="M8 8 L30 30" /><path d="M32 8 L10 30" /><path d="M26 34 L34 26" /><path d="M6 26 L14 34" /></svg>);
const Tile: React.FC<{ src?: string; children?: React.ReactNode; s: number; o: number; sc?: number; border?: string }> = ({ src, children, s, o, sc = 1, border = "rgba(255,255,255,0.35)" }) => (
  <div style={{ width: s, height: s, opacity: o, transform: `scale(${sc})`, border: `3px solid ${border}`, borderRadius: 10, overflow: "hidden", background: "#15171B", display: "flex", alignItems: "center", justifyContent: "center", flex: "none" }}>
    {src ? <Img src={src} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : children}
  </div>);

/* ===== [LRF1] what the win-chance model reads (ay 03:11: real game icons, not words). The broadcast top bar builds up
 * piece by piece on its words, then the 1,034 games and the 3-in-4 result. Data: models-v3/c24_los_ratones_flips.json model
 * (trained on 1,034 Worlds/MSI games, held-out accuracy 75.1%). */
const C1 = voClock9(["LRF1"]);
export const G95_LRF1_DUR = C1.dur + 15;
export const ModelIcons: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C1;
  const tAk = wa(0, "atakhan"), tG = wa(0, "gold"), tK = wa(0, "kills"), tT = wa(0, "towers"), tO = wa(0, "objectives"), tM = wa(0, "minute"), tTh = wa(0, "thousand"), tW = wa(0, "win"), tThree = wa(0, "three");
  const drakes = ["Infernal_DrakeSquare", "Mountain_DrakeSquare", "Ocean_DrakeSquare", "Cloud_DrakeSquare", "Hextech_DrakeSquare", "Chemtech_DrakeSquare", "Elder_DragonSquare"];
  const epics = ["VoidgrubSquare", "Rift_HeraldSquare", "AtakhanSquare", "Baron_NashorSquare"];
  // a running clock on the bar once "every minute" lands
  const mins = Math.floor(interpolate(f, [tM, tM + 60], [14, 22], clamp)), clock = f >= tM ? `${mins}:00` : "15:00";
  const pBlue = interpolate(f, [tW, tW + 18], [50, 64], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const tMo = Math.min(wa(0, "model"), 8), dim = (t: number) => Math.max(eo(f, t, 6), 0.5 * eo(f, tMo, 8));  // QA T4: the bar shows dim on "moment", each part lights on its word
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="THE WIN-CHANCE MODEL" o={eo(f, 0, 8)} cx={960} y={30} />{/* 9.7: no explanation text under titles (ay 9.6 N34 rule) */}
      {/* the broadcast bar */}
      <div style={{ position: "absolute", left: 160, top: 230, width: 1600, height: 150, background: "#101215", border: "3px solid rgba(255,255,255,0.25)", borderRadius: 12, opacity: eo(f, 6, 10) }} />
      <div style={{ position: "absolute", left: 160, top: 230, width: 1600, height: 150, display: "flex", alignItems: "center", justifyContent: "center", gap: 46, opacity: eo(f, 6, 10) }}>
        <div style={{ display: "flex", alignItems: "center", gap: 14, opacity: dim(tT), transform: `scale(${pop(f, tT)})` }}><Tile src={ic("Tower_Structure")} s={84} o={1} /><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 60, color: JX.blue }}>3</span></div>
        <div style={{ display: "flex", alignItems: "center", gap: 12, opacity: dim(tG), transform: `scale(${pop(f, tG)})` }}><Coin s={70} /><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.blue }}>27.4K</span></div>
        <div style={{ display: "flex", alignItems: "center", gap: 14, opacity: dim(tK), transform: `scale(${pop(f, tK)})` }}>
          <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.blue }}>6</span><Swords s={64} /><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.red }}>4</span></div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink, opacity: eo(f, Math.min(tM, wa(0, "model"), 8), 6), minWidth: 150, textAlign: "center" }}>{clock}</div>
        <div style={{ display: "flex", alignItems: "center", gap: 12, opacity: dim(tG) }}><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.red }}>26.1K</span><Coin s={70} /></div>
        <div style={{ display: "flex", alignItems: "center", gap: 14, opacity: dim(tT) }}><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 60, color: JX.red }}>1</span><Tile src={ic("Tower_Structure")} s={84} o={1} /></div>
      </div>
      {/* the objectives: every dragon, then grubs, herald, Atakhan, Baron */}
      <T x={160} y={440} w={1600} align="center" size={30} col={JX.mute} o={eo(f, tO, 8)}>OBJECTIVES</T>
      {/* 9.6 (ay T252): one dragon (Elder) instead of every dragon. 9.7 (ay N36): a regular dragon soul (Cloud) first, and
          Atakhan apart at the end, slipping in from the right on "Atakhan" */}
      {/* 9.8 (ay P18): no words under the icons and Atakhan not special: he slides in as the 6th tile next to the rest */}
      <div style={{ position: "absolute", left: 160, top: 540, width: 1600, display: "flex", justifyContent: "center", gap: 26 }}>
        {["Cloud_DrakeSquare", "Elder_DragonSquare", "VoidgrubSquare", "Rift_HeraldSquare", "Baron_NashorSquare"].map((d, i) => (
          <Tile key={d} src={ic(d)} s={170} o={eo(f, tO + i * 4, 6)} sc={pop(f, tO + i * 4)} border={d.startsWith("Baron") ? JX.purple : "rgba(255,255,255,0.35)"} />))}
        {(() => { const a = interpolate(f, [tAk, tAk + 12], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          return <div style={{ transform: `translateX(${(1 - a) * 140}px)`, opacity: a }}><Tile src={ic("AtakhanSquare")} s={170} o={1} /></div>; })()}
      </div>
      {/* out: a chance to win, then how good it is */}
      <div style={{ position: "absolute", left: 160, top: 870, width: 1100, opacity: eo(f, tTh, 8) }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: OSW, fontWeight: 700, fontSize: 40 }}>
          <span style={{ color: JX.blue }}>{Math.round(pBlue)}%</span><span style={{ color: JX.mute, fontSize: 26, fontFamily: INTER, fontWeight: 800 }}>CHANCE TO WIN · LEARNED FROM 1,034 WORLDS + MSI GAMES</span><span style={{ color: JX.red }}>{100 - Math.round(pBlue)}%</span></div>
        <div style={{ marginTop: 10, height: 40, background: JX.red, borderRadius: 6, overflow: "hidden" }}><div style={{ width: `${pBlue}%`, height: "100%", background: JX.blue }} /></div>
      </div>
      <div style={{ position: "absolute", left: 1330, top: 840, width: 430, opacity: eo(f, tThree, 8), transform: `scale(${pop(f, tThree)})` }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 110, color: JX.gold, lineHeight: 1 }}>3 IN 4</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.ink, marginTop: 6 }}>WINNERS PICKED, ON GAMES IT NEVER SAW</div>
      </div>
      <Subs show={sub} ids={["LRF1"]} texts={C1.texts} clock={C1} />
    </AbsoluteFill>
  );
};

/* ===== [LRF2] when the comebacks flip: a column per 5 minutes, 37 comebacks (wins from under 30%). The flip = the last time
 * their win chance crossed 50%. Data: c24 flip_minute_hist {10-15:2, 15-20:5, 20-25:13, 25-30:4, 30-35:4, 35-40:7, 40-45:1}, median 23.8.
 * REF (open while rebuilding, 5 Dec): Jxmy "Worst Teams In NBA History" (4lbvnNVGd-I g08, 6:22), draft-v9/ref-rebuild-9.5/refs/LRF2_ref_*.jpg:
 * wide flat-topped columns with narrow gaps, the count in bold white above each, the share in small italics inside the
 * column's foot, the axis on the RIGHT in italics, labels under the base. (The ref's beige gradient is left out: no gradients.) */
const C2 = voClock9(["LRF2"]);
export const G95_LRF2_DUR = C2.dur + 15;
export const FlipMinutes: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C2;
  const tN = wa(0, "thirty"), tMed = wa(0, "twenty"), tHang = wa(0, "hang"), tTw = wa(0, "twelve");
  const H: [string, number][] = [["10-15", 2], ["15-20", 5], ["20-25", 13], ["25-30", 4], ["30-35", 4], ["35-40", 7], ["40-45", 1]];
  const X0 = 250, BW = 180, GAP = 16, Y0 = 860, YS = 40, XR = X0 + 7 * (BW + GAP);
  const xm = (m: number) => X0 + ((m - 10) / 5) * (BW + GAP);
  const at0 = Math.min(tN, 24);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="WHEN LOS RATONES' COMEBACKS FLIP" sub="37 WINS FROM UNDER 30% · THE MINUTE THE GAME TURNED FOR GOOD" o={eo(f, 0, 8)} cx={960} y={30} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={X0 - 10} x2={XR + 10} y1={Y0} y2={Y0} stroke="#BFC3C9" strokeWidth={2} />
        {[0, 2, 4, 6, 8, 10, 12, 14].map((v) => <text key={v} x={XR + 26} y={Y0 - v * YS + 8} fontFamily={INTER} fontStyle="italic" fontWeight={500} fontSize={24} fill={JX.mute}>{v}</text>)}
        <text x={XR + 92} y={Y0 - 7 * YS} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={600} fontSize={20} fill={JX.mute} transform={`rotate(90 ${XR + 92} ${Y0 - 7 * YS})`}>COMEBACKS</text>
        {H.map(([lab, v], i) => {
          const late = i >= 4, at = at0 + i * 4, h = v * YS * io(f, at, 14), x = X0 + i * (BW + GAP);
          const col = f >= tTw && late ? JX.gold : f >= tTw ? "#77736A" : "#D9D3C4";
          return (<g key={lab}>
            <rect x={x} y={Y0 - h} width={BW} height={h} fill={col} />
            <text x={x + BW / 2} y={Y0 - h - 16} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={40} fill={JX.ink} opacity={eo(f, at + 10, 6)}>{v}</text>
            <text x={x + BW / 2} y={Y0 - 14} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={700} fontSize={20} fill="#1B1D21" opacity={eo(f, at + 12, 6) * (h > 40 ? 1 : 0)}>{Math.round((v / 37) * 100)}%</text>
            <text x={x + BW / 2} y={Y0 + 40} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.mute} opacity={eo(f, at0, 8)}>{lab} MIN</text>
          </g>);
        })}
        <g opacity={eo(f, tMed, 8)}>
          <line x1={xm(23.8)} x2={xm(23.8)} y1={Y0} y2={Y0 - 14.2 * YS} stroke={JX.ink} strokeWidth={3} strokeDasharray="10 8" />
          <text x={xm(23.8) + 14} y={Y0 - 13.6 * YS} fontFamily={OSW} fontWeight={700} fontSize={44} fill={JX.ink}>USUALLY ~24 MIN</text>
        </g>
      </svg>
      <div style={{ position: "absolute", left: xm(30), top: Y0 - 10.5 * YS, width: 3 * (BW + GAP), textAlign: "center", opacity: eo(f, tTw, 8) }}>
        <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.gold }}>12 AFTER 30 MIN</span></div>
      <div style={{ position: "absolute", left: X0, top: 175, opacity: eo(f, tHang, 8), fontFamily: OSW, fontWeight: 700, fontSize: 46, color: JX.ink }}>THEY DON'T SNOWBALL BACK. THEY HANG ON.</div>
      <Subs show={sub} ids={["LRF2"]} texts={C2.texts} clock={C2} />
    </AbsoluteFill>
  );
};

/* ===== [LRF3] what flips it: one tall rounded column per kind of play, its in-game icon at the top.
 * REF (open while rebuilding, 5 Dec): Jxmy "Wins Contributed By MVP Candidates" (eatF7QHwga4 g08, 8:41),
 * draft-v9/ref-rebuild-9.5/refs/LRF3_ref_*.jpg: tall pill columns rising from the base, the logo in a circle at the top of
 * each, the big number under it with a small caption, a thin axis on the left with a rotated name. One accent (the
 * narrated pick-off), the rest one neutral step (the ref's team colours become our grey: one data accent).
 * Data: c24: pick-off 11, dragon fight 8, teamfight 6, Baron 5, something else 6 (37). */
const C3 = voClock9(["LRF3"]);
export const G95_LRF3_DUR = C3.dur + 15;
export const FlipKinds: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C3;
  const tBar = Math.min(wa(0, "baron"), 300); // "Baron" is the last word: land both last columns before the cut
  const rows: { lab: string; v: number; t: number; icon: React.ReactNode }[] = [
    { lab: "A SINGLE PICK-OFF", v: 11, t: wa(0, "pick"), icon: <Swords s={64} /> },
    { lab: "A DRAGON FIGHT", v: 8, t: wa(0, "dragon"), icon: <Img src={ic("Infernal_DrakeSquare")} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> },
    { lab: "A TEAMFIGHT", v: 6, t: wa(0, "teamfight", 2), icon: <div style={{ display: "flex" }}><Swords s={40} /><Swords s={40} /></div> },
    { lab: "SOMETHING ELSE", v: 6, t: tBar + 6, icon: <Img src={ic("AtakhanSquare")} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> },
    { lab: "A BARON", v: 5, t: tBar, icon: <Img src={ic("Baron_NashorSquare")} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> },
  ];
  const Y0 = 900, YS = 52, BW = 170, X0 = 420, STEP = 260;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="THE PLAY THAT FLIPPED IT" sub="LOS RATONES' 37 COMEBACKS, BY WHAT HAPPENED IN THE MINUTE BEFORE" o={eo(f, 0, 8)} cx={960} y={30} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={X0 - 90} x2={X0 - 90} y1={Y0} y2={Y0 - 12 * YS} stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
        {[0, 2, 4, 6, 8, 10, 12].map((v) => <text key={v} x={X0 - 106} y={Y0 - v * YS + 7} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={20} fill={JX.mute}>{v}</text>)}
        <text x={X0 - 160} y={Y0 - 6 * YS} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute} transform={`rotate(-90 ${X0 - 160} ${Y0 - 6 * YS})`}>COMEBACK FLIPS</text>
      </svg>
      {rows.map((r, i) => {
        const x = X0 + i * STEP, top = i === 0, g = io(f, r.t, 16), h = Math.max(BW, r.v * YS) * g, o0 = eo(f, 10 + i * 5, 6);
        return (<div key={r.lab}>
          <div style={{ position: "absolute", left: x, top: Y0 - h, width: BW, height: h, borderRadius: `${BW / 2}px ${BW / 2}px 0 0`, background: top ? JX.gold : "#6E747B", opacity: eo(f, r.t, 4) }} />
          <div style={{ position: "absolute", left: x + (BW - 118) / 2, top: Y0 - Math.max(BW, r.v * YS) * Math.max(g, 0.0001) + 26 - (g === 0 ? 0 : 0), width: 118, height: 118, borderRadius: 59, overflow: "hidden",
            background: "#15171B", border: `4px solid ${top ? "#FFF3D0" : "#BFC3C9"}`, display: "flex", alignItems: "center", justifyContent: "center", opacity: g > 0 ? 1 : o0, transform: `scale(${pop(f, 10 + i * 5)})`,
            ...(g === 0 ? { top: Y0 - 150 } : {}) }}>{r.icon}</div>
          <div style={{ position: "absolute", left: x, width: BW, top: Y0 - h + 156, textAlign: "center", opacity: eo(f, r.t + 10, 6) }}>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 66, lineHeight: 1, color: top ? "#1B1D21" : JX.ink }}>{r.v}</div>
            <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 18, color: top ? "#1B1D21" : JX.ink }}>FLIPS</div></div>
          <div style={{ position: "absolute", left: x - 45, width: BW + 90, top: Y0 + 18, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, color: top ? JX.gold : JX.ink, opacity: o0 }}>{r.lab}</div>
        </div>);
      })}
      <Subs show={sub} ids={["LRF3"]} texts={C3.texts} clock={C3} />
    </AbsoluteFill>
  );
};

/* ===== [LRF4] LEC 2026 Versus week 2, Los Ratones vs Shifters: Los Ratones' win chance every 30 s (c24b_shifters_curve.json,
 * c24's model). Lowest 1.3% at 27:00; 18:00-32:00 at 10% or less; the flip at 34:01: a 3-0 fight then Baron (c24 row).
 * REF (open while building, 5 Dec): Jxmy "Faster Game, Bigger Numbers" (WyYOm44eQyI g06, 8:01.5),
 * draft-v9/ref-rebuild-9.5/refs/LRF4_ref_*.jpg: thin white line, the stretch that matters re-drawn thick red with a pale
 * outline, a two-line note under it (white range, red value), end label top right with an arrowhead, small axis numbers. */
const SH = SHJ as { minutes: number[]; lr_win: number[] };
const C4 = voClock9(["LRF4"]);
export const G95_LRF4_DUR = C4.dur + 15;
export const ShiftersCurve: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C4;
  const tS = wa(0, "shifters"), tLow = wa(0, "point"), tFl = wa(0, "thirty"), tB = wa(0, "baron"), tN = wa(0, "never");
  const X0 = 200, X1 = 1660, Y0 = 900, Y1 = 300, M = SH.minutes[SH.minutes.length - 1];
  const vx = (m: number) => X0 + ((X1 - X0) * m) / 38, vy = (p: number) => Y0 - ((Y0 - Y1) * p) / 100;
  const flipM = 34.01;
  // 9.8 (ay P20: the line was sluggish). Ref Jxmy NKrTSqZXOI8 g07 (strip_p01, 6:11.75-6:14.75): the line draws left to right
  // at one steady speed, ~3 s for the whole chart, with a smooth tip. Ours: one speed (11 game-minutes a second) to just
  // before the flip, a hold, then the rest at the same speed from "thirty"; the tip is interpolated between data points.
  const SPD = 11 / 30, tStart = Math.min(tS, 10);
  const upto = Math.max(0.01, f < tFl ? Math.min(flipM - 0.5, (f - tStart) * SPD) : Math.min(M, flipM - 0.5 + (f - tFl) * SPD));
  const all = SH.minutes.map((m, i) => [m, SH.lr_win[i]] as [number, number]);
  const pts0 = all.filter(([m]) => m <= upto);
  const nxt = all.find(([m]) => m > upto);
  const prv = pts0[pts0.length - 1];
  const pts: [number, number][] = nxt && prv ? [...pts0, [upto, prv[1] + (nxt[1] - prv[1]) * ((upto - prv[0]) / (nxt[0] - prv[0]))]] : pts0;
  const path = (ps: [number, number][]) => ps.map(([m, p], i) => `${i ? "L" : "M"} ${vx(m)} ${vy(p)}`).join(" ");
  const low = all.filter(([m]) => m >= 18 && m <= 32 && m <= upto);
  const last = pts[pts.length - 1] ?? [0, 50];
  const done = eo(f, tN, 8);
  const lx = vx(last[0]), ly = vy(last[1]);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="LOS RATONES VS SHIFTERS" o={eo(f, 0, 8)} cx={960} y={30} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[0, 25, 50, 75, 100].map((p) => <g key={p}>
          {p === 50 && <line x1={X0} x2={X1} y1={vy(p)} y2={vy(p)} stroke="rgba(255,255,255,0.28)" strokeWidth={2} strokeDasharray="8 8" />}
          <text x={X0 - 30} y={vy(p) + 7} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={20} fill={JX.mute}>{p}%</text></g>)}
        <line x1={X0} x2={X1} y1={Y0 + 12} y2={Y0 + 12} stroke="rgba(255,255,255,0.25)" strokeWidth={2} />
        {[0, 5, 10, 15, 20, 25, 30, 35].map((m) => <text key={m} x={vx(m)} y={Y0 + 44} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={20} fill={JX.mute}>{m}:00</text>)}
        <text x={X0 - 110} y={(Y0 + Y1) / 2} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={18} fill={JX.mute} transform={`rotate(-90 ${X0 - 110} ${(Y0 + Y1) / 2})`}>CHANCE TO WIN</text>
        <path d={path(pts)} fill="none" stroke="#ECECEC" strokeWidth={4} strokeLinejoin="round" />
        {low.length > 1 && <g opacity={eo(f, tLow, 8)}>
          <path d={path(low)} fill="none" stroke="#F4C9C9" strokeWidth={17} strokeLinejoin="round" strokeLinecap="round" />
          <path d={path(low)} fill="none" stroke="#E5484D" strokeWidth={10} strokeLinejoin="round" strokeLinecap="round" /></g>}
        {done < 1 && <circle cx={lx} cy={ly} r={7} fill="#ECECEC" />}
        {done > 0 && <path d={`M ${lx - 4} ${ly - 20} L ${lx + 14} ${ly - 2} L ${lx - 10} ${ly + 4} Z`} fill="#ECECEC" opacity={done} />}
        <g opacity={eo(f, tFl, 8)}>
          <line x1={vx(flipM)} x2={vx(flipM)} y1={vy(55.7) - 14} y2={vy(72)} stroke="rgba(255,255,255,0.5)" strokeWidth={2} strokeDasharray="4 6" />
          <circle cx={vx(flipM)} cy={vy(55.7)} r={9} fill={JX.gold} />
        </g>
      </svg>
      {/* the note under the red stretch, as the ref's "1997 - 2016 / 105.5 POINTS..." */}
      <div style={{ position: "absolute", left: vx(19), top: vy(30) - 20, opacity: eo(f, tLow, 8) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 2, color: JX.ink }}>18:00 - 32:00</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 30, letterSpacing: 1.5, color: "#E5484D" }}>LOWEST: 1.3%</div>{/* 9.7 (ay N38): "lowest 1.3%" only, "10% or less" dropped */}
      </div>
      {/* the flip, labelled like the ref's top-right end label */}
      <div style={{ position: "absolute", left: vx(flipM) - 430, top: vy(72), width: 410, textAlign: "right", opacity: eo(f, tFl, 8) }}>
        {/* 9.7: the broadcast clock (PC batch D4, LEC VOD): Baron at 33:07, then the 3-0 fight (ace 33:21); the old "34:01"
            was the model's minute frame, and the order was the other way round */}
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 2, color: JX.ink }}>33:07</div>
        <div style={{ display: "flex", justifyContent: "flex-end", alignItems: "center", gap: 12 }}>
          <span style={{ display: "flex", alignItems: "center", gap: 10, opacity: eo(f, tB, 6), transform: `scale(${pop(f, tB)})` }}>
            <Tile src={ic("Baron_NashorSquare")} s={58} o={1} border={JX.purple} />
            <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 30, letterSpacing: 1.5, color: JX.gold }}>BARON</span></span>
          <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 30, letterSpacing: 1.5, color: JX.gold, opacity: eo(f, wa(0, "fight"), 6) }}>+ 3-0 FIGHT</span>
        </div>
      </div>
      <div style={{ position: "absolute", left: X1 - 520, top: vy(100) - 110, width: 560, textAlign: "right", opacity: done }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, letterSpacing: 2, color: JX.ink }}>37:24</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 30, letterSpacing: 1.5, color: JX.gold }}>WON · NEVER BELOW 50% AGAIN</div>
      </div>
      <Subs show={sub} ids={["LRF4"]} texts={C4.texts} clock={C4} />
    </AbsoluteFill>
  );
};

/* ===== [LRF5] who's in the flips (ay W7, the League video's win-share idea): each flip split over the Los Ratones players
 * with a kill or an assist in it. Data: c24 credit: Rekkles 5.73 (21 flips), Crownie 5.71 (22), Baus 4.86 (15), Nemesis 4.57 (18), Velja 4.13 (18).
 * REF (open while rebuilding, 5 Dec): Jxmy "The Most Efficient Guard In NBA History" close-up (eatF7QHwga4 g04, 4:55.25),
 * draft-v9/ref-rebuild-9.5/refs/LRF5_ref_*.jpg: light bars from the left, the player's cut-out photo standing at the end of
 * his bar, the value in bold white right after it, faint vertical grid. Photos: Leaguepedia LR 2026 Split 1 (players/credits.csv). */
const C5 = voClock9(["LRF5"]);
export const G95_LRF5_DUR = C5.dur + 15;
export const FlipCredit: React.FC<{ sub?: boolean; nolec?: boolean }> = ({ sub = true, nolec = false }) => {
  const f = useCurrentFrame();
  const { wa } = C5;
  const tSh = wa(0, "share"), tR = wa(0, "rekkles"), tL = wa(0, "level"), tH = wa(0, "hero");
  // draft 12 (nolec): the same credit rule over the 31 comeback flips outside the LEC, so it matches 38b and LRF3n
  // (c24_los_ratones_games_flips.csv, LEC rows left out: Rekkles 5.36 in 20, Crownie 4.96 in 20, Baus 4.61 in 14, Nemesis 4.07 in 17, Velja 4.00 in 17)
  const P: [string, string, string, number, number][] = nolec
    ? [["REKKLES", "SUPPORT", "rekkles.png", 5.36, 20], ["CROWNIE", "BOT", "lr-crownie.png", 4.96, 20], ["BAUS", "TOP", "lr-baus.png", 4.61, 14], ["NEMESIS", "MID", "lr-nemesis.png", 4.07, 17], ["VELJA", "JUNGLE", "lr-velja.png", 4.0, 17]]
    : [["REKKLES", "SUPPORT", "rekkles.png", 5.73, 21], ["CROWNIE", "BOT", "lr-crownie.png", 5.71, 22], ["BAUS", "TOP", "lr-baus.png", 4.86, 15], ["NEMESIS", "MID", "lr-nemesis.png", 4.57, 18], ["VELJA", "JUNGLE", "lr-velja.png", 4.13, 18]];
  const X0 = 140, XS = 210, RH = 92, Y0 = 260, ST = 138;
  const at0 = Math.min(tSh, 10);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="WHO'S IN THE FLIPS" sub="SHARE OF THE 37 COMEBACK FLIPS · KILLS + ASSISTS IN THE FLIP FIGHT" o={eo(f, 0, 8)} cx={960} y={30} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, at0, 8) }}>
        {[1, 2, 3, 4, 5, 6].map((v) => <g key={v}><line x1={X0 + v * XS} x2={X0 + v * XS} y1={Y0 - 20} y2={Y0 + 5 * ST} stroke="rgba(255,255,255,0.07)" strokeWidth={2} />
          <text x={X0 + v * XS} y={Y0 + 5 * ST + 30} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={20} fill={JX.mute}>{v}</text></g>)}
        <text x={X0 + 6 * XS} y={Y0 + 5 * ST + 62} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>FLIPS CREDITED ▶</text>
      </svg>
      {P.map(([n, role, img, v, fl], i) => {
        const at = at0 + i * 5, y = Y0 + i * ST, w = v * XS * io(f, at, 16), hi = f >= tR && i < 2;
        return (<div key={n} style={{ opacity: eo(f, at, 6) }}>
          <div style={{ position: "absolute", left: X0, top: y + 30, width: w, height: RH, background: f >= tL ? "#F1E3BD" : "#E6E3DC" }} />
          <div style={{ position: "absolute", left: X0 + 22, top: y + 46, fontFamily: OSW, fontWeight: 700, fontSize: 40, lineHeight: 1, color: "#1B1D21", whiteSpace: "nowrap" }}>{n}</div>
          <div style={{ position: "absolute", left: X0 + 24, top: y + 92, fontFamily: INTER, fontWeight: 800, fontSize: 18, color: "#55585E" }}>{role} · IN {fl} FLIPS</div>
          <Img src={staticFile(`players/${img}`)} style={{ position: "absolute", left: X0 + w - 120, top: y + 2, width: 120, height: 120, objectFit: "cover", objectPosition: "50% 15%" }} />
          <T x={X0 + w + 18} y={y + 46} w={200} size={58} font={INTER} col={hi ? JX.gold : JX.ink} o={eo(f, at + 12, 6)}>{v.toFixed(1)}</T>
        </div>);
      })}
      <div style={{ position: "absolute", left: 1500, top: Y0 + 250, width: 380, opacity: eo(f, tL, 8) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 52, color: JX.gold, lineHeight: 1.05 }}>ABOUT LEVEL</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 38, color: JX.ink, opacity: eo(f, tH, 8) }}>NO ONE HERO</div></div>
      <Subs show={sub} ids={["LRF5"]} texts={C5.texts} clock={C5} />
    </AbsoluteFill>
  );
};

/* ===== [D2n] surprise picks, strict rule (coordinator 5 Dec: no major league played the champion in the last 2 months).
 * Data: models-v3/d92_9_surprise_same_league.json old_rule_any_league_*_with_team_fix, big games: 30 days +0.4 (716),
 * 60 days +6.4 (309, range +1.0 to +11.7), 90 days +2.9 (195).
 * REF (open while rebuilding, 5 Dec): Jxmy "Top Offensive Teams" (NKrTSqZXOI8 g04, 4:47), draft-v9/ref-rebuild-9.5/refs/D2n_ref_*.jpg:
 * dark grey columns, the one that matters in yellow, a slanted two-line note with a curved arrow down onto it, a few
 * dashed grid lines, a rotated italic axis name, a tick every step on the left. */
const CD = voClock9(["D2n"]);
export const G95_D2N_DUR = CD.dur + 15;
export const SurpriseStrict: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CD;
  const tDef = wa(0, "counted"), tBig = wa(0, "six"), tDec = wa(0, "decent"), tN = wa(0, "three"), tMo = wa(0, "month", 2);
  const bars: [string, number, number][] = [["1 MONTH", 0.4, 716], ["2 MONTHS", 6.4, 309], ["3 MONTHS", 2.9, 195]];
  const Y0 = 880, YS = 56, X0 = 640, BW = 190, STEP = 260;
  const show = (i: number) => (i === 1 ? tBig : tMo + (i === 0 ? 0 : 8));
  const ax = eo(f, Math.min(tDef, 20), 8);
  const bx = X0 + STEP + BW / 2, by = Y0 - 6.4 * YS;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="SURPRISE PICKS IN BIG GAMES" sub="WINS ABOVE ELO PER 100 GAMES · 2017-2026" o={eo(f, 0, 8)} cx={960} y={30} />
      <div style={{ position: "absolute", left: 160, top: 190, width: 1600, textAlign: "center", opacity: eo(f, tDef, 8), fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink }}>
        SURPRISE = <span style={{ color: JX.gold }}>NO MAJOR LEAGUE</span> HAD PLAYED THAT CHAMPION IN THE LAST <span style={{ color: JX.gold }}>2 MONTHS</span></div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g opacity={ax}>
          {[0, 1, 2, 3, 4, 5, 6, 7, 8].map((v) => <text key={v} x={X0 - 70} y={Y0 - v * YS + 7} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={20} fill={JX.mute}>{v ? `+${v}` : 0}</text>)}
          {[2, 4, 6, 8].map((v) => <line key={v} x1={X0 - 50} x2={X0 + 2 * STEP + BW + 60} y1={Y0 - v * YS} y2={Y0 - v * YS} stroke="rgba(255,255,255,0.22)" strokeWidth={2} strokeDasharray="8 8" />)}
          <line x1={X0 - 50} x2={X0 + 2 * STEP + BW + 60} y1={Y0} y2={Y0} stroke="#BFC3C9" strokeWidth={2} />
          <text x={X0 - 140} y={Y0 - 4 * YS} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={26} fill={JX.ink} transform={`rotate(-90 ${X0 - 140} ${Y0 - 4 * YS})`}>WINS ABOVE ELO / 100</text>
          {bars.map(([lab], i) => <text key={lab} x={X0 + i * STEP + BW / 2} y={Y0 + 42} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={26} fill={i === 1 ? JX.gold : JX.mute}>{lab}</text>)}
        </g>
        {bars.map(([lab, v, n], i) => {
          const x = X0 + i * STEP, h = v * YS * io(f, show(i), 14), main = i === 1;
          return (<g key={lab} opacity={eo(f, show(i), 6)}>
            <rect x={x} y={Y0 - h} width={BW} height={h} fill={main ? "#F2D23A" : "#5C5E61"} />
            <text x={x + BW / 2} y={Y0 - h - 18} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={44} fill={main ? "#F2D23A" : JX.ink}>{v > 0 ? "+" : ""}{v.toFixed(1)}</text>
            <text x={x + BW / 2} y={Y0 + 76} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={22} fill={JX.mute} opacity={eo(f, tN, 8)}>{n} GAMES</text>
          </g>);
        })}
        <g opacity={eo(f, tDec, 8)}>
          <path d={`M ${bx + 190} ${by - 120} Q ${bx + 110} ${by - 120} ${bx + 70} ${by - 80}`} fill="none" stroke={JX.ink} strokeWidth={3} />
          <path d={`M 0 -9 L 16 0 L 0 9 Z`} fill={JX.ink} transform={`translate(${bx + 70} ${by - 80}) rotate(130)`} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: bx + 200, top: by - 175, width: 430, transform: "rotate(-10deg)", transformOrigin: "0 100%" }}>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.ink, opacity: eo(f, tDec, 8) }}>A DECENT EDGE…</div>
        <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 24, color: JX.mute, opacity: eo(f, tMo, 8) }}>…THAT MOVES WITH WHERE YOU DRAW THE LINE</div></div>
      <Subs show={sub} ids={["D2n"]} texts={CD.texts} clock={CD} />
    </AbsoluteFill>
  );
};

/* ===== [C2n] Faker's two 2024-final fights on the c21b model: G4 Sylas 20:18 fight 67% -> 75% (+8), G5 Galio 28:51 fight
 * 61% -> 91% (+30) (PLAN9-DATA 16a, c21b_play_details.json).
 * REF (open while rebuilding, 5 Dec): Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8 g13, 11:15.5),
 * draft-v9/ref-rebuild-9.5/refs/C2n_ref_*.jpg: the two sides at the screen edges, a huge two-line word each in its colour,
 * a thin vertical scale in the middle with a before-dot, an arrow and an after-dot per side, the change in bold beside it.
 * Art: Leaguepedia "Skin Loading Screen Classic" (public/champ-loading). */
const CC = voClock9(["C2n"]);
export const G95_C2N_DUR = CC.dur + 15;
export const FakerFights: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CC;
  const tSame = wa(0, "same"), tSy = wa(0, "sylas"), tGa = wa(0, "galio");
  const Y0 = 900, Y1 = 220, vy = (p: number) => Y0 - ((Y0 - Y1) * (p - 50)) / 50, XL = 900, XR = 1020;
  const Side: React.FC<{ at: number; x: number; b: number; a: number; col: string; dir: "l" | "r" }> = ({ at, x, b, a, col, dir }) => {
    const g = io(f, at, 18), ya = vy(b + (a - b) * g);
    return (<g opacity={eo(f, at, 6)}>
      <circle cx={x} cy={vy(b)} r={11} fill="none" stroke={col} strokeWidth={4} />
      <line x1={x} x2={x} y1={vy(b) - 14} y2={ya + 16} stroke={col} strokeWidth={3} />
      {g > 0.05 && <path d={`M ${x - 10} ${ya + 22} L ${x} ${ya + 6} L ${x + 10} ${ya + 22} Z`} fill={col} />}
      <circle cx={x} cy={ya} r={g > 0.95 ? 12 : 0} fill={col} />
      <text x={dir === "l" ? x - 30 : x + 30} y={vy(b) + 10} textAnchor={dir === "l" ? "end" : "start"} fontFamily={INTER} fontWeight={800} fontSize={28} fill={JX.mute}>{b}%</text>
      <text x={dir === "l" ? x - 30 : x + 30} y={vy(a) + 14} textAnchor={dir === "l" ? "end" : "start"} fontFamily={INTER} fontWeight={900} fontSize={60} fill={col} opacity={eo(f, at + 14, 6)}>+{a - b}</text>
      <text x={dir === "l" ? x - 30 : x + 30} y={vy(a) + 46} textAnchor={dir === "l" ? "end" : "start"} fontFamily={INTER} fontWeight={800} fontSize={22} fill={col} opacity={eo(f, at + 14, 6)}>{b}% → {a}%</text>
    </g>);
  };
  const big = (t1: string, t2: string, col: string, x: number, y: number, align: "right" | "left", at: number) => (
    <div style={{ position: "absolute", left: x, top: y, width: 470, textAlign: align, opacity: eo(f, at, 8), fontFamily: OSW, fontWeight: 700, fontSize: 84, lineHeight: 0.98, color: col, letterSpacing: 1 }}>{t1}<br />{t2}</div>);
  return (
    <AbsoluteFill>
      <Concrete />
      <Img src={staticFile("champ-loading/Sylas.jpg")} style={{ position: "absolute", left: 0, bottom: 0, height: 760, width: 380, objectFit: "cover", opacity: eo(f, 8, 10) }} />
      <Img src={staticFile("champ-loading/Galio.jpg")} style={{ position: "absolute", right: 0, bottom: 0, height: 760, width: 380, objectFit: "cover", opacity: eo(f, 16, 10) }} />
      {big("WHAT", "EVERYONE REMEMBERS", "#C9CDD2", 380, 150, "right", 10)}
      {big("THE BIGGEST", "FIGHT", JX.gold, 1130, 610, "left", Math.min(tGa, 20))}
      <div style={{ position: "absolute", left: 380, width: 470, top: 420, textAlign: "right", fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.ink, opacity: eo(f, 10, 8) }}>SYLAS · GAME 4 · 20:18</div>
      <div style={{ position: "absolute", left: 1130, width: 470, top: 785, textAlign: "left", fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.ink, opacity: eo(f, Math.min(tGa, 20), 8) }}>GALIO · GAME 5 · 28:51 · AT 2-2</div>
      <div style={{ position: "absolute", left: 460, width: 1000, top: 26, textAlign: "center", opacity: eo(f, 0, 8) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 54, letterSpacing: 3, color: JX.ink }}>FAKER'S FIGHTS · 2024 FINAL</div>
        <div style={{ fontFamily: INTER, fontWeight: 700, fontSize: 22, color: JX.mute, opacity: eo(f, Math.min(tSame, 10), 8) }}>T1'S CHANCE TO WIN, BEFORE AND AFTER · SAME MODEL AS THE LOS RATONES PART</div></div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, 4, 8) }}>
        <rect x={(XL + XR) / 2 - 34} y={Y1 - 20} width={68} height={Y0 - Y1 + 40} fill="rgba(255,255,255,0.04)" />
        {[50, 60, 70, 80, 90, 100].map((p) => <g key={p}><line x1={(XL + XR) / 2 - 22} x2={(XL + XR) / 2 + 22} y1={vy(p)} y2={vy(p)} stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
          <text x={(XL + XR) / 2} y={vy(p) - 8} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={16} fill={JX.mute}>{p}%</text></g>)}
        <text x={(XL + XR) / 2} y={Y0 + 50} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={22} fill={JX.ink}>T1 WIN CHANCE</text>
        <Side at={Math.max(tSy, 14)} x={XL} b={67} a={75} col="#C9CDD2" dir="l" />
        <Side at={tGa} x={XR} b={61} a={91} col={JX.gold} dir="r" />
      </svg>
      <Subs show={sub} ids={["C2n"]} texts={CC.texts} clock={CC} />
    </AbsoluteFill>
  );
};
