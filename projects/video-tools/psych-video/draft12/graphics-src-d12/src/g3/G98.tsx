// Draft 9.7 graphics (6 Dec 2026): ay's notes on draft 9.6 (AY-NOTES-DRAFT9-6.md N1-N57). Standing rules from that
// message (RULES.md): the League video's graph look (dark grey vignette, condensed white type, outlined bars, white dots,
// teal/red accents, dashed reference lines with a label), short titles with NO explanation text under them, arrows with
// +N between values, nothing covering data. REFS (opened while building, saved in draft-v9/v97/refs/): frames of our own
// League video "I Ranked 527 League Pros" (final 1080p): league_9m52s.jpg (white-dot scatter, teal ring + boxed label,
// dashed line "ONLY 15 PLAYERS ABOVE +12"), league_3m52s.jpg (outlined Elo bars, big numbers above, +2 / −2 in teal/red,
// labels under the baseline), league_8m16s.jpg + 8m24s (CLUTCH OR LUCK, used as footage for C1).
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, staticFile, useCurrentFrame } from "remotion";
import { JX, INTER, OSW, Face } from "./jx";
import { Subs, clamp, BEBAS } from "./lk";
import { voClock9, BoxTitle } from "./P9";
import { JxGround } from "./G99";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const safe = (c: ReturnType<typeof voClock9>) => (i: number, t: string, n = 1) => { try { return c.wa(i, t, n); } catch { return 99999; } };
const TEAL = "#3FD0B5", RED = "#E5484D", WHITE = "#F2F2EE", GREYT = "#9AA1AB", BAR = "#26272B";

/** the League video's ground: dark grey with a soft vignette (league_3m52s / 9m52s) */
export const LgBg: React.FC = () => (
  <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 70% at 50% 45%, #2A2B2F 0%, #1B1C1F 60%, #111214 100%)" }} />
);
/** title top left, condensed white, no sub (ay 9.6 N34: "no one's reading all of that") */
const LgTitle: React.FC<{ t: string; o: number; x?: number; y?: number; size?: number }> = ({ t, o, x = 120, y = 62, size = 84 }) => (
  <div style={{ position: "absolute", left: x, top: y, fontFamily: BEBAS, fontSize: size, letterSpacing: 2, color: WHITE, lineHeight: 1, opacity: o, whiteSpace: "nowrap" }}>{t}</div>
);
const Lbl: React.FC<{ x: number; y: number; w?: number; o?: number; size?: number; col?: string; align?: "left" | "right" | "center"; children: React.ReactNode }> = ({ x, y, w = 400, o = 1, size = 44, col = WHITE, align = "center", children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: align, opacity: o, fontFamily: BEBAS, fontSize: size, letterSpacing: 1.5, color: col, lineHeight: 1, whiteSpace: "nowrap" }}>{children}</div>
);
/** boxed dot label as in league_9m52s ("RULER (+18.2)") */
const DotTag: React.FC<{ x: number; y: number; o: number; col?: string; children: React.ReactNode }> = ({ x, y, o, col = WHITE, children }) => (
  <div style={{ position: "absolute", left: x - 300, width: 600, top: y, textAlign: "center", opacity: o }}>
    <span style={{ display: "inline-block", background: "rgba(17,18,20,0.85)", padding: "4px 12px", fontFamily: BEBAS, fontSize: 40, letterSpacing: 1.5, color: col }}>{children}</span></div>
);
const Ring: React.FC<{ x: number; y: number; col: string; o: number; r?: number }> = ({ x, y, col, o, r = 16 }) => (
  <g opacity={o}><circle cx={x} cy={y} r={r + 10} fill="none" stroke={col} strokeWidth={4} /><circle cx={x} cy={y} r={r * 0.75} fill={col} /></g>
);

/* ===== [PR] Chovy's lane: his normal vs the Worlds 2026 final (ay N10: "his normal pressure vs what he put on knight";
 * N11: no head-to-head side-by-side, both sides mirror each other, so only Chovy's own numbers).
 * REF: league_3m52s.jpg (outlined bars from one baseline, the number above each bar, a teal +N / red −N beside it,
 * grey labels under the baseline). Ours: three pairs (CS, GOLD, XP at 15), NORMAL = outlined bar up, FINAL = red bar down,
 * the drop in red between them. Data: models-v3/c26_laning_mids.txt (Oracle's Elixir at 15, 2023-26 major games: CS +8.9,
 * gold +293, XP +269; final vs knight, 4 games: CS −2.0, gold −520, XP −272). */
const CPR = voClock9(["PR"]);
export const G98_PR_DUR = CPR.dur + 15;
export const FinalPressure: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CPR);
  const head = eo(f, 0, 8);
  const tN = [w(0, "nine"), w(0, "three"), w(0, "two")], tF = [w(0, "two", 2), w(0, "five"), w(0, "three", 2)], tFin = w(0, "final");
  const P = [
    { lab: "CS", n: 8.9, fv: -2.0, s: 260 / 9, nt: "+8.9", ft: "−2.0", d: "−10.9" },
    { lab: "GOLD", n: 293, fv: -520, s: 260 / 520, nt: "+293", ft: "−520", d: "−813" },
    { lab: "XP", n: 269, fv: -272, s: 260 / 272, nt: "+269", ft: "−272", d: "−541" },
  ];
  const BY = 560, BW = 150;
  return (
    <AbsoluteFill>
      {/* 9.8 restyle (ay 11:12: pro refs only). REF: Jxmy eatF7QHwga4 g08 "WINS CONTRIBUTED" pill bars
          (video-research/jxmy-graphs/videos/eatF7QHwga4/graphs/g08_vbar-compare_wins-contributed/frames): light title box,
          tall pills rounded at the far end, colour fading toward the base, the big number at the bar's end. Layout kept. */}
      <JxGround />
      <BoxTitle t="CHOVY AT 15 MINUTES" o={head} cx={960} y={28} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={200} x2={1720} y1={BY} y2={BY} stroke={WHITE} strokeWidth={4} opacity={head} />
      </svg>
      {P.map((p, i) => {
        const cx = 420 + i * 540;
        const gN = io(f, Math.min(tN[i], w(0, "normally") + i * 6), 14), gF = io(f, tF[i], 14), hN = p.n * p.s * gN, hF = -p.fv * p.s * gF;  // QA T4: normal bars rise on "normally", numbers on their words
        return (
          <React.Fragment key={p.lab}>
            <div style={{ position: "absolute", left: cx - BW - 20, top: BY - hN, width: BW, height: hN, borderRadius: `${Math.min(BW / 2, hN)}px ${Math.min(BW / 2, hN)}px 0 0`, background: "linear-gradient(180deg, #D9DBDE 0%, #A9ADB3cc 40%, #6E737A44 100%)", opacity: gN > 0 ? 1 : 0 }} />
            <Lbl x={cx - BW - 20 - 100} y={BY - hN - 92} w={BW + 200} size={84} o={eo(f, tN[i] + 6, 8)}>{p.nt}</Lbl>
            <div style={{ position: "absolute", left: cx + 20, top: BY, width: BW, height: hF, borderRadius: `0 0 ${Math.min(BW / 2, hF)}px ${Math.min(BW / 2, hF)}px`, background: `linear-gradient(0deg, ${RED} 0%, ${RED}cc 40%, ${RED}33 100%)`, opacity: gF > 0 ? 1 : 0 }} />
            <Lbl x={cx + 20 - 100} y={BY + hF + 12} w={BW + 200} size={84} col={RED} o={eo(f, tF[i] + 6, 8)}>{p.ft}</Lbl>
            {/* the drop, as in the ref's red −N beside the bar */}
            <Lbl x={cx - 200} y={960} w={400} size={64} col={GREYT} o={head}>{p.lab}<span style={{ color: RED, opacity: eo(f, tF[i] + 14, 8) }}>{"  "}{p.d}</span></Lbl>
          </React.Fragment>
        );
      })}
      {/* key (two words, the ref's UNDERDOG / FAVOURITE labels) */}
      <div style={{ position: "absolute", right: 120, top: 150, display: "flex", gap: 40, alignItems: "center", opacity: head }}>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 12, fontFamily: BEBAS, fontSize: 40, color: WHITE }}><span style={{ width: 28, height: 28, borderRadius: 14, background: "#C9CCD0" }} />NORMAL</span>
        <span style={{ display: "inline-flex", alignItems: "center", gap: 12, fontFamily: BEBAS, fontSize: 40, color: RED, opacity: eo(f, tFin, 8) }}><span style={{ width: 28, height: 28, borderRadius: 14, background: RED }} />FINAL VS KNIGHT</span>
      </div>
      <Subs show={sub} ids={["PR"]} texts={CPR.texts} clock={CPR} />
    </AbsoluteFill>
  );
};

/* ===== [CS1] CS a minute, every major mid since 2023 (ay N13: "the League video's dotted graph with Chovy at the top";
 * N14: semifinal and final 7.7). REF: league_9m52s.jpg (white dots on a dark vignette, vertical axis label on the left,
 * big axis numbers, teal ring + boxed label for the narrated player, a dashed line with its label at the right end).
 * Ours: 34 mids (x = games, y = CS a minute), Chovy teal on top on "nobody", a dashed AVERAGE line, then on "semifinal" a
 * red ring drops from Chovy's dot to 7.7, below every mid on the chart. Data: models-v3/c28_mid_cspm_2023_26.csv
 * (Leaguepedia, LCK/LPL/LEC/LCS/Worlds/MSI, 150+ games); Worlds 2026 semifinal 7.68, final 7.72 (c26 file, c28 note). */
const CC = voClock9(["CS1"]);
export const G98_CS1_DUR = CC.dur + 15;
const MIDS: [string, number, number][] = [["Chovy", 534, 9.53], ["Clozer", 370, 9.43], ["Jojopyun", 306, 9.2], ["Quid", 188, 9.16], ["Zeka", 495, 9.15], ["Ucal", 309, 9.13], ["Humanoid", 285, 9.07], ["Jackies", 188, 9.03], ["haichao", 236, 9.01], ["BuLLDoG", 320, 9.0], ["Vladi", 170, 8.96], ["APA", 164, 8.93], ["Bdd", 466, 8.92], ["Tangyuan", 240, 8.91], ["kyeahoo", 232, 8.88], ["Caps", 422, 8.86], ["knight", 613, 8.82], ["ShowMaker", 486, 8.82], ["Angel", 248, 8.81], ["Shanks", 486, 8.77], ["Scout", 450, 8.76], ["Creme", 550, 8.75], ["Faker", 604, 8.71], ["HongQ", 172, 8.69], ["VicLa", 316, 8.69], ["Karis", 395, 8.68], ["Quad", 154, 8.65], ["nuc", 265, 8.64], ["Palafox", 157, 8.62], ["Rookie", 459, 8.59], ["FoFo", 188, 8.58], ["Care", 370, 8.54], ["Xiaohu", 488, 8.53], ["Yagao", 262, 8.19]];
export const MidCsDots: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CC);
  const head = eo(f, 0, 8);
  const tDots = w(0, "thirty"), tCh = w(0, "nobody"), tSf = w(0, "semifinal"), tSev = w(0, "seven");
  const L = 470, R = 1700, T = 130, B = 916, Y0 = 7.4, Y1 = 9.8, X0 = 100, X1 = 660;
  const X = (g: number) => L + ((g - X0) / (X1 - X0)) * (R - L), Y = (v: number) => B - ((v - Y0) / (Y1 - Y0)) * (B - T);
  const ch = MIDS[0], drop = io(f, tSf, 26), sfY = Y(ch[2]) + (Y(7.7) - Y(ch[2])) * drop;
  return (
    <AbsoluteFill>
      <LgBg />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={L - 20} x2={L - 20} y1={T - 60} y2={B + 20} stroke={WHITE} strokeWidth={3} opacity={head} />
        {[8, 8.5, 9, 9.5].map((v) => <text key={v} x={L - 44} y={Y(v) + 22} textAnchor="end" fontFamily={BEBAS} fontSize={64} fill={WHITE} opacity={head}>{v.toFixed(1)}</text>)}
        <line x1={L - 20} x2={R + 20} y1={B + 20} y2={B + 20} stroke={WHITE} strokeWidth={3} opacity={head} />
        {[200, 400, 600].map((g) => <text key={g} x={X(g)} y={B + 66} textAnchor="middle" fontFamily={BEBAS} fontSize={40} fill={WHITE} opacity={head}>{g}</text>)}
        <text x={(L + R) / 2} y={B + 118} textAnchor="middle" fontFamily={BEBAS} fontSize={34} letterSpacing={2} fill={WHITE} fillOpacity={0.7} opacity={head}>GAMES PLAYED</text>
        <line x1={L} x2={R} y1={Y(8.82)} y2={Y(8.82)} stroke={WHITE} strokeOpacity={0.6} strokeWidth={3} strokeDasharray="16 12" opacity={eo(f, tDots + 10, 10)} />
        {MIDS.slice(1).map((m, i) => <circle key={m[0]} cx={X(m[1])} cy={Y(m[2])} r={12} fill="none" stroke="#4C93D6" strokeWidth={3.5} opacity={eo(f, tDots + (i % 12) * 1.2, 8)} />)}
        <circle cx={X(ch[1])} cy={Y(ch[2])} r={15} fill="none" stroke="#D9A43A" strokeWidth={4.5} opacity={eo(f, tCh, 8)} />
        {drop > 0 && <line x1={X(ch[1])} x2={X(ch[1])} y1={Y(ch[2]) + 30} y2={sfY - 30} stroke="rgba(255,255,255,0.45)" strokeWidth={3} strokeDasharray="8 10" />}
        {drop > 0 && <circle cx={X(ch[1])} cy={sfY} r={15} fill="none" stroke={RED} strokeWidth={4.5} />}
      </svg>
      <div style={{ position: "absolute", left: 150, top: 540, transform: "translate(-50%, -50%) rotate(-90deg)", fontFamily: BEBAS, fontSize: 44, letterSpacing: 2, color: WHITE, opacity: head, whiteSpace: "nowrap" }}>CS PER MINUTE, MAJOR MIDS SINCE 2023</div>
      <Lbl x={R - 420} y={Y(8.82) - 58} w={420} size={40} align="right" o={eo(f, tDots + 10, 10)}>AVERAGE MID (8.8)</Lbl>
      <div style={{ position: "absolute", left: X(ch[1]) + 26, top: Y(ch[2]) - 30, opacity: eo(f, tCh, 8), fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 30, color: WHITE, lineHeight: 1.1, whiteSpace: "nowrap" }}>CHOVY<br />9.5 CS A MINUTE</div>
      <div style={{ position: "absolute", left: X(ch[1]) + 26, top: sfY - 30, opacity: eo(f, tSev, 8), fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 30, color: RED, lineHeight: 1.1, whiteSpace: "nowrap" }}>SEMIFINAL + FINAL<br />7.7 CS A MINUTE</div>
      <Subs show={sub} ids={["CS1"]} texts={CC.texts} clock={CC} />
    </AbsoluteFill>
  );
};

/* ===== [17b] the 2002 study, golf half (ay N17: two football studies looked biased). Beilock, Carr, MacMahon & Starkes
 * (2002), J Exp Psych: Applied 8(1), experiment 1: experienced golfers putted worse when told to attend to their swing than
 * when doing a second task (distracted). Layout kept from ConesV2 (ref L11: Jxmy WyYOm44eQyI g08 court diagram, thin lines,
 * tokens, gold dotted path): two greens side by side, both balls leave on "putt"; the focused ball stops short and slides
 * past the hole, the distracted one drops in. WORSE lands on "worse". Times are not measured, only the order. */
const C17 = voClock9(["17b"]);
export const G98_17B_DUR = C17.dur + 20;
export const GolfPutt: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C17);
  const t0 = w(0, "putt"), tW = w(0, "worse"), tD = w(0, "distracted");
  const yr = eo(f, w(0, "2002"), 8), exp = eo(f, w(0, "experienced"), 8), gol = eo(f, w(0, "golfers"), 8), green = eo(f, 0, 6);
  const HY = 330, BY0 = 880;
  const lanes = [
    { cx: 560, lab: "FOCUSED ON THEIR SWING", miss: true, lo: eo(f, w(0, "swing"), 8) },
    { cx: 1360, lab: "DISTRACTED", miss: false, lo: eo(f, tD, 8) },
  ];
  const worse = eo(f, tW, 8);
  return (
    <AbsoluteFill style={{ background: "#121312" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 54, textAlign: "center", fontFamily: BEBAS, fontSize: 80, letterSpacing: 2, color: WHITE, lineHeight: 1 }}>
        <span style={{ opacity: yr, color: JX.gold }}>2002</span><span style={{ opacity: exp }}>: EXPERIENCED</span><span style={{ opacity: gol }}> GOLFERS</span>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {lanes.map((L, i) => {
          const p = interpolate(f, [t0, t0 + (L.miss ? 70 : 60)], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
          const tx = L.miss ? L.cx + 70 * Math.max(0, (p - 0.6) / 0.4) : L.cx;
          const ty = L.miss ? BY0 - (BY0 - HY + 40) * p : BY0 - (BY0 - HY) * p;
          const inHole = !L.miss && p >= 0.999;
          return (
            <g key={i}>
              <g opacity={green}>
                <ellipse cx={L.cx} cy={600} rx={300} ry={390} fill="#2F6B3A" stroke="#7FB36E" strokeWidth={4} />
                <ellipse cx={L.cx} cy={HY} rx={22} ry={14} fill="#0B0D0B" />
                <line x1={L.cx + 4} x2={L.cx + 4} y1={HY - 150} y2={HY} stroke="#EDEDE6" strokeWidth={5} />
                <path d={`M ${L.cx + 6} ${HY - 150} L ${L.cx + 76} ${HY - 128} L ${L.cx + 6} ${HY - 106} Z`} fill={L.miss ? RED : JX.gold} />
              </g>
              {p > 0 && <path d={`M ${L.cx} ${BY0} L ${tx} ${ty}`} stroke={JX.gold} strokeWidth={7} strokeDasharray="2 14" strokeLinecap="round" fill="none" />}
              {!inHole && <circle cx={tx} cy={ty} r={20} fill="#F7F7F2" stroke={L.miss && worse > 0 ? RED : "#0E0F0F"} strokeWidth={L.miss && worse > 0 ? 6 : 2} opacity={green} />}
              {inHole && <ellipse cx={L.cx} cy={HY} rx={22} ry={14} fill="#0B0D0B" stroke={JX.gold} strokeWidth={5} />}
            </g>);
        })}
      </svg>
      {lanes.map((L, i) => (
        <div key={i} style={{ position: "absolute", left: L.cx - 400, width: 800, top: 1000, textAlign: "center", opacity: L.lo, fontFamily: BEBAS, fontSize: 56, letterSpacing: 1.5, color: WHITE }}>{L.lab}</div>
      ))}
      <div style={{ position: "absolute", left: 160, width: 400, top: 160, textAlign: "center", opacity: worse, fontFamily: BEBAS, fontSize: 80, color: RED, lineHeight: 1 }}>WORSE</div>
      <Subs show={sub} ids={["17b"]} texts={C17.texts} clock={C17} />
    </AbsoluteFill>
  );
};

/* ===== [F4-F5] fearless and big favourites (ay N48: a Fearless segment, before vs after, which teams got better or worse).
 * REF: league_3m52s.jpg (two outlined bars on one baseline, big numbers above, labels under, a teal/red +N beside).
 * Ours F4: BEFORE FEARLESS vs FEARLESS, % of 80%+ favourites that lost a best of five, a dashed tick on each bar for what
 * Elo expected, the +6 between them; Gen.G vs KT chip on "like". F5: three teams, series won above Elo per 10, before ->
 * fearless with an arrow and the change. Data: models-v3/c29_fearless_bo5.txt (base.series(), 2021-24: 72 series, 16.7%
 * lost vs 13.6% expected; 2025-26: 96 series, 22.9% vs 11.8%; KT −2.67 -> +0.42, G2 −0.27 -> +1.47, T1 +1.27 -> +0.16). */
const CF = voClock9(["F4", "F5"]);
export const G98_F4_DUR = CF.dur + 15;
export const FearlessFavs: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CF);
  const head = eo(f, 0, 8);
  const tB = w(0, "before"), tS = w(0, "since"), tE = w(0, "twice"), tG = w(0, "like"), t5 = CF.starts[1];
  const out = io(f, t5 - 6, 12);
  const BY = 900, S = 2000;
  const bars = [
    { x: 520, lab: "BEFORE FEARLESS", v: 0.167, e: 0.136, t: tB, txt: "1 IN 6" },
    { x: 1100, lab: "FEARLESS", v: 0.229, e: 0.118, t: tS, txt: "1 IN 4" },
  ];
  const teams = [
    { logo: "KT_Rolster.png", n: "KT", a: -2.7, b: 0.4, d: "+3.1", t: w(1, "kt") },
    { logo: "G2_Esports.png", n: "G2", a: -0.3, b: 1.5, d: "+1.7", t: w(1, "g2") },
    { logo: "T1.png", n: "T1", a: 1.3, b: 0.2, d: "−1.1", t: w(1, "t1") },
  ];
  const TX0 = 760, TX1 = 1420, TS = 90;
  return (
    <AbsoluteFill>
      <LgBg />
      <div style={{ opacity: 1 - out }}>
        <LgTitle t="BIG FAVOURITES THAT LOST" o={head} />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}><line x1={300} x2={1620} y1={BY} y2={BY} stroke={WHITE} strokeWidth={4} opacity={head} /></svg>
        {bars.map((b, i) => {
          const g = i ? io(f, b.t, 16) : io(f, Math.min(b.t, w(0, "change")), 60), h = b.v * S * g, he = b.e * S;  // QA T4: the 2021-24 bar rises on "compared", its number on "before"
          return (
            <React.Fragment key={i}>
              <div style={{ position: "absolute", left: b.x, top: BY - h, width: 300, height: h, border: `4px solid ${i ? RED : WHITE}`, borderBottom: "none", background: i ? "rgba(229,72,77,0.25)" : BAR, boxSizing: "border-box", opacity: g > 0 ? 1 : 0 }} />
              <Lbl x={b.x - 100} y={BY - h - 120} w={500} size={110} col={i ? RED : WHITE} o={eo(f, b.t + 8, 8)}>{Math.round(b.v * 100)}%</Lbl>
              <Lbl x={b.x - 100} y={BY - h - 168} w={500} size={44} col={GREYT} o={eo(f, b.t + 8, 8)}>{b.txt}</Lbl>
              <div style={{ position: "absolute", left: b.x - 30, top: BY - he, width: 360, borderTop: `4px dashed ${WHITE}`, opacity: 0.85 * eo(f, tE, 8) }} />
              <Lbl x={b.x - 100} y={BY + 26} w={500} size={52} col={GREYT} o={head}>{b.lab}</Lbl>
            </React.Fragment>);
        })}
        <Lbl x={1440} y={BY - 0.118 * S - 26} w={400} size={40} align="left" o={eo(f, tE, 8)}>ELO EXPECTED</Lbl>
        <div style={{ position: "absolute", left: 120, top: 190, opacity: eo(f, tG, 8) }}>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 16, background: "rgba(17,18,20,0.85)", padding: "8px 18px" }}>
            <Img src={staticFile("logos/GenG.png")} style={{ width: 54, height: 54, objectFit: "contain" }} />
            <span style={{ fontFamily: BEBAS, fontSize: 46, color: WHITE }}>WORLDS 2025: GEN.G 1-3 KT</span>
            <Img src={staticFile("logos/KT_Rolster.png")} style={{ width: 54, height: 54, objectFit: "contain" }} /></span></div>
      </div>
      <div style={{ opacity: out }}>
        <LgTitle t="BEST OF FIVES WON ABOVE ELO, PER 10" o={1} />
        <Lbl x={TX0 - 200} y={200} w={400} size={48} col={GREYT}>2021-24</Lbl>
        <Lbl x={TX1 - 200} y={200} w={400} size={48} col={GREYT}>FEARLESS</Lbl>
        {teams.map((tm, i) => {
          const y = 340 + i * 230, o = eo(f, tm.t, 8), g = io(f, tm.t + 6, 16), up = tm.b > tm.a;
          const fmt = (v: number) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(1)}`;
          return (
            <div key={tm.n} style={{ opacity: o }}>
              <Img src={staticFile("logos/" + tm.logo)} style={{ position: "absolute", left: 300, top: y - 10, width: 120, height: 120, objectFit: "contain" }} />
              <Lbl x={TX0 - 200} y={y} w={400} size={100}>{fmt(tm.a)}</Lbl>
              <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
                <line x1={TX0 + 150} x2={TX0 + 150 + (TX1 - TX0 - 300) * g} y1={y + 50} y2={y + 50} stroke={up ? TEAL : RED} strokeWidth={6} />
                {g > 0.95 && <path d="M 0 -14 L 24 0 L 0 14 Z" fill={up ? TEAL : RED} transform={`translate(${TX1 - 150} ${y + 50})`} />}
              </svg>
              <Lbl x={TX1 - 200} y={y} w={400} size={100} col={up ? TEAL : RED} o={g}>{fmt(tm.b)}</Lbl>
              <Lbl x={(TX0 + TX1) / 2 - 150} y={y - 20} w={300} size={46} col={up ? TEAL : RED} o={g}>{tm.d}</Lbl>
            </div>);
        })}
      </div>
      <Subs show={sub} ids={["F4", "F5"]} texts={CF.texts} clock={CF} />
    </AbsoluteFill>
  );
};

/* ===== [C6] the mids at Worlds 2026 by age (ay N54: "8th best but oldest in the tournament, Unc still cooking"; ay says
 * the joke, no text for it). REF: league_9m52s.jpg (white dots, teal ring + boxed label, big axis numbers). Ours: 19 mids,
 * x = age on 14 Nov 2026, y = Worlds 2026 rating (c16b); Faker teal far right on "oldest", knight labelled on "knight".
 * Data: models-v3/c30_worlds2026_mid_ages.csv (birthdates from Leaguepedia Players table). */
const C6 = voClock9(["C6"]);
export const G98_C6_DUR = C6.dur + 15;
const AGES: [string, number, number][] = [["Faker", 30.52, 0.5], ["Rookie", 29.68, 0.34], ["Caps", 26.99, 0.13], ["knight", 26.48, 0.74], ["ShowMaker", 26.31, 0.35], ["Chovy", 25.7, 0.34], ["Shanks", 25.51, 0.24], ["Zeka", 23.96, 0.36], ["Tutsz", 23.91, -0.06], ["Pout", 23.12, 0.11], ["Creme", 22.92, 0.29], ["Feisty", 22.9, 0.2], ["Quid", 22.55, -0.01], ["Jojopyun", 22.12, -0.16], ["Saint", 21.87, 0.15], ["Loki", 21.64, -0.1], ["kyeahoo", 21.25, 0.38], ["Chika", 20.8, 0.13], ["Dire", 19.98, 0.22]];
export const MidAges: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C6);
  const head = eo(f, 0, 8);
  const tD = Math.min(w(0, "worlds", 2), 20), tKn = w(0, "knight"), tOld = w(0, "oldest");
  const L = 360, R = 1720, T = 220, B = 900;
  const X = (a: number) => L + ((a - 19) / (31.5 - 19)) * (R - L), Y = (v: number) => B - ((v + 0.3) / (0.9 + 0.3)) * (B - T);
  const fk = AGES[0], kn = AGES[3];
  return (
    <AbsoluteFill>
      <LgBg />
      <LgTitle t="MIDS AT WORLDS 2026" o={head} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={L - 20} x2={R} y1={B + 20} y2={B + 20} stroke={WHITE} strokeWidth={3} opacity={head} />
        {[20, 22, 24, 26, 28, 30].map((a) => <text key={a} x={X(a)} y={B + 90} textAnchor="middle" fontFamily={BEBAS} fontSize={60} fill={WHITE} opacity={head}>{a}</text>)}
        {AGES.slice(1).map((m, i) => i === 2 ? null : <circle key={m[0]} cx={X(m[1])} cy={Y(m[2])} r={11} fill="#D8D8D4" fillOpacity={0.8} opacity={eo(f, tD + i * 1.5, 8)} />)}
        <Ring x={X(kn[1])} y={Y(kn[2])} col={WHITE} o={eo(f, Math.min(tKn, tD + 30), 8)} r={12} />
        <Ring x={X(fk[1])} y={Y(fk[2])} col={TEAL} o={eo(f, Math.min(tOld, tD + 20), 8)} />
      </svg>
      <Lbl x={X(25) - 200} y={B + 140} w={400} size={44} col={GREYT} o={head}>AGE</Lbl>
      <div style={{ position: "absolute", left: 150, top: 560, transform: "translate(-50%, -50%) rotate(-90deg)", fontFamily: BEBAS, fontSize: 44, letterSpacing: 2, color: WHITE, opacity: head, whiteSpace: "nowrap" }}>HOW WELL THEY PLAYED AT WORLDS</div>
      <DotTag x={X(kn[1])} y={Y(kn[2]) - 90} o={eo(f, tKn, 8)}>KNIGHT</DotTag>
      <DotTag x={X(fk[1]) - 60} y={Y(fk[2]) - 96} o={eo(f, Math.min(tOld, tD + 20), 8)} col={TEAL}>FAKER (30)</DotTag>
      <Subs show={sub} ids={["C6"]} texts={C6.texts} clock={C6} />
    </AbsoluteFill>
  );
};

/* ===== [C1] ay N49: "don't make a new graphic, show my old clutch graph from the last video, circle Bin and Faker".
 * The footage IS our League video (final 1080p, 8:16-8:28.3, ends before the cut at 8:28.37, the CLUTCH OR LUCK frame that holds, league_8m24s ref),
 * frozen on its last frame; circles draw on (stroke from 0 to full) on "these two": Bin at (1080, 485), Faker at (1836, 546)
 * in the 1080p frame (rings of r 125 around dot + label). File: public/v97/league_clutch_8m16-8m28.3.mp4. */
const CC1 = voClock9(["C1r"]);  // draft 12: C1r is the line voiced (per ten big series + the bridge into the two plays)
export const G98_C1_DUR = Math.round(19 * 30);
export const ClutchCircles: React.FC<{ sub?: boolean }> = () => {
  const tCirc = safe(CC1)(0, "these");
  const f = useCurrentFrame();
  // 9.9 sweep (penguin pace: the frozen frame sat 10 s before "these two"): Bin's ring draws on "Bin", Faker's on "seventh"
  const d1 = io(f, Math.min(safe(CC1)(0, "bin"), tCirc), 14), d2 = io(f, Math.min(safe(CC1)(0, "seventh"), tCirc + 8), 14);
  const C = 2 * Math.PI * 125;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <OffthreadVideo src={staticFile("v97/league_clutch_8m16-8m28.3.mp4")} muted />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <circle cx={1165} cy={490} r={125} fill="none" stroke={JX.gold} strokeWidth={8} strokeDasharray={`${C * d1} ${C}`} transform="rotate(-90 1165 490)" />
        <circle cx={1755} cy={548} r={125} fill="none" stroke={JX.gold} strokeWidth={8} strokeDasharray={`${C * d2} ${C}`} transform="rotate(-90 1755 548)" />
      </svg>
      {/* fix list A11 (10 Dec): the old video's measure line was cut off at the left edge ("ERIES WON ABOVE EXPECTED");
          painted over with the ground colour and written again inside the frame */}
      <div style={{ position: "absolute", left: 0, top: 294, width: 920, height: 66, background: "linear-gradient(90deg, #0A0B13 0%, #0E1119 30%, #11141D 60%, #131521 80%, #131521 92%, rgba(19,21,33,0) 100%)" }} />
      <div style={{ position: "absolute", left: 70, top: 300, fontFamily: OSW, fontWeight: 600, fontSize: 46, letterSpacing: 1, color: "#E8E8EC", whiteSpace: "nowrap", lineHeight: 1.1 }}>SERIES WON ABOVE EXPECTED, PER 10</div>
      {/* checker NUMBER flag (draft 11): rank 7 and the 248 series were said but never shown */}
      <div style={{ position: "absolute", left: 1690 - 220, width: 440, top: 548 + 140, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.gold, opacity: eo(f, safe(CC1)(0, "two", 1), 8) }}>7TH · 248 BIG SERIES</div>
    </AbsoluteFill>
  );
};
void Face;

/* ===== [C4s] the taper study (ay N53: the Harvard study didn't link to Faker's Rengar; use a peaking / taper study).
 * Same paper-card grammar as StudyCard (REF: Jxmy E-F0qcmdWRA x03 1:27, sources-quotes/refs/
 * jxmy-E-F0-x03-1m27.0-paper-title.jpg: citation page, a marker sweeps the key words). Source: Bosquet L, Montpetit J,
 * Arvisais D, Mujika I (2007). Effects of tapering on performance: a meta-analysis. Med Sci Sports Exerc 39(8):1358-65
 * (PubMed 17762369): best taper about 2 weeks, training volume cut 41-60%, intensity kept. Then two outlined bars
 * (TRAINING, PERFORMANCE) in the League look. */
const CT = voClock9(["C4s"]);
export const G98_C4S_DUR = CT.dur + 15;
export const TaperCard: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CT);
  const tR = w(0, "review"), tCut = w(0, "cut"), tWk = w(0, "two"), tBet = w(0, "better"), tRest = w(0, "resting");
  const up = io(f, Math.min(tR, 10), 16), out = io(f, tCut + 10, 14);
  const sweep = interpolate(f, [tR + 8, tR + 32], [0, 100], clamp);
  const SERIF = "Liberation Serif, Georgia, Times New Roman, serif", SANS = "Liberation Sans, Arial, Helvetica, sans-serif";
  const BY = 860, gT = io(f, tCut + 14, 18), gP = io(f, tBet, 18);
  return (
    <AbsoluteFill>
      <LgBg />
      <div style={{ position: "absolute", left: 360, top: 250, width: 1200, height: 520, background: "#FFFFFF", opacity: up * (1 - out), transform: `translateY(${(1 - up) * 200 - out * 120}px)` }}>
        <div style={{ position: "absolute", left: 90, right: 90, top: 80, fontFamily: SANS, fontSize: 26, color: "#6B6B66" }}>Medicine &amp; Science in Sports &amp; Exercise, 2007</div>
        <div style={{ position: "absolute", left: 90, right: 90, top: 140, fontFamily: SERIF, fontWeight: 700, fontSize: 64, lineHeight: 1.18, color: "#151515" }}>
          <span style={{ backgroundImage: `linear-gradient(90deg, ${JX.gold} ${sweep}%, transparent ${sweep}%)`, padding: "0 4px" }}>Effects of tapering on performance:</span> a meta-analysis</div>
        <div style={{ position: "absolute", left: 90, right: 90, top: 390, fontFamily: SERIF, fontStyle: "italic", fontSize: 34, color: "#33332F" }}>Bosquet, Montpetit, Arvisais &amp; Mujika</div>
      </div>
      <div style={{ opacity: out }}>
        <LgTitle t="THE LAST TWO WEEKS" o={eo(f, tWk, 8) * out} />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}><line x1={420} x2={1500} y1={BY} y2={BY} stroke={WHITE} strokeWidth={4} /></svg>
        {[{ x: 600, lab: "TRAINING", h: 480 - 240 * gT, col: WHITE, v: gT > 0.5 ? "ABOUT HALF" : "", vc: RED }, { x: 1050, lab: "PERFORMANCE", h: 300 + 60 * gP, col: gP > 0.5 ? TEAL : WHITE, v: gP > 0.5 ? "BETTER" : "", vc: TEAL }].map((b) => (
          <React.Fragment key={b.lab}>
            <div style={{ position: "absolute", left: b.x, top: BY - b.h, width: 270, height: b.h, border: `4px solid ${b.col}`, borderBottom: "none", background: BAR, boxSizing: "border-box" }} />
            <Lbl x={b.x - 115} y={BY - b.h - 90} w={500} size={76} col={b.vc}>{b.v}</Lbl>
            <Lbl x={b.x - 115} y={BY + 26} w={500} size={52} col={GREYT}>{b.lab}</Lbl>
          </React.Fragment>))}
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 990, textAlign: "center", opacity: eo(f, tRest, 8) * 0 }} />
      <Subs show={sub} ids={["C4s"]} texts={CT.texts} clock={CT} />
    </AbsoluteFill>
  );
};

/* ===== [F3] scaling in deciders, rebuilt (ay 9.6 N46: "so cheap, kid graph, black background, no ref").
 * REF: league_3m52s.jpg (TEAM RATINGS (ELO): two outlined bars from one baseline, big number above each, a teal +2 / red −2
 * beside the bar, grey labels under the baseline, dark grey vignette). Ours: OTHER GAMES outlined bar up (+1.6 points of win
 * chance for out-scaling the enemy), DECIDERS red bar down (−3.5), the gap −5 in red between them on "less".
 * Same data as LAB-F3 (models-v3 PLAN9-DATA fearless deciders, scaling score from normal games). No new rows (rule). */
const CF3 = voClock9(["F3"]);
export const G98_F3_DUR = CF3.dur + 15;
export const ScalingDeciders98: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CF3);
  const head = eo(f, 0, 8);
  const tO = Math.min(w(0, "normal"), w(0, "save")), tD = w(0, "fearless"), tL = w(0, "less");  // QA T4: the other-games bar from "gave"
  const BY = 500, S = 100, BW = 240, xO = 620, xD = 1160;
  const gO = io(f, tO, 14), gD = io(f, tD, 14), hO = 1.6 * S * gO, hD = 3.5 * S * gD;
  return (
    <AbsoluteFill>
      <LgBg />
      <LgTitle t="WHAT OUT-SCALING IS WORTH" o={head} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={380} x2={1620} y1={BY} y2={BY} stroke={WHITE} strokeWidth={4} opacity={head} />
        {/* the gap: dashed from the top of OTHER GAMES across to the DECIDERS column, red arrow down */}
        <g opacity={eo(f, tL, 10)}>
          <line x1={xO + BW / 2} x2={xD + BW + 60} y1={BY - 1.6 * S} y2={BY - 1.6 * S} stroke={WHITE} strokeOpacity={0.6} strokeWidth={3} strokeDasharray="14 10" />
          <line x1={xD + BW + 60} x2={xD + BW + 60} y1={BY - 1.6 * S + 8} y2={BY + 3.5 * S * io(f, tL, 14) - 18} stroke={RED} strokeWidth={6} />
          <path d={`M ${xD + BW + 44} ${BY + 3.5 * S * io(f, tL, 14) - 24} L ${xD + BW + 60} ${BY + 3.5 * S * io(f, tL, 14) - 2} L ${xD + BW + 76} ${BY + 3.5 * S * io(f, tL, 14) - 24} Z`} fill={RED} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: xO, top: BY - hO, width: BW, height: hO, border: `4px solid ${WHITE}`, borderBottom: "none", background: BAR, boxSizing: "border-box", opacity: gO > 0 ? 1 : 0 }} />
      <Lbl x={xO - 90} y={BY - hO - 96} w={BW + 180} size={90} o={eo(f, tO + 6, 8)}>+1.6</Lbl>
      <div style={{ position: "absolute", left: xD, top: BY, width: BW, height: hD, border: `4px solid ${RED}`, borderTop: "none", background: "rgba(229,72,77,0.28)", boxSizing: "border-box", opacity: gD > 0 ? 1 : 0 }} />
      <Lbl x={xD - 90} y={BY + hD + 14} w={BW + 180} size={90} col={RED} o={eo(f, tD + 6, 8)}>−3.5</Lbl>
      <Lbl x={xD + BW + 90} y={BY + 40} w={200} size={110} col={RED} align="left" o={eo(f, tL + 8, 8)}>−5</Lbl>
      <Lbl x={xO - 90} y={BY + 26} w={BW + 180} size={52} col={GREYT} o={eo(f, tO, 8)}>OTHER GAMES</Lbl>
      <Lbl x={xD - 90} y={BY - 76} w={BW + 180} size={52} col={GREYT} o={eo(f, tD, 8)}>DECIDERS</Lbl>
      <Subs show={sub} ids={["F3"]} texts={CF3.texts} clock={CF3} />
    </AbsoluteFill>
  );
};

/* ===== [L30 -> 29] penalty numbers on a proper goal (ay 9.6 N31: "pitch looks cheap: proper goal + ball, better refs").
 * REF (PC batch D8, opened while building): Vox "World Cup penalty kicks, tracked" HAuwPue57Vs 2:48 (goal split by dotted
 * lines, each part tinted, spaced numbers inside the net, caption over the goal) and 2:53 (white goal, net mesh, green pitch,
 * goal line). Ours: the goal split in two, SCORE TO WIN (teal) / MISS AND YOU LOSE (red), 92% / 62% on their words, a real
 * ball on the spot. Data: Jordet & Hartman 2008 Figure 1 (positive 92%, negative 62% of shots scored). Clocked to line 29;
 * the cut list starts it from "when" (start = that time). */
const C30 = voClock9(["29"]);
export const G98_30_DUR = C30.dur + 15;
const Ball: React.FC<{ x: number; y: number; r: number; o: number }> = ({ x, y, r, o }) => {
  const pent = (cx: number, cy: number, rr: number, rot: number) => Array.from({ length: 5 }, (_, i) => {
    const a = rot + (i * 2 * Math.PI) / 5; return `${cx + rr * Math.sin(a)},${cy - rr * Math.cos(a)}`; }).join(" ");
  return (
    <g opacity={o}>
      <ellipse cx={x} cy={y + r * 0.95} rx={r * 1.1} ry={r * 0.28} fill="rgba(0,0,0,0.35)" />
      <circle cx={x} cy={y} r={r} fill="#F7F7F2" stroke="#1A1A1A" strokeWidth={2.5} />
      <polygon points={pent(x, y, r * 0.36, 0)} fill="#1A1A1A" />
      {[0, 1, 2, 3, 4].map((i) => { const a = (i * 2 * Math.PI) / 5, px = x + r * 0.86 * Math.sin(a), py = y - r * 0.86 * Math.cos(a);
        return <g key={i}><line x1={x + r * 0.36 * Math.sin(a)} y1={y - r * 0.36 * Math.cos(a)} x2={px} y2={py} stroke="#1A1A1A" strokeWidth={2} />
          <polygon points={pent(px, py, r * 0.2, a + Math.PI)} fill="#1A1A1A" /></g>; })}
    </g>
  );
};
export const PenaltyGoal98: React.FC<{ sub?: boolean; always?: boolean }> = ({ sub = true, always = false }) => {  // always: 9.9 (ay V17) the same goal under LAB-29
  const f = useCurrentFrame();
  const w = safe(C30);
  const tW = w(0, "when"), tWin = w(0, "win"), tN = w(0, "ninety"), tL = w(0, "lose"), tS = w(0, "sixty");
  const show = always ? 1 : eo(f, tW - 4, 10);
  const GL = 460, GR = 1460, GT = 250, GB = 760, MID = 960;
  const net: React.ReactNode[] = [];
  for (let x = GL + 25; x < GR; x += 25) net.push(<line key={"v" + x} x1={x} x2={x} y1={GT} y2={GB} stroke="#FFFFFF" strokeOpacity={0.16} strokeWidth={1.5} />);
  for (let y = GT + 25; y < GB; y += 25) net.push(<line key={"h" + y} x1={GL} x2={GR} y1={y} y2={y} stroke="#FFFFFF" strokeOpacity={0.16} strokeWidth={1.5} />);
  const half = (x0: number, col: string, t: number) => <rect x={x0} y={GT} width={MID - GL} height={GB - GT} fill={col} opacity={0.42 * eo(f, t, 10)} />;
  const num = (cx: number, txt: string, t: number, col: string) => (
    <div style={{ position: "absolute", left: cx - 250, width: 500, top: 410, textAlign: "center", fontFamily: BEBAS, fontSize: 190, letterSpacing: 10, color: WHITE, lineHeight: 1, opacity: eo(f, t, 8), transform: `scale(${0.9 + 0.1 * eo(f, t, 10)})`, textShadow: "0 4px 12px rgba(0,0,0,0.45)" }}>{txt}</div>);
  const cap = (cx: number, txt: string, t: number, col: string) => (
    <div style={{ position: "absolute", left: cx - 300, width: 600, top: 170, textAlign: "center", fontFamily: BEBAS, fontSize: 56, letterSpacing: 4, color: col, opacity: eo(f, t, 8) }}>{txt}</div>);
  return (
    <AbsoluteFill style={{ opacity: show }}>
      {/* back wall (Vox's studio wall, darkened to sit in our video) and the pitch */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #23302F 0%, #2C3D3B 60%, #2C3D3B 100%)" }} />
      <div style={{ position: "absolute", left: 0, top: GB, width: 1920, height: 1080 - GB, background: "linear-gradient(180deg, #2F7A3E 0%, #276833 100%)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {/* pitch lines: goal line + six-yard box in perspective */}
        <line x1={0} x2={1920} y1={GB + 4} y2={GB + 4} stroke="#EDEDE6" strokeWidth={5} />
        <path d={`M ${GL - 160} ${GB + 4} L ${GL - 260} ${GB + 120} H ${GR + 260} L ${GR + 160} ${GB + 4}`} fill="none" stroke="#EDEDE6" strokeWidth={5} />
        {/* net back + mesh */}
        <rect x={GL} y={GT} width={GR - GL} height={GB - GT} fill="#101716" opacity={0.55} />
        {net}
        {half(GL, TEAL, tWin)}
        <rect x={MID} y={GT} width={GR - MID} height={GB - GT} fill={RED} opacity={0.42 * eo(f, tL, 10)} />
        <line x1={MID} x2={MID} y1={GT} y2={GB} stroke="#FF9A8A" strokeWidth={5} strokeDasharray="2 14" strokeLinecap="round" opacity={eo(f, tWin, 8)} />
        {/* posts and bar */}
        <path d={`M ${GL} ${GB} V ${GT} H ${GR} V ${GB}`} fill="none" stroke="#F4F4EF" strokeWidth={20} strokeLinejoin="round" />
        <Ball x={MID} y={GB + 210} r={38} o={1} />
      </svg>
      {cap((GL + MID) / 2, "SCORE TO WIN", tWin, TEAL)}
      {cap((MID + GR) / 2, "MISS AND YOU LOSE", tL, RED)}
      {num((GL + MID) / 2, "92%", tN, TEAL)}
      {num((MID + GR) / 2, "62%", tS, RED)}
      <Subs show={sub} ids={["29"]} texts={C30.texts} clock={C30} />
    </AbsoluteFill>
  );
};
