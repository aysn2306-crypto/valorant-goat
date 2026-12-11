// Plan 9 graphics (3 Dec 2026). Lines: psych-video/draft-v9/PLAN-AND-SCRIPT-9.md section 5; every graph's reference is in
// draft-v9/SHOT-REF-TABLE-9.md and named again above each component, with the frame files opened while building.
// Timing: src/data/vo_p9.json (scratch voice of plan 9, draft-v9/scratch-vo) until ay records; words spread evenly.
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Face, JX, OSW, INTER, Tiny, NOSUB } from "./jx";
import { Concrete, Subs, clamp, easeOut, k, lineClock } from "./lk";
import VO9 from "../data/vo_p9.json";
import W26 from "../data/worlds26_skill.json";

const V9 = VO9 as Record<string, { text: string; sec: number }>;
export const voClock9 = (ids: string[], gapSec = 0.25) => lineClock(ids.map((i) => V9[i].text), gapSec, ids.map((i) => V9[i].sec));
const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const CREAM = "#ECE7D8", GRID = "rgba(255,255,255,0.06)", AX = "#8C8C8C";
const fmt = (v: number, d = 1) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(d)}`;

/** Jxmy g07 ground: dark warm grey with a soft centre */
const Ground: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: "radial-gradient(ellipse at 45% 45%, #22231F 0%, #141513 75%)" }}>
    {[[30, 30], [1890, 30], [30, 1050], [1890, 1050]].map(([x, y], i) => (
      <div key={i} style={{ position: "absolute", left: x - 10, top: y - 10, width: 20, height: 20 }}>
        <div style={{ position: "absolute", left: 9, top: 0, width: 2, height: 20, background: "rgba(255,255,255,0.4)" }} />
        <div style={{ position: "absolute", top: 9, left: 0, height: 2, width: 20, background: "rgba(255,255,255,0.4)" }} />
      </div>))}
    {children}
  </AbsoluteFill>
);

/** g07/g08 title: light grey box, heavy condensed dark caps, dark pill subtitle inside */
export const BoxTitle: React.FC<{ t: string; sub?: string; o: number; cx?: number; y?: number }> = ({ t, sub, o, cx = 700, y = 40 }) => (
  <div style={{ position: "absolute", left: cx - 600, width: 1200, top: y, display: "flex", justifyContent: "center", opacity: o }}>
    <div style={{ background: "#D4D5D0", padding: "10px 44px 14px", textAlign: "center" }}>
      <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 58, letterSpacing: 4, color: JX.dark, lineHeight: 1.05, whiteSpace: "nowrap" }}>{t}</div>
      {sub && !NOSUB && <div style={{ display: "inline-block", marginTop: 8, background: JX.dark, color: JX.ink, fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 1, padding: "6px 22px", borderRadius: 30, whiteSpace: "nowrap" }}>{sub}</div>}
    </div>
  </div>
);

/** Round photo or logo badge with a coloured ring (Jxmy's faces) */
const Disc: React.FC<{ x: number; y: number; r: number; col: string; img?: string; logo?: string; text?: string; o?: number }> = ({ x, y, r, col, img, logo, text, o = 1 }) => (
  <div style={{ position: "absolute", left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: "50%", overflow: "hidden", opacity: o,
    border: `4px solid ${col}`, boxSizing: "border-box", background: `radial-gradient(circle at 50% 30%, ${col}, #0d0e10 115%)`, display: "flex", alignItems: "center", justifyContent: "center" }}>
    {img && <Img src={staticFile(`players/${img}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 18%" }} />}
    {logo && <Img src={staticFile(`logos/${logo}`)} style={{ width: "72%", height: "72%", objectFit: "contain" }} />}
    {text && <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: r * 0.62, color: JX.ink, letterSpacing: 1 }}>{text}</span>}
  </div>
);

/* ============================ Slope: expectation vs performance (5n-6n, D3n) ============================
 * Ref: Jxmy "This MVP Race Makes No Sense" (eatF7QHwga4) g07 line-chart expectation-vs-performance, 6:44-7:48.
 * Frames opened: g07/strip_p01.jpg (motion), g07/frames/f_07m33.75s.jpg (settled). Measured:
 *  [F 6:44.50] hard cut: grey title box top centre with a dark pill subtitle; chart left two thirds with a y axis on both
 *   sides (left = projected, right = actual), faint horizontal grid every step; dark side panel at the right with one card
 *   per team (face, two small caps labels, big cream number, arrow);
 *  [F 6:45-6:55] only the left dots and the panel's first numbers are up while he explains;
 *  each line then draws left to right in about 1.5 s (ease in-out), a face badge lands at the right end and the card's
 *   second number appears with the difference in brackets, green if better, olive/orange if worse;
 *  lines are muted olive/green, 5-6 px, gentle S-curves (cubic bezier with flat ends).
 * Ours: same grammar, our data, one line per player/context, colour = did better (green) or worse (orange). */
type SlopeRow = { label: string; img?: string; logo?: string; col: string; a: number; b: number; ta: number; tb: number; la: string; lb: string };
const Slope: React.FC<{ f: number; title: string; sub: string; axL: string; axR: string; lo: number; hi: number; step: number; unit?: string; rows: SlopeRow[]; zero?: boolean; foot?: string; footAt?: number; signed?: boolean }> =
  ({ f, title, sub, axL, axR, lo, hi, step, unit = "", rows, zero, foot, footAt = 99999, signed = true }) => {
  const fm = (v: number, d = 1) => (signed ? fmt(v, d) : v.toFixed(d));
  const X0 = 190, X1 = 1180, Y0 = 950, Y1 = 230;
  const yv = (v: number) => Y0 - ((v - lo) / (hi - lo)) * (Y0 - Y1);
  const head = eo(f, 0, 10);
  const ticks: number[] = []; for (let v = lo; v <= hi + 1e-6; v += step) ticks.push(Math.round(v * 10) / 10);
  const PX = 1300, PW = 520, ch = Math.min(220, (Y0 + 40 - 170) / rows.length);
  return (
    <Ground>
      <BoxTitle t={title} sub={sub} o={head} cx={685} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {ticks.map((v) => (
          <g key={v}>
            <line x1={X0} x2={X1} y1={yv(v)} y2={yv(v)} stroke={zero && v === 0 ? "rgba(255,255,255,0.3)" : GRID} strokeWidth={2} strokeDasharray={zero && v === 0 ? "10 10" : undefined} />
            <text x={X0 - 22} y={yv(v) + 8} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={24} fill={AX}>{fm(v, 0)}{unit}</text>
            <text x={X1 + 22} y={yv(v) + 8} textAnchor="start" fontFamily={INTER} fontWeight={700} fontSize={24} fill={AX}>{fm(v, 0)}{unit}</text>
          </g>))}
        <text transform={`translate(${X0 - 92} ${(Y0 + Y1) / 2}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} letterSpacing={1} fill={JX.mute}>{axL}</text>
        <text transform={`translate(${X1 + 96} ${(Y0 + Y1) / 2}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} letterSpacing={1} fill={JX.mute}>{axR}</text>
        {rows.map((r, i) => {
          const d = io(f, r.tb, 40); if (d <= 0) return null;
          const xa = X0 + 40, xb = X1 - 40, ya = yv(r.a), yb = yv(r.b);
          // cubic with flat ends, drawn by dash offset
          const path = `M${xa} ${ya} C${xa + (xb - xa) * 0.45} ${ya}, ${xa + (xb - xa) * 0.55} ${yb}, ${xb} ${yb}`;
          return <path key={i} d={path} fill="none" stroke={r.b >= r.a ? JX.good : JX.bad} strokeOpacity={0.85} strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - d} />;
        })}
      </svg>
      {rows.map((r, i) => {
        const oa = eo(f, r.ta, 10), ob = eo(f, r.tb + 36, 10);
        const c = r.b >= r.a ? JX.good : JX.bad;
        return (
          <React.Fragment key={i}>
            {r.img || r.logo ? <>
              <Disc x={X0 + 40} y={yv(r.a)} r={38} col={r.col} img={r.img} logo={r.logo} o={oa} />
              <Disc x={X1 - 40} y={yv(r.b)} r={38} col={c} img={r.img} logo={r.logo} o={ob} />
            </> : <>
              <div style={{ position: "absolute", left: X0 + 26, top: yv(r.a) - 14, width: 28, height: 28, borderRadius: "50%", background: JX.grey, opacity: oa }} />
              <div style={{ position: "absolute", left: X0 + 66, top: yv(r.a) + (r.a > r.b ? -44 : 12), fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.ink, opacity: oa, whiteSpace: "nowrap" }}>{r.label}</div>
              <div style={{ position: "absolute", left: X1 - 54, top: yv(r.b) - 14, width: 28, height: 28, borderRadius: "50%", background: c, opacity: ob }} />
            </>}
            {/* side panel card */}
            <div style={{ position: "absolute", left: PX, width: PW, top: 170 + i * ch, height: ch - 14, opacity: oa, background: "linear-gradient(180deg, rgba(255,255,255,0.07), rgba(255,255,255,0.03))", border: "1px solid rgba(255,255,255,0.06)" }}>
              <div style={{ position: "absolute", left: 26, top: 18, fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: CREAM }}>{r.label}</div>
              <div style={{ position: "absolute", left: 26, top: ch * 0.29, width: 180, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 1, color: JX.mute }}>{r.la}</div>
              <div style={{ position: "absolute", left: 26, top: ch * 0.29 + 32, width: 180, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 64, lineHeight: 1, color: CREAM }}>{fm(r.a)}{unit}</div>
              <svg width={80} height={20} style={{ position: "absolute", left: 212, top: ch * 0.29 + 58 }}><line x1={4} y1={10} x2={4 + 66 * ob} y2={10} stroke={CREAM} strokeWidth={3} />{ob > 0.9 && <path d="M62 3 L74 10 L62 17" fill="none" stroke={CREAM} strokeWidth={3} />}</svg>
              <div style={{ position: "absolute", left: 296, top: ch * 0.29, width: 200, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 1, color: JX.mute, opacity: ob }}>{r.lb}</div>
              <div style={{ position: "absolute", left: 296, top: ch * 0.29 + 32, width: 200, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 64, lineHeight: 1, color: c, opacity: ob }}>{fm(r.b)}{unit}</div>
              <div style={{ position: "absolute", left: 296, top: ch * 0.29 + 98, width: 200, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 30, color: c, opacity: ob * 0.8 }}>({fmt(r.b - r.a)})</div>
            </div>
          </React.Fragment>
        );
      })}
      {foot && <div style={{ position: "absolute", left: X0, width: X1 - X0, top: Y0 + 56, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 1, color: JX.mute, opacity: eo(f, footAt, 12) }}>{foot}</div>}
    </Ground>
  );
};

/* [5n, 6n] lane win chance: normal 2026 vs the Worlds final. Data: analysis/models-v3/c13_final_every_lane_by_game.csv
 * (lane model c10, points of win chance a game): Chovy normal +2.8, final −5.4 (+2.2 −12.2 −0.9 −10.7); knight +4.3 → +5.4;
 * Canyon +0.3 → −6.2 (−4.6 −15.7 +0.6 −4.9). */
const C5 = voClock9(["5n", "6n"]);
export const P9_5N_DUR = C5.dur + 15;
export const LaneSlope: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C5;
  const rows: SlopeRow[] = [
    { label: "KNIGHT", img: "knight.png", col: JX.blue, a: 4.3, b: 5.4, ta: wa(0, "knight"), tb: wa(0, "knights"), la: "NORMAL", lb: "FINAL" },
    { label: "CHOVY", img: "chovy.png", col: JX.gold, a: 2.8, b: -5.4, ta: wa(0, "chovy"), tb: wa(0, "instead"), la: "NORMAL", lb: "FINAL" },
    { label: "CANYON", img: "canyon.png", col: JX.gold, a: 0.3, b: -6.2, ta: wa(1, "canyons"), tb: wa(1, "canyons") + 8, la: "NORMAL", lb: "FINAL" },
  ];
  return (
    <AbsoluteFill>
      <Slope f={f} title="LANE WIN CHANCE" sub="WHAT EACH PLAYER'S LANE ADDED TO HIS TEAM'S WIN CHANCE, PER GAME" axL="NORMAL 2026 (POINTS)" axR="WORLDS FINAL (POINTS)"
        lo={-8} hi={8} step={2} rows={rows} zero footAt={0} />
      <Subs show={sub} ids={["5n", "6n"]} texts={C5.texts} clock={C5} />
    </AbsoluteFill>
  );
};

/* [D3n] surprise picks. Data: analysis/models-v3/PLAN9-DATA.md section 4 / research mg_tests.json: regular season 1,210
 * team-games won 50.0% vs 50.3% expected; playoffs + internationals 309, won 52.1% vs 48.2% (+3.9, range −1.4 to +9.2). */
const CD3 = voClock9(["D3n"]);
export const P9_D3N_DUR = CD3.dur + 15;
export const SurpriseSlope: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CD3;
  const rows: SlopeRow[] = [
    { label: "REGULAR SEASON", col: JX.grey, a: 50.3, b: 50.0, ta: 0, tb: wa(0, "regular"), la: "EXPECTED", lb: "WON" },
    { label: "PLAYOFFS + INTERNATIONAL", col: JX.grey, a: 48.2, b: 52.1, ta: 0, tb: wa(0, "playoffs"), la: "EXPECTED", lb: "WON" },
  ];
  return (
    <AbsoluteFill>
      <Slope f={f} title="SURPRISE PICKS" sub="A CHAMPION NOBODY HAD PLAYED IN TWO MONTHS · HOW OFTEN THEIR TEAM WON" axL="ELO EXPECTED (%)" axR="ACTUALLY WON (%)"
        lo={46} hi={54} step={1} signed={false} unit="%" rows={rows.map((r) => ({ ...r, label: r.label }))} foot="RANGE FOR THE PLAYOFF EDGE: −1.4 TO +9.2 POINTS" footAt={wa(0, "range")} />
      <Subs show={sub} ids={["D3n"]} texts={CD3.texts} clock={CD3} />
    </AbsoluteFill>
  );
};

/* [D3n] 9.3: the APPROVED 9.1 look (slope + expected/won boxes) restored with the G17 numbers (ay 4 Dec 11:54: never change a
 * graph's look unasked). Data: DRAFT92-DATA section 9, same league, 60 days: regular 49.9% won vs 49.6% expected; playoffs +
 * internationals 45.4% vs 47.0%. */
export const SurpriseSlope93: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CD3;
  const rows: SlopeRow[] = [
    { label: "REGULAR SEASON", col: JX.grey, a: 49.6, b: 49.9, ta: 0, tb: wa(0, "regular"), la: "EXPECTED", lb: "WON" },
    { label: "PLAYOFFS + INTERNATIONAL", col: JX.grey, a: 47.0, b: 45.4, ta: 0, tb: wa(0, "playoffs"), la: "EXPECTED", lb: "WON" },
  ];
  return (
    <AbsoluteFill>
      <Slope f={f} title="SURPRISE PICKS" sub="A CHAMPION NOBODY IN THAT LEAGUE HAD PLAYED IN TWO MONTHS · HOW OFTEN THEIR TEAM WON" axL="ELO EXPECTED (%)" axR="ACTUALLY WON (%)"
        lo={44} hi={52} step={1} signed={false} unit="%" rows={rows} footAt={99999} />
      <Subs show={sub} ids={["D3n"]} texts={CD3.texts} clock={CD3} />
    </AbsoluteFill>
  );
};

/* ============================ [R3] regions vs Elo at Worlds and MSI ============================
 * Ref: Jxmy "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I) g05 diverging-bars under records,
 * 4:41-4:57. Frames opened: g05/strip_p01.jpg, g05/frames/f_04m50.00s.jpg. Measured: [F 4:42.50] near-black teal-grey
 *  ground; a header per team: logo left, NAME in white heavy italic caps, the season small under it, the record big
 *  ("2 - 13", WINS / LOSSES tiny under), WIN PERCENTAGE label over a big italic number; [F 4:47.25-4:48.00] bars grow from a
 *  zero line in under a second, green up, red down, flat tops, thin grid, "WINS" / "LOSSES" written up the axis.
 * Ours: one header + one bar per region (the data is one signed number per region), same header grammar
 *  (won % / Elo expected % in place of record / win %). Region names stand in for league logos (Riot league marks are
 *  kept off screen, the Riot rule from the GOAT video). Data: analysis/models-v3/c11_graph_regions_vs_elo.csv. */
const CR3 = voClock9(["R3"]);
export const P9_R3_DUR = CR3.dur + 15;
const REG = [
  { n: "LCK", s: "KOREA", g: 646, w: 69.2, e: 59.0, d: 10.2, k: "korea", fl: "kr" },
  { n: "LPL", s: "CHINA", g: 662, w: 62.7, e: 58.2, d: 4.5, k: "china", fl: "cn" },
  { n: "LEC", s: "EUROPE", g: 568, w: 46.8, e: 50.1, d: -3.2, k: "europe", fl: "eu" },
  { n: "LCS", s: "NORTH AMERICA", g: 459, w: 45.8, e: 51.0, d: -5.2, k: "north", fl: "us" },
];
export const RegionBars: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CR3;
  const ts = [wa(0, "lck"), wa(0, "china"), wa(0, "europe"), wa(0, "europe") + 10];
  const Z = 760, S = 26; // zero line y, px per point
  // 9.9 sweep (penguin pace: 12 s held still in 9.9): all four dim on "blind spot", Korea lights on "Korea plays bigger",
  // Europe and North America on "the West shrinks"
  const sw = (k: string) => { try { return wa(0, k); } catch { return 99999; } };
  const tBl = sw("blind"), tKo = sw("korea"), tWe = sw("west");
  const lit = (i: number) => 1 - 0.6 * eo(f, tBl, 10) * (1 - (i === 0 ? eo(f, tKo, 8) : i >= 2 ? eo(f, tWe, 8) : 0));
  const ITAL: React.CSSProperties = { fontFamily: INTER, fontStyle: "italic", fontWeight: 800 };
  return (
    <AbsoluteFill style={{ background: "#121716" }}>
      {REG.map((r, i) => {
        const x = 110 + i * 440, o = eo(f, ts[i] - 6, 10), g = eo(f, ts[i], 22), col = r.d >= 0 ? "#2FB82F" : "#D6211F";
        return (
          <div key={i} style={{ position: "absolute", left: x, top: 90, width: 400, opacity: o * lit(i) }}>
            {/* 9.2 (ay G8): country flag beside the name; league marks stay off screen (Riot rule) */}
            <div style={{ display: "flex", alignItems: "center", gap: 18 }}><Img src={staticFile(`flags/${r.fl}.svg`)} style={{ width: 88, height: 66, border: "2px solid rgba(255,255,255,0.35)" }} /><div style={{ ...ITAL, fontSize: 64, color: "#F4F1E8", lineHeight: 1 }}>{r.n}</div></div>
            <div style={{ ...ITAL, fontWeight: 500, fontSize: 24, color: "#CFCBC0", marginTop: 4 }}>{r.s}</div>
            <div style={{ display: "flex", gap: 34, marginTop: 22 }}>
              <div><div style={{ ...ITAL, fontSize: 58, color: "#F4F1E8", lineHeight: 1 }}>{r.w.toFixed(1)}%</div><div style={{ ...ITAL, fontWeight: 500, fontSize: 24, color: "#CFCBC0" }}>WON</div></div>
              <div><div style={{ ...ITAL, fontSize: 58, color: "#9AA19E", lineHeight: 1 }}>{r.e.toFixed(1)}%</div><div style={{ ...ITAL, fontWeight: 500, fontSize: 24, color: "#CFCBC0" }}>ELO EXPECTED</div></div>
            </div>
          </div>);
      })}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, 0, 10) }}>
        {[-6, -4, -2, 0, 2, 4, 6, 8, 10, 12].map((v) => (
          <g key={v}><line x1={150} x2={1830} y1={Z - v * S} y2={Z - v * S} stroke={v === 0 ? "rgba(255,255,255,0.45)" : GRID} strokeWidth={2} />
            <text x={136} y={Z - v * S + 7} textAnchor="end" fontFamily={INTER} fontWeight={600} fontSize={24} fill={AX}>{v > 0 ? `+${v}` : v}</text></g>))}
        <text transform={`translate(70 ${Z - 130}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={24} fill="#CFCBC0">ABOVE ELO</text>
        <text transform={`translate(70 ${Z + 95}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={24} fill="#CFCBC0">BELOW</text>
        {REG.map((r, i) => {
          const g = eo(f, ts[i], 22), h = r.d * S * g, x = 110 + i * 440 + 70, col = r.d >= 0 ? "#2FB82F" : "#D6211F";
          return (
            <g key={i} opacity={lit(i)}>
              <rect x={x} y={h >= 0 ? Z - h : Z} width={200} height={Math.abs(h)} fill={col} />
              <text x={x + 100} y={h >= 0 ? Z - h - 16 : Z - h + 52} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={46} fill={col} opacity={g}>{fmt(r.d)}</text>
            </g>);
        })}
      </svg>
      <div style={{ position: "absolute", left: 150, width: 1680, top: 1000, textAlign: "center", fontFamily: INTER, fontStyle: "italic", fontWeight: 700, fontSize: 24, color: AX }}>
        GAMES WON ABOVE ELO'S EXPECTATION, PER 100 · WORLDS AND MSI 2016-2026, GAMES AGAINST OTHER REGIONS
      </div>
      <Subs show={sub} ids={["R3"]} texts={CR3.texts} clock={CR3} />
    </AbsoluteFill>
  );
};

/* ============================ [R5] T1 and Gen.G: regular season vs Worlds ============================
 * Ref: Jxmy "This MVP Race Makes No Sense" (eatF7QHwga4) g09 dot-plot teams with and without star, 9:00-9:38. Frames
 * opened: g09/strip_p01.jpg, g09/frames/f_09m22.00s.jpg. Measured: grey title box + pill; y axis "ON/OFF" with +2 steps and
 *  a zero line; per item a grey "without" dot and a coloured "with" dot joined by a thin vertical arrow, green up / red
 *  down; the biggest ones get a green "+17.0" with a tiny label beside the top dot; dots build left to right one by one.
 * Ours: two teams, three dots each (regular season, Worlds vs everyone, Worlds vs non-Korean teams), arrows between.
 * Data: analysis/models-v3/c11_graph_t1_geng_worlds_vs_all.csv: T1 −0.6 → +17.5 (+22.2 vs non-Korean); Gen.G since 2018
 *  +3.7 → −3.2 (+1.5 vs non-Korean); other Korean teams vs foreign teams at the same Worlds +10.6. */
const CR5 = voClock9(["R5", "R6"]);
export const P9_R5_DUR = CR5.dur + 15;
export const TeamsWorlds: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CR5;
  const Z = 700, S = 18;
  const y = (v: number) => Z - v * S;
  const T = [
    { logo: "T1.png", col: "#F2F2EE", x: 560,  // 9.2 (ay G8): white ring so the red logo shows
      a: -0.6, b: 17.5, ta: Math.min(wa(0, "regular"), wa(0, "single")), tb: wa(0, "seventeen"), lb: "+17.5" },
    { logo: "GenG.png", col: JX.gold, x: 1220, a: 3.7, b: -3.2, ta: wa(0, "gen.g"), tb: wa(0, "below"), lb: "−3.2" },
  ];
  const kor = eo(f, wa(0, "korean"), 14);
  return (
    <Ground>
      <BoxTitle t="T1 AND GEN.G AT WORLDS" sub="GAMES WON ABOVE ELO, PER 100 · REGULAR SEASON VS WORLDS" o={eo(f, 0, 10)} cx={960} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[-6, -4, -2, 0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20].map((v) => (
          <g key={v}><line x1={260} x2={1660} y1={y(v)} y2={y(v)} stroke={v === 0 ? "rgba(255,255,255,0.3)" : GRID} strokeWidth={2} />
            <text x={240} y={y(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={24} fill={AX}>{v > 0 ? `+${v}` : v}</text></g>))}
        <text transform={`translate(170 ${Z - 60}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} letterSpacing={1} fill={JX.mute}>ABOVE ELO</text>
        {/* other Korean teams' band: +10.6 vs foreign teams */}
        {/* 9.2 (ay G8): no dotted lines; the split of T1's +17.5 is a bracket beside its arrow: being Korean (+10.6, other Korean
            teams vs foreign teams at the same Worlds) and the rest T1 */}
        <g opacity={kor}><path d={`M 470 ${y(1.2)} H 450 V ${y(10.6)} H 470`} fill="none" stroke="#8FB7FF" strokeWidth={4} />
          <text x={436} y={y(5.3) + 8} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={24} fill="#8FB7FF">BEING KOREAN</text></g>
        <g opacity={eo(f, wa(0, "other") , 10)}><path d={`M 470 ${y(10.6)} H 450 V ${y(17.5)} H 470`} fill="none" stroke={JX.gold} strokeWidth={4} />
          <text x={436} y={y(14) + 8} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.gold}>T1</text></g>
        {/* audit F3: T1 vs foreign teams at Worlds, +22.2 (c11_graph_t1_geng_worlds_vs_all.csv), on "twenty two" */}

        {T.map((t, i) => {
          const d = io(f, t.tb, 24), up = t.b >= t.a, c = up ? JX.good : JX.bad;
          const yb = y(t.a) + (y(t.b) - y(t.a)) * d;
          return d > 0 ? <g key={i}><line x1={t.x} x2={t.x} y1={y(t.a) + (up ? -40 : 40)} y2={yb + (up ? 44 : -44)} stroke={c} strokeWidth={4} />
            {d > 0.95 && <path d={up ? `M${t.x - 10} ${yb + 58} L${t.x} ${yb + 44} L${t.x + 10} ${yb + 58}` : `M${t.x - 10} ${yb - 58} L${t.x} ${yb - 44} L${t.x + 10} ${yb - 58}`} fill="none" stroke={c} strokeWidth={4} />}</g> : null;
        })}
      </svg>
      {T.map((t, i) => {
        const oa = eo(f, t.ta, 10), d = io(f, t.tb, 24), ob = eo(f, t.tb + 20, 10), c = t.b >= t.a ? JX.good : JX.bad;
        const yb = y(t.a) + (y(t.b) - y(t.a)) * d;
        return (
          <React.Fragment key={i}>
            <Disc x={t.x} y={y(t.a)} r={38} col="#6B6F73" logo={t.logo} o={oa * 0.85} />
            <div style={{ position: "absolute", left: t.x - 260, width: 200, top: y(t.a) - 22, textAlign: "right", fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.mute, opacity: oa }}>REGULAR SEASON {fmt(t.a)}</div>
            {d > 0 && <Disc x={t.x} y={yb} r={44} col={t.col} logo={t.logo} />}
            <div style={{ position: "absolute", left: t.x + 60, top: y(t.b) - 44, opacity: ob }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, lineHeight: 1, color: c }}>{t.lb}</div>
              <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 24, color: c }}>AT WORLDS</div>
            </div>
          </React.Fragment>);
      })}
      <div style={{ position: "absolute", left: 260, width: 1400, top: 1000, textAlign: "center", fontFamily: INTER, fontStyle: "italic", fontWeight: 700, fontSize: 24, color: AX }}>T1 2016-2026 · GEN.G SINCE 2018</div>
      <Subs show={sub} ids={["R5", "R6"]} texts={CR5.texts} clock={CR5} />
    </Ground>
  );
};

/* ============================ [H2] late low-played picks vs comfort ============================
 * Ref: MachineLoLing "top champion blindability" 15:24-15:38 (chart-refs-2026-11-18/02 .../02_error-bars-by-tier_15m36s.jpg,
 * opened; 640 px save, 1080p re-save in the PC batch). Measured: dark plot panel with a soft green (top) to red (bottom)
 * field, a zero line, one dot per group with a thin capped error bar, coloured per series, category labels under the axis,
 * legend box top right. The dots appear one tier at a time.
 * Ours: one dot per group = points of win chance vs that player's own comfort picks (same player, same month), bars = 95%
 *  range. First the raw view (comfort looks better), then the fair one. Data: c12_graph_late_comfort_vs_lowplayed.csv. */
const CH2 = voClock9(["H2"]);
export const P9_H2_DUR = CH2.dur + 15;
export const LatePicks: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CH2;
  const X0 = 300, X1 = 1500, Y0 = 860, Y1 = 220, lo = -4, hi = 14;
  const y = (v: number) => Y0 - ((v - lo) / (hi - lo)) * (Y0 - Y1);
  // ay 05:25 + models thread 14c (c19 grid, 24 versions): big games +2.9 (versions +0.6 to +7.4); fearless 2025-26 +7.8 (+6.5 to +9.2).
  // The fearless dot has no raw view, so it only appears on "eight".
  const G: { t: string; s: string; raw: number | null; fair: number; l: number; h: number; at?: number }[] = [
    { t: "BIG GAMES", s: "LOW-PLAYED HIGH SPREAD", raw: -2.1, fair: 2.9, l: 0.6, h: 7.4 },
    { t: "FEARLESS 2025-26", s: "LOW-PLAYED HIGH SPREAD", raw: null, fair: 7.8, l: 6.5, h: 9.2, at: wa(0, "bigger") },
  ];
  const rawT = wa(0, "raw"), fairT = wa(0, "compared"), shift = io(f, fairT, 30);
  const head = eo(f, 0, 10);
  return (
    <AbsoluteFill style={{ background: "#0E1013" }}>
      <div style={{ position: "absolute", left: X0, top: 60, opacity: head }}>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 44, color: JX.ink }}>Late picks the player had played under 5 times</div>
        <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: 26, color: JX.mute, marginTop: 6 }}>points of win chance compared with his comfort picks (10+ games) · big games, picks 7-10</div>
      </div>
      <div style={{ position: "absolute", left: X0, top: Y1, width: X1 - X0, height: Y0 - Y1, opacity: head, background: `linear-gradient(180deg, rgba(40,110,80,0.35) 0%, rgba(20,24,28,0.2) ${(hi / (hi - lo)) * 100}%, rgba(120,40,40,0.35) 100%)` }} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {[-4, -2, 0, 2, 4, 6, 8, 10, 12, 14].map((v) => (
          <g key={v}><line x1={X0} x2={X1} y1={y(v)} y2={y(v)} stroke={v === 0 ? "rgba(255,255,255,0.5)" : GRID} strokeWidth={2} strokeDasharray={v === 0 ? "10 8" : undefined} />
            <text x={X0 - 16} y={y(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={600} fontSize={24} fill={AX}>{v > 0 ? `+${v}` : v}</text></g>))}
        <text x={X1 + 14} y={y(0) + 7} textAnchor="start" fontFamily={INTER} fontWeight={700} fontSize={24} fill={JX.mute}>= HIS COMFORT PICKS</text>
        {G.map((g, i) => {
          const x = X0 + 350 + i * 500, o = g.raw === null ? eo(f, g.at!, 10) : eo(f, rawT + i * 6, 10);
          const v = g.raw === null ? g.fair : g.raw + (g.fair - g.raw) * shift;
          const col = v >= 0 ? JX.good : JX.bad;
          return (
            <g key={i} opacity={o}>
              {shift > 0.05 && <g opacity={g.raw === null ? o : shift}><line x1={x} x2={x} y1={y(g.l)} y2={y(g.h)} stroke="#CFD6DC" strokeWidth={3} />
                <line x1={x - 14} x2={x + 14} y1={y(g.l)} y2={y(g.l)} stroke="#CFD6DC" strokeWidth={3} /><line x1={x - 14} x2={x + 14} y1={y(g.h)} y2={y(g.h)} stroke="#CFD6DC" strokeWidth={3} /></g>}
              <circle cx={x} cy={y(v)} r={16} fill={col} stroke="#0E1013" strokeWidth={4} />
              <text x={x + 28} y={y(v) + 12} fontFamily={INTER} fontWeight={800} fontSize={34} fill={col}>{fmt(v)}</text>
              <text x={x} y={Y0 + 44} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.ink}>{g.t}</text>
              <text x={x} y={Y0 + 74} textAnchor="middle" fontFamily={INTER} fontWeight={600} fontSize={24} fill={JX.mute}>{g.s}</text>
            </g>);
        })}
      </svg>
      <div style={{ position: "absolute", left: X1 + 40, top: Y1, width: 330, padding: "18px 22px", background: "#171A1F", border: "1px solid #2A2E35", opacity: eo(f, rawT, 10) }}>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 24, color: shift < 0.5 ? JX.ink : JX.mute }}>● RAW NUMBERS</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 24, color: shift >= 0.5 ? JX.ink : JX.mute, marginTop: 10 }}>● SAME PLAYER, SAME MONTH</div>
        <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: 24, color: JX.mute, marginTop: 10, opacity: shift }}>bars: range · big games: 24 ways of measuring · fearless: 4 ways</div>
      </div>
      <Subs show={sub} ids={["H2"]} texts={CH2.texts} clock={CH2} />
    </AbsoluteFill>
  );
};

/* ============================ [F2] game length by game number ============================
 * Ref: Jxmy "Do Home Teams Get Better Calls?" (E-F0qcmdWRA) g01 line-chart home vs away FT% draw-on, 0:58-1:10. Frames
 * opened: g01/strip_p01.jpg, g01/frames/f_01m07.00s.jpg. Measured: plain near-black ground, title centred top in heavy caps
 *  with the two series words in their own colours (red HOME, blue AWAY); a big two-line legend top left ("HOME - 76.2%");
 *  y axis % in bold small caps, years along the bottom; thin 3 px lines drawn left to right together in ~4 s, an arrow head
 *  at each line's end. Ours: games 1-5 of a best of five, before fearless (red) vs fearless (blue), minutes.
 * Data: c15_graph_length_by_game_number.csv (best of five): before 33.7 32.8 32.8 32.9 34.7; fearless 33.4 32.6 32.0 32.4 33.0. */
const CF2 = voClock9(["F2"]);
export const P9_F2_DUR = CF2.dur + 15;
const BEF = [33.69, 32.84, 32.81, 32.89, 34.74], FEA = [33.43, 32.57, 31.95, 32.38, 33.04];
export const FearlessLength: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CF2;
  const X0 = 340, X1 = 1700, Y0 = 900, Y1 = 260, lo = 30, hi = 36;
  const x = (i: number) => X0 + (i * (X1 - X0)) / 4, y = (v: number) => Y0 - ((v - lo) / (hi - lo)) * (Y0 - Y1);
  const d1 = io(f, wa(0, "every"), 90), d2 = io(f, wa(0, "fearless"), 70);
  const RED = "#E0474C", BLU = "#2C9BEA";
  const path = (a: number[], d: number) => {
    const seg = d * 4, pts = [[x(0), y(a[0])]];
    for (let i = 1; i <= 4; i++) { const t = Math.min(1, Math.max(0, seg - (i - 1))); if (t <= 0) break; pts.push([x(i - 1) + (x(i) - x(i - 1)) * t, y(a[i - 1]) + (y(a[i]) - y(a[i - 1])) * t]); }
    return pts.map((p, i) => `${i ? "L" : "M"}${p[0]} ${p[1]}`).join(" ");
  };
  const head = eo(f, 0, 10);
  const H: React.CSSProperties = { fontFamily: OSW, fontWeight: 700, letterSpacing: 2 };
  return (
    <AbsoluteFill style={{ background: "#1C1B1A" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 50, textAlign: "center", ...H, fontSize: 52, color: JX.ink, opacity: head }}>
        GAME LENGTH IN A BEST OF FIVE, <span style={{ color: RED }}>BEFORE</span> VS <span style={{ color: BLU }}>FEARLESS</span>
      </div>
      <div style={{ position: "absolute", left: X0 + 40, top: 170, ...H, fontSize: 50, lineHeight: 1.15, opacity: head }}>
        <div style={{ color: RED, opacity: eo(f, wa(0, "every"), 10) }}>BEFORE · 2017-23</div>
        <div style={{ color: BLU, opacity: eo(f, wa(0, "fearless"), 10) }}>FEARLESS · 2025-26</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        {[30, 31, 32, 33, 34, 35, 36].map((v) => (
          <g key={v}><line x1={X0} x2={X1} y1={y(v)} y2={y(v)} stroke="rgba(255,255,255,0.09)" strokeWidth={2} />
            <text x={X0 - 20} y={y(v) + 8} textAnchor="end" fontFamily={OSW} fontWeight={700} fontSize={24} fill={JX.mute}>{v} MIN</text></g>))}
        {[0, 1, 2, 3, 4].map((i) => <text key={i} x={x(i)} y={Y0 + 50} textAnchor="middle" fontFamily={OSW} fontWeight={700} fontSize={26} fill={JX.mute}>GAME {i + 1}</text>)}
        {d1 > 0 && <path d={path(BEF, d1)} fill="none" stroke={RED} strokeWidth={5} strokeLinejoin="round" />}
        {d2 > 0 && <path d={path(FEA, d2)} fill="none" stroke={BLU} strokeWidth={5} strokeLinejoin="round" />}
        {d1 > 0.99 && <text x={x(4) + 18} y={y(BEF[4]) + 8} fontFamily={OSW} fontWeight={700} fontSize={30} fill={RED}>{BEF[4].toFixed(1)}</text>}
        {d2 > 0.99 && <text x={x(4) + 18} y={y(FEA[4]) + 8} fontFamily={OSW} fontWeight={700} fontSize={30} fill={BLU}>{FEA[4].toFixed(1)}</text>}
      </svg>
      <Subs show={sub} ids={["F2"]} texts={CF2.texts} clock={CF2} />
    </AbsoluteFill>
  );
};

/* ============================ pill bars: [19n] Chovy's CS share, [T2] side lanes vs a roaming mid ============================
 * Ref: Jxmy "This MVP Race Makes No Sense" (eatF7QHwga4) g08 vbar-compare wins contributed, 8:20-8:42. Frames opened:
 *  g08/frames/f_08m41.50s.jpg. Measured: grey title box + pill subtitle top left of centre; tall pill bars (radius = half
 *  width) in the series colour fading to near-black at the base, the logo near the top, the big white number inside under
 *  it with a tiny caps label; a face badge and a second smaller number beside each bar; axis label up the left; the bars
 *  rise from the base in ~0.7 s, one after another. */
type Pill = { v: number; label: string; sub: string; col: string; img?: string; logo?: string; t: number; champs?: string[] };
const Pills: React.FC<{ f: number; title: string; sub: string; ax: string; max: number; min?: number; step: number; unit: string; bars: Pill[]; foot?: string; signed?: boolean }> = ({ f, title, sub, ax, max, min = 0, step, unit, bars, foot, signed }) => {
  // y scale: min..max between TOP and BOT; bars grow from zero (up for positive, down for negative, round end away from zero)
  const TOP = 230, BOT = 900, W = 190;
  const y = (v: number) => BOT - ((v - min) / (max - min)) * (BOT - TOP);
  const Z = y(0);
  const gap = 1200 / bars.length;
  const ticks: number[] = []; for (let v = min; v <= max + 1e-6; v += step) ticks.push(Math.round(v * 10) / 10);
  return (
    <Ground>
      <BoxTitle t={title} sub={sub} o={eo(f, 0, 10)} cx={960} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, 0, 10) }}>
        {ticks.map((v) => (<g key={v}><line x1={330} x2={1620} y1={y(v)} y2={y(v)} stroke={v === 0 ? "rgba(255,255,255,0.4)" : GRID} strokeWidth={2} />
          <text x={312} y={y(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={24} fill={AX}>{signed ? fmt(v, step < 1 ? 1 : 0) : v}{unit}</text></g>))}
        <text transform={`translate(240 ${(TOP + BOT) / 2}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} letterSpacing={1} fill={JX.mute}>{ax}</text>
      </svg>
      {bars.map((b, i) => {
        const g = eo(f, b.t, 20), x = 360 + gap * i + (gap - W) / 2, hh = Math.abs(y(b.v) - Z) * g, neg = b.v < 0;
        const r = Math.min(W / 2, hh);
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: x, top: neg ? Z : Z - hh, width: W, height: hh, borderRadius: neg ? `0 0 ${r}px ${r}px` : `${r}px ${r}px 0 0`,
              background: `linear-gradient(${neg ? "0deg" : "180deg"}, ${b.col} 0%, ${b.col}d0 35%, ${b.col}40 80%, ${b.col}10 100%)` }} />
            {g > 0.3 && <div style={{ position: "absolute", left: x, width: W, top: neg ? Z + hh - 150 : hh < 120 ? Z - hh - 80 : Z - hh + 26, textAlign: "center", opacity: g }}>
              {(b.img || b.logo) && <div style={{ display: "flex", justifyContent: "center", marginBottom: 6 }}><div style={{ width: 92, height: 92, borderRadius: "50%", overflow: "hidden", border: `4px solid ${JX.ink}`, boxSizing: "border-box", background: "#22262A" }}>
                <Img src={staticFile(b.img ? `players/${b.img}` : `logos/${b.logo}`)} style={{ width: "100%", height: "100%", objectFit: b.img ? "cover" : "contain", objectPosition: "50% 18%" }} /></div></div>}
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, lineHeight: 1, color: JX.ink }}>{signed ? fmt(b.v) : b.v.toFixed(1)}{unit}</div>
            </div>}
            <div style={{ position: "absolute", left: x - (b.champs ? 140 : 60), width: W + (b.champs ? 280 : 120), top: neg ? Z - (b.champs ? 150 : 70) : min < 0 ? Z + 16 : BOT + 16, textAlign: "center", opacity: eo(f, b.t, 10) }}>
              {b.champs && <div style={{ display: "flex", justifyContent: "center", gap: 10, marginBottom: 10 }}>{b.champs.map((c, k) => (
                <div key={c} style={{ flexShrink: 0, width: 76, height: 76, borderRadius: 10, overflow: "hidden", border: `3px solid ${b.col}`, boxSizing: "border-box", opacity: eo(f, b.t + 4 + k * 4, 8), transform: `translateY(${(1 - eo(f, b.t + 4 + k * 4, 8)) * 14}px)` }}>
                  <Img src={staticFile(`champions/${c}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /></div>))}</div>}
              <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: b.champs ? 30 : 24, color: JX.ink }}>{b.label}</div>
              <div style={{ fontFamily: INTER, fontWeight: 700, fontSize: 24, color: JX.mute }}>{b.sub}</div>
            </div>
          </React.Fragment>);
      })}
      {foot && <div style={{ position: "absolute", left: 0, width: 1920, top: 1020, textAlign: "center", fontFamily: INTER, fontStyle: "italic", fontWeight: 700, fontSize: 24, color: AX }}>{foot}</div>}
    </Ground>
  );
};

/* [19n] Data: c2b/c18 (draft 8.2 L07b): Chovy's share of Gen.G's CS in the final 22.5%, his normal 2026 26.8% (over 26). */
const C19 = voClock9(["19n"]);
export const P9_19N_DUR = C19.dur + 15;
export const CsShare: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C19;
  return (
    <AbsoluteFill>
      <Pills f={f} title="CHOVY'S SHARE OF GEN.G'S CS" sub="WHOLE GAME · NORMAL 2026 VS THE WORLDS FINAL" ax="SHARE OF TEAM CS (%)" max={30} step={5} unit="%"
        bars={[{ v: 26.8, label: "NORMAL 2026", sub: "LCK + INTERNATIONAL", col: "#8E97A3", img: "chovy.png", t: wa(0, "normally") - 4 },
               { v: 22.5, label: "WORLDS FINAL", sub: "4 GAMES VS BLG", col: JX.gold, img: "chovy.png", t: wa(0, "twenty") }]} />
      <Subs show={sub} ids={["19n"]} texts={C19.texts} clock={C19} />
    </AbsoluteFill>
  );
};

/* [T2] Data: c13_graph_tradeoff_mid_state_vs_jungle.csv: your top, bot and support's lane numbers vs Elo when the enemy mid is
 * a roaming pick (TF, Galio, Ryze, Taliyah) −1.8 (−2.4 to −1.2) vs +0.4 for other mids; gap 2.2 (1.5 to 2.9). */
const CT2 = voClock9(["T2n"]);  // d12: clocked to the re-voiced T2n ("one point eight percent")
export const P9_T2_DUR = CT2.dur + 15;
export const RoamingMid: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CT2;
  return (
    <AbsoluteFill>
      <Pills f={f} title="YOUR SIDE LANES AT 15 MINUTES" sub="" ax="WIN CHANCE VS ELO" max={1} min={-3} step={0.5} unit="%" signed
        bars={[{ v: 0.4, label: "NORMAL MIDS", sub: "", col: "#8E97A3", t: Math.min(wa(0, "against"), 10) },
               { v: -1.8, label: "ROAMING MIDS", sub: "", col: JX.bad, t: wa(0, "one") - 8, champs: ["Twisted_Fate", "Galio", "Ryze", "Taliyah"] }]} />
      <Subs show={sub} ids={["T2n"]} texts={CT2.texts} clock={CT2} />
    </AbsoluteFill>
  );
};

/* ============================ [18n3] game 4: Chovy vs knight, both sides filled ============================
 * Ref: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g01 head-to-head box score two-player board, 2:20-2:30.
 * Frames opened: g01/strip_p01.jpg, g01/frames/f_02m29.25s.jpg. Measured: [F 2:21.75] board cuts in whole after a flash:
 *  a team-colour strip at each outer edge (orange left, navy right), a big player cut-out filling each third, the name
 *  small in caps at the top of each side; centre column on near-black: title in light condensed caps with a thin rule
 *  under it, then rows "value  STAT  value" in heavy white (values ~50 px, stat label ~30 px), the better side's value
 *  gets a green check badge and a small italic rank in brackets. Every row is filled on both sides (ay 23:37).
 * Ours: rows land on the words that say them (ay's screen-matches-speech rule) instead of all at once.
 * Data: analysis/models-v3/PLAN9-DATA.md section 1 + c13_final_every_lane_by_game.csv, Worlds 2026 final game 4:
 *  lane model −10.7 / +10.7; gold at 15 vs each other −1,209 / +1,209; kills + assists at 15 0 / 1 (Chovy 0/0/0 on Akali,
 *  knight 0/0/1 on Twisted Fate); kill participation (whole game) 54.5% (6 of 11) / 90.5% (19 of 21). */
const C183 = voClock9(["18n3"]);
export const P9_18N3_DUR = C183.dur + 15;
export const Game4Board: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C183;
  const rows = [
    { l: "−10.7", s: "LANE WIN CHANCE AT 15", r: "+10.7", t: wa(0, "eleven") },
    { l: "−1,209", s: "GOLD VS EACH OTHER AT 15", r: "+1,209", t: wa(0, "eleven") + 20 },
    { l: "0", s: "KILLS + ASSISTS AT 15", r: "1", t: wa(0, "single") },
    { l: "54.5%", s: "KILL PARTICIPATION", r: "90.5%", t: wa(0, "ninety") },
  ];
  const head = eo(f, 0, 6);
  const Side: React.FC<{ left: boolean }> = ({ left }) => (
    <div style={{ position: "absolute", left: left ? 0 : 1440, top: 0, width: 480, height: 1080, overflow: "hidden", opacity: head }}>
      <div style={{ position: "absolute", [left ? "left" : "right"]: 0, top: 0, width: 150, height: 1080, background: left ? "#C9962B" : "#1E5FA8" } as React.CSSProperties} />
      <div style={{ position: "absolute", left: left ? 60 : 20, top: 200, width: 400, height: 880, overflow: "hidden" }}>
        <Img src={staticFile(`players/${left ? "chovy" : "knight"}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 10%" }} />
      </div>
      <div style={{ position: "absolute", left: 0, width: 480, top: 40, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 30, letterSpacing: 1, color: JX.ink }}>{left ? "CHOVY · AKALI" : "KNIGHT · TWISTED FATE"}</div>
      <div style={{ position: "absolute", left: 0, width: 480, top: 84, textAlign: "center", fontFamily: INTER, fontWeight: 600, fontSize: 24, color: JX.mute }}>{left ? "GEN.G" : "BILIBILI GAMING"}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{ background: "#121314" }}>
      <Side left /><Side left={false} />
      <div style={{ position: "absolute", left: 480, width: 960, top: 0, height: 1080, background: "#0D0E0F" }} />
      <div style={{ position: "absolute", left: 480, width: 960, top: 46, textAlign: "center", fontFamily: OSW, fontWeight: 400, fontSize: 76, color: JX.ink, opacity: head }}>WORLDS FINAL · GAME 4</div>
      <div style={{ position: "absolute", left: 700, width: 520, top: 148, height: 2, background: "rgba(255,255,255,0.6)", opacity: head }} />
      {rows.map((r, i) => {
        const o = eo(f, r.t, 8), y = 230 + i * 190;
        const Check = <div style={{ width: 54, height: 54, borderRadius: "50%", background: "#3BB54A", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${0.6 + 0.4 * o})` }}>
          <svg width={30} height={30}><path d="M5 16 L12 23 L25 8" fill="none" stroke="#fff" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" /></svg></div>;
        return (
          <div key={i} style={{ position: "absolute", left: 480, width: 960, top: y, height: 150, opacity: o }}>
            <div style={{ position: "absolute", left: 0, width: 320, top: 6, textAlign: "right", fontFamily: INTER, fontWeight: 900, fontSize: 76, color: JX.ink }}>{r.l}</div>
            <div style={{ position: "absolute", left: 340, width: 280, top: 20, textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 34, lineHeight: 1.1, color: JX.ink }}>{r.s}</div>
            <div style={{ position: "absolute", left: 640, width: 320, top: 0, display: "flex", alignItems: "center", gap: 18 }}>
              <span style={{ fontFamily: INTER, fontWeight: 900, fontSize: 76, color: JX.ink }}>{r.r}</span>{Check}</div>
          </div>);
      })}
      <Subs show={sub} ids={["18n3"]} texts={C183.texts} clock={C183} />
    </AbsoluteFill>
  );
};

/* ============================ [8d] draft 7 number line, knight removed (ay 23:30 note on the 3:22 graph) ============================
 * Copied from D6b.tsx AboveExpectedLine (draft 7, the version ay liked), with knight taken out and the cue words moved to
 * plan 9's 8d line. Everything else unchanged. */
const UP = JX.good;
const ease = (f: number, a: number, n = 18) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: easeOut });
const Big: React.FC<{ children: React.ReactNode; size: number; col?: string; style?: React.CSSProperties }> = ({ children, size, col = JX.ink, style }) => (
  <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: size, lineHeight: 1, color: col, ...style }}>{children}</div>
);
/* ================================================= [8d] big series above expected, as a number line =================================================
 * Ref: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g06, 4:58: one value axis, each player a face sitting at
 * his number with the value beside it, and the leader left far out on his own (the big gap). Data (unchanged from the
 * draft 6 8d, analysis/chovy/series_*.csv, won minus the sum of Elo chances): Chovy 50 won / 50.7 expected (−0.7),
 * Faker 84 / 71.1 (+12.9); knight 66 / 58.6 (+7.4) after the models-v2 name merge (2 Dec). */
const C8d = voClock9(["8d"]);
export const P9_8D_DUR = C8d.dur + 24;
const NL9 = [
  { name: "CHOVY", src: "chovy.png", ring: JX.gold, v: -0.7, cue: "chovy", up: true },
  { name: "FAKER", src: "faker.png", ring: JX.red, v: 12.9, cue: "faker", up: true },
];
const NX0 = 420, NPX = 82, NY = 600; // x of 0, px per series
export const AboveExpectedP9: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8d;
  const head = k(f, 0, 10);
  const xv = (v: number) => NX0 + v * NPX;
  const fk = ease(f, wa(0, "faker"), 30), gap = k(f, wa(0, "thirteen"), 10), opp = k(f, wa(0, "exactly"), 10);
  // [8d] fact-check 2 Dec (models-v2/m4_trait.json): in worlds with no clutch, the luckiest of 203 players sits 2.67 luck
  // units up; at Faker's 126 series one unit is 12.9 / 2.6 = 5.0 series, so the luckiest reaches about +13.2.
  const lucky = k(f, wa(0, "luckiest"), 12), LUCK = 13.2;
  const gcol = lucky > 0.5 ? JX.grey : UP;
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 110, textAlign: "center", opacity: head }}>
        <Big size={60} style={{ letterSpacing: 3 }}>BIG SERIES WON ABOVE EXPECTED</Big>
        <Tiny col={JX.mute} size={22} style={{ marginTop: 12 }}>WHOLE CAREER</Tiny>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        <line x1={xv(-3)} x2={xv(15)} y1={NY} y2={NY} stroke={JX.ink} strokeOpacity={0.6} strokeWidth={4} />
        {[-2, 0, 2, 4, 6, 8, 10, 12, 14].map((v) => (
          <g key={v}>
            <line x1={xv(v)} x2={xv(v)} y1={NY - 12} y2={NY + 12} stroke={JX.ink} strokeOpacity={0.6} strokeWidth={3} />
            <text x={xv(v)} y={NY + 50} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={22} fill={JX.mute}>{v > 0 ? `+${v}` : v < 0 ? `−${-v}` : "0"}</text>
          </g>))}
        <line x1={xv(0)} x2={xv(0)} y1={NY - 300} y2={NY + 120} stroke={JX.ink} strokeOpacity={0.45} strokeWidth={3} strokeDasharray="12 10" />
      </svg>
      <div style={{ position: "absolute", left: xv(0) - 340, width: 320, top: NY + 92, textAlign: "right", opacity: opp }}><Tiny col={JX.ink} size={20}>EXACTLY AS MANY<br />AS EXPECTED</Tiny></div>
      {/* the gap between Faker and the pack */}
      <div style={{ position: "absolute", left: xv(0), width: xv(12.9) - xv(0), top: NY + 90, opacity: gap }}>
        <div style={{ height: 26, borderLeft: `5px solid ${gcol}`, borderRight: `5px solid ${gcol}`, borderBottom: `5px solid ${gcol}` }} />
        <div style={{ textAlign: "center", marginTop: 14 }}><Big size={72} col={gcol}>13 MORE THAN EXPECTED</Big></div>
      </div>
      {/* the luckiest of 200 players in a world with no clutch */}
      <div style={{ position: "absolute", left: xv(LUCK) - 3, top: NY - 60, width: 0, height: 160, borderLeft: `5px dashed ${JX.ink}`, opacity: lucky }} />
      <div style={{ position: "absolute", left: xv(LUCK) + 22, width: 440, top: NY + 66, textAlign: "left", opacity: lucky }}>
        <Tiny col={JX.ink} size={22}>THE LUCKIEST OF 200 PLAYERS<br />IF CLUTCH DIDN'T EXIST</Tiny>
      </div>
      {NL9.map((p, i) => {
        const o = k(f, wa(0, p.cue), 10);
        const v = p.name === "FAKER" ? p.v * fk : p.v;
        const x = xv(v), cy = p.up ? NY - 170 : NY + 150;
        return (
          <div key={i} style={{ opacity: o }}>
            <div style={{ position: "absolute", left: x - 2, top: Math.min(cy, NY), width: 4, height: Math.abs(cy - NY), background: JX.ink, opacity: 0.5 }} />
            <div style={{ position: "absolute", left: x - 11, top: NY - 11, width: 22, height: 22, borderRadius: "50%", background: p.name === "FAKER" ? gcol : JX.ink }} />
            <Face x={x} y={cy} r={70} col={p.ring} src={p.src} />
            <div style={{ position: "absolute", left: x - 150, width: 300, top: p.up ? cy - 158 : cy + 78, textAlign: "center" }}>
              <Big size={38}>{p.name}</Big>
              <Big size={36} col={p.name === "FAKER" ? gcol : JX.ink}>{p.v > 0 ? "+" : "−"}{Math.abs(p.v).toFixed(1)}</Big>
            </div>
          </div>
        );
      })}
      <Subs show={sub} ids={["8d"]} texts={C8d.texts} clock={C8d} />
    </AbsoluteFill>
  );
};

/* ============================ definition boards: [4n] lane model, [D2n] surprise pick, [H1] blindable vs high spread ============================
 * Ref: MachineLoLing "top champion blindability" 1:00-1:22 (chart-refs-2026-11-18/02 .../sheet-02.jpg, opened; 640 px
 *  tiles, 1080p re-save in the PC batch). Measured: near-black green-grey ground; a question title top left in white
 *  medium sans ("What is Blindability?"); a small grey lead-in ("My best simple definition:"); the definition in white
 *  under it; then one coloured line at a time on the voice (green "High blindability: ...", red "Low blindability: ...");
 *  a hard cut to a case-study card with champion icons side by side and "vs" between them.
 * Ours: same grammar, enlarged for a phone (ay draft 7 note 24), each line lands on the word that says it. */
type DefLine = { text: string; col: string; t: number; icon?: string };
const DefBoard: React.FC<{ f: number; q: string; lead?: string; def?: string; defT?: number; lines: DefLine[]; icons?: { c: string; l: string; t: number }[] }> = ({ f, q, lead, def, defT = 0, lines, icons }) => (
  <AbsoluteFill style={{ background: "#0C100F" }}>
    <div style={{ position: "absolute", left: 140, top: 110, fontFamily: INTER, fontWeight: 600, fontSize: 72, color: "#F2F2EE", opacity: eo(f, 0, 8) }}>{q}</div>
    {lead && <div style={{ position: "absolute", left: 140, top: 230, fontFamily: INTER, fontWeight: 500, fontSize: 30, color: "#9AA19E", opacity: eo(f, defT, 8) }}>{lead}</div>}
    {def && <div style={{ position: "absolute", left: 140, top: 278, width: 1500, fontFamily: INTER, fontWeight: 500, fontSize: 44, lineHeight: 1.3, color: "#F2F2EE", opacity: eo(f, defT, 8) }}>{def}</div>}
    {lines.map((l, i) => (
      <div key={i} style={{ position: "absolute", left: 140, top: (def ? 440 : 300) + i * 112, width: 1640, display: "flex", alignItems: "center", gap: 24, opacity: eo(f, l.t, 8) }}>
        {l.icon && <Img src={staticFile(`champions/${l.icon}`)} style={{ width: 84, height: 84, borderRadius: 8 }} />}
        <div style={{ fontFamily: INTER, fontWeight: 500, fontSize: 40, lineHeight: 1.25, color: l.col }}>{l.text}</div>
      </div>))}
    {icons && <div style={{ position: "absolute", left: 1300, top: 430, width: 480, display: "flex", justifyContent: "center", gap: 40 }}>
      {icons.map((c, i) => (
        <div key={i} style={{ textAlign: "center", opacity: eo(f, c.t, 8) }}>
          <Img src={staticFile(`champions/${c.c}`)} style={{ width: 170, height: 170, borderRadius: 10 }} />
          <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: 30, color: "#F2F2EE", marginTop: 10 }}>{c.l}</div>
        </div>))}
    </div>}
  </AbsoluteFill>
);
const G_ = "#5CC48A", R_ = "#E0575B", W_ = "#F2F2EE";

/* [4n] Data: c10 lane model (analysis/models-v3/c10_lane_wp_full.json): inputs at 15 min, tested on 2,843 unseen games, 73.2% right. */
const C4N = voClock9(["4n"]);
export const P9_4N_DUR = C4N.dur + 15;
export const LaneModelBoard: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C4N;
  return (
    <AbsoluteFill>
      <DefBoard f={f} q="How good was a lane, really?" lead="The lane model looks at every lane at 15 minutes:" defT={wa(0, "built")}
        lines={[
          { text: "Gold, XP, CS, kills minus deaths", col: W_, t: wa(0, "gold", 2) },
          { text: "First blood, first dragon", col: W_, t: wa(0, "first") },
          { text: "How strong both teams are (Elo)", col: W_, t: wa(0, "strong") },
          { text: "= a chance to win the game", col: G_, t: wa(0, "turns") },
          { text: "Tested on 2,843 games it never saw: 73% right", col: G_, t: wa(0, "seventy") },
        ]} />
      <Subs show={sub} ids={["4n"]} texts={C4N.texts} clock={C4N} />
    </AbsoluteFill>
  );
};

/* [D2n] Data: PLAN9-DATA.md section 4: 60-day rule, LCK/LPL/LEC/LCS/MSI/Worlds, March 2017 to Nov 2026, 1,824 surprise picks. */
const CD2N = voClock9(["D2n"]);
export const P9_D2N_DUR = CD2N.dur + 15;
export const SurpriseDef: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CD2N;
  return (
    <AbsoluteFill>
      <DefBoard f={f} q="What is a surprise pick?" lead="For this video:" def="A champion nobody had played in a major league, or at Worlds or MSI, in the last two months." defT={wa(0, "for")}
        lines={[{ text: "Since 2017: 1,824 of them", col: G_, t: wa(0, "eighteen") }]} />
      <Subs show={sub} ids={["D2n"]} texts={CD2N.texts} clock={CD2N} />
    </AbsoluteFill>
  );
};

/* [H1] Data: c14_graph_bot_champion_spread.csv (Ezreal true spread 0.0, 3,871 games). The reference's own topic. */
const CH1 = voClock9(["H1"]);
export const P9_H1_DUR = CH1.dur + 15;
export const BlindableDef: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CH1;
  return (
    <AbsoluteFill>
      <DefBoard f={f} q="Blindable vs high spread" lead="Two kinds of champion:" defT={wa(0, "know")}
        lines={[
          { text: "Blindable: fine into almost anything, so pick it early", col: G_, t: wa(0, "blindable", 2) },
          { text: "High spread: great in the right matchup, terrible in the wrong one", col: R_, t: wa(0, "high", 2) },
          { text: "So you save it for last, when you can see what it's going into", col: W_, t: wa(0, "save") },
        ]} />
      <Subs show={sub} ids={["H1"]} texts={CH1.texts} clock={CH1} />
    </AbsoluteFill>
  );
};

/* ============================ [C6] Worlds 2026: every player's skill, Faker 6th of 60 ============================
 * Ref: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g06 dot-plot crafted EPM swarm, 4:58-5:14. Frames opened:
 *  g06/strip_p01.jpg, g06/frames/f_05m13.50s.jpg. Measured: warm near-black ground; heavy white caps title over the swarm;
 *  value axis up the left (+1.0 steps, thin grid); every player a small hollow white ring, packed sideways where values
 *  are close; the two players he talks about sit at the top as small face badges with their value beside them; the
 *  population named under the axis in light italic caps ("TOP 150 PLAYERS IN THE NBA"); rings rain in bottom to top.
 * Ours: one swarm (60 players), Faker as the face; his normal shown as a grey ring with an arrow up to his Worlds value.
 * Data: analysis/models-v3/c16_graph_worlds2026_skill_vs_normal.csv (GOAT Skill rating, 8+ games): Faker 0.75, normal −0.08. */
const CC6 = voClock9(["C6"]);
export const P9_C6_DUR = CC6.dur + 15;
const CC6b = voClock9(["C6b"]);
export const P9_C6B_DUR = CC6b.dur + 15;
/* ay 06:41: the Faker beat (C6) finishes before the 369 beat (C5, C6b). C6 lights Faker only; C6b opens on the
   finished Faker state and lights 369. */
export const WorldsSwarm: React.FC<{ sub?: boolean }> = (p) => <WorldsSwarmPart {...p} part="faker" />;
export const WorldsSwarm369: React.FC<{ sub?: boolean }> = (p) => <WorldsSwarmPart {...p} part="369" />;
const MID_AGE: Record<string, number> = { Faker: 30.52, Rookie: 29.68, Caps: 26.99, knight: 26.48, ShowMaker: 26.31, Chovy: 25.7, Shanks: 25.51, Zeka: 23.96, Tutsz: 23.91, Pout: 23.12, Creme: 22.92, Feisty: 22.9, Quid: 22.55, Jojopyun: 22.12, Saint: 21.87, Loki: 21.64, kyeahoo: 21.25, Chika: 20.8, Dire: 19.98 };
const WorldsSwarmPart: React.FC<{ sub?: boolean; part: "faker" | "369" }> = ({ sub = true, part }) => {
  const f = useCurrentFrame();
  const CK = part === "faker" ? CC6 : CC6b;
  const { wa } = CK;
  const lo = -0.4, hi = 0.8, Y0 = 930, Y1 = 230, CX = 960, R = 13;
  const y = (v: number) => Y0 - ((v - lo) / (hi - lo)) * (Y0 - Y1);
  // simple beeswarm: place each ring at its y, nudge sideways until it doesn't overlap a placed one
  const pts: { x: number; y: number; p: string; v: number }[] = [];
  [...(W26 as { p: string; v: number }[])].sort((a, b) => a.v - b.v).forEach((d) => {
    const yy = y(d.v);
    for (let k2 = 0; k2 < 60; k2++) {
      const x = CX + (k2 === 0 ? 0 : (k2 % 2 ? 1 : -1) * Math.ceil(k2 / 2) * (R * 2 + 4));
      if (pts.every((q) => (q.x - x) ** 2 + (q.y - yy) ** 2 >= (2 * R + 3) ** 2)) { pts.push({ x, y: yy, p: d.p, v: d.v }); break; }
    }
  });
  const rain = (i: number) => part === "369" ? 1 : eo(f, 6 + i * 0.8, 8);
  const fk = pts.find((q) => q.p === "Faker")!;
  const lit = part === "369" ? 1 : eo(f, wa(0, "eighth"), 10), lit369 = part === "369" ? eo(f, 8, 12) : 0;
  const t69 = pts.find((q) => q.p === "369")!;
  // 9.8 (ay P33): on "oldest" the SAME swarm turns into an age chart: the other roles fade, the 19 mids slide to their age
  // (same beeswarm rule, age up the left), the title swaps and Faker's face moves to the top as the oldest mid.
  // Ref for the move: the swarm re-sorting in place, Jxmy GPH4nK5sQ-8 g06 (one chart, rings move, nothing cuts).
  // Ages on 14 Nov 2026: models-v3/c30_worlds2026_mid_ages.csv (Leaguepedia birthdates).
  const m = part === "faker" ? io(f, wa(0, "oldest") - 12, 20) : 0;
  const ya = (a: number) => Y0 - ((a - 19.5) / (31 - 19.5)) * (Y0 - Y1);
  const apts: Record<string, { x: number; y: number }> = {};
  const placed: { x: number; y: number }[] = [];
  Object.entries(MID_AGE).sort((p1, p2) => p1[1] - p2[1]).forEach(([n, a]) => {
    const yy = ya(a);
    for (let k2 = 0; k2 < 40; k2++) {
      const x = CX + (k2 === 0 ? 0 : (k2 % 2 ? 1 : -1) * Math.ceil(k2 / 2) * (R * 2 + 4));
      if (placed.every((q) => (q.x - x) ** 2 + (q.y - yy) ** 2 >= (2 * R + 3) ** 2)) { placed.push({ x, y: yy }); apts[n] = { x, y: yy }; break; }
    }
  });
  const mv = (q: { x: number; y: number; p: string }) => { const z = apts[q.p]; return z ? { x: q.x + (z.x - q.x) * m, y: q.y + (z.y - q.y) * m } : q; };
  const fkm = mv(fk);
  return (
    <AbsoluteFill style={{ background: "#1A1816" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 70, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 60, letterSpacing: 2, color: JX.ink, opacity: (part === "369" ? 1 : eo(f, 0, 8)) * Math.max(0, 1 - 2 * m) }}>SKILL RATING AT WORLDS 2026</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 70, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 60, letterSpacing: 2, color: JX.ink, opacity: Math.max(0, 2 * m - 1) }}>AGE OF EVERY MID AT WORLDS 2026</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[-0.25, 0, 0.25, 0.5, 0.75].map((v) => (<g key={v}><line x1={620} x2={1300} y1={y(v)} y2={y(v)} stroke="rgba(255,255,255,0.08)" strokeWidth={2} />
          <text x={600} y={y(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={600} fontSize={24} fill={AX} opacity={1 - m}>{fmt(v, 2)}</text></g>))}
        {[20, 22, 24, 26, 28, 30].map((a) => <text key={"a" + a} x={600} y={ya(a) + 7} textAnchor="end" fontFamily={INTER} fontWeight={600} fontSize={24} fill={AX} opacity={m}>{a}</text>)}
        <text x={520} y={(Y0 + Y1) / 2} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} fill={AX} opacity={m} transform={`rotate(-90 520 ${(Y0 + Y1) / 2})`}>AGE</text>
        <line x1={620} x2={1300} y1={Y0 + 30} y2={Y0 + 30} stroke="rgba(255,255,255,0.7)" strokeWidth={3} />
        {pts.map((q, i) => q.p === "Faker" ? null : <circle key={i} cx={mv(q).x} cy={mv(q).y} r={R - 2} fill={q.p === "369" ? `rgba(237,235,230,${lit369})` : "none"} stroke="#EDEBE6" strokeWidth={3} opacity={q.p === "369" ? Math.max(rain(i) * (1 - 0.5 * lit), lit369) : rain(i) * (1 - 0.5 * lit) * (apts[q.p] ? 1 + m : 1 - m)} />)}
        <line x1={t69.x - 20} x2={440} y1={t69.y} y2={t69.y} stroke={JX.ink} strokeWidth={2} opacity={lit369 * 0.7} />
        {/* leader from the label to Faker */}
        <line x1={fkm.x + 34} x2={1370} y1={fkm.y} y2={fkm.y} stroke={JX.ink} strokeWidth={2} opacity={lit * 0.7} />
      </svg>
      <div style={{ position: "absolute", left: 40, width: 380, top: t69.y - 32, textAlign: "right", opacity: lit369 }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink, lineHeight: 1 }}>369</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.mute }}>TOP ESPORTS</div>
      </div>
      <div style={{ opacity: Math.max(rain(40), lit) }}><Disc x={fkm.x} y={fkm.y} r={28} col={JX.red} img="faker.png" /></div>
      <div style={{ position: "absolute", left: 1385, width: 400, top: fkm.y - 32, textAlign: "left", opacity: lit }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink, lineHeight: 1 }}>FAKER</div>
        <div style={{ position: "relative", height: 30 }}>
          <div style={{ position: "absolute", fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.good, opacity: 1 - m, whiteSpace: "nowrap" }}>8TH OF 96 · 2ND MID</div>
          <div style={{ position: "absolute", fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.good, opacity: m, whiteSpace: "nowrap" }}>30 · THE OLDEST MID</div></div>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: Y0 + 50, textAlign: "center", fontFamily: INTER, fontStyle: "italic", fontWeight: 300, fontSize: 34, color: JX.ink, opacity: (part === "369" ? 1 : eo(f, 0, 8)) * (1 - m) }}>EVERY PLAYER AT WORLDS 2026, ON THEIR WORLDS GAMES ONLY</div>
      {part === "369" && (() => { const tv = eo(f, wa(0, "outplayed"), 10); return (
        <div style={{ position: "absolute", left: 40, width: 400, top: t69.y + 40, textAlign: "right", opacity: tv, fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.mute, lineHeight: 1.5 }}>
          <div>VS BLG · SWISS · TES WON 2-1</div>
          <div><span style={{ fontFamily: OSW, fontSize: 40, color: JX.ink }}>8/4/14</span>  369</div>
          <div><span style={{ fontFamily: OSW, fontSize: 40, color: JX.ink, opacity: 0.6 }}>3/5/10</span>  BIN</div>
        </div>); })()}
      <Subs show={sub} ids={[part === "faker" ? "C6" : "C6b"]} texts={CK.texts} clock={CK} />
    </AbsoluteFill>
  );
};

/* ============================ [19n] the whole final: Chovy vs knight (ay 04:56: not just game 4, not only CS) ============================
 * Ref: same reference as 18n3, Jxmy GPH4nK5sQ-8 g01 head-to-head board (frames g01/strip_p01.jpg, f_02m29.25s.jpg); a new
 * board with new rows, not the 18n3 clip again. Each side's value lands on the word that says it.
 * Data: c18_final_chovy_knight_by_game.csv: deaths 1+6+6+4 = 17 vs 2+1+2+1 = 6; gold vs each other at 15 by game
 *  +42, −785, −129, −1,209 (Chovy behind in 3 of 4); PLAN9-DATA section 1: kill participation whole final 67.3% (normal
 *  2026 66.2%) vs knight 84.4% (normal 69.7%). */
const C19S = voClock9(["19n"]);
export const P9_19NS_DUR = C19S.dur + 15;
export const SeriesBoard: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C19S;
  const rows = [
    { l: "17", s: "DEATHS", r: "6", tl: wa(0, "seventeen"), tr: wa(0, "six"), nl: "", nr: "" },
    { l: "3 OF 4", s: "GAMES BEHIND IN GOLD AT 15", r: "1 OF 4", tl: wa(0, "three"), tr: wa(0, "three") + 12, nl: "", nr: "" },
    { l: "67%", s: "KILL PARTICIPATION", r: "84%", tl: wa(0, "two"), tr: wa(0, "eighty"), nl: "NORMAL 66%", nr: "NORMAL 70%", tnl: wa(0, "normal"), tnr: wa(0, "normal", 2) },
  ];
  const head = eo(f, 0, 6);
  const Side: React.FC<{ left: boolean }> = ({ left }) => (
    <div style={{ position: "absolute", left: left ? 0 : 1440, top: 0, width: 480, height: 1080, overflow: "hidden", opacity: head }}>
      <div style={{ position: "absolute", [left ? "left" : "right"]: 0, top: 0, width: 150, height: 1080, background: left ? "#C9962B" : "#1E5FA8" } as React.CSSProperties} />
      <div style={{ position: "absolute", left: left ? 60 : 20, top: 200, width: 400, height: 880, overflow: "hidden" }}>
        <Img src={staticFile(`players/${left ? "chovy" : "knight"}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 10%" }} />
      </div>
      <div style={{ position: "absolute", left: 0, width: 480, top: 40, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 30, letterSpacing: 1, color: JX.ink }}>{left ? "CHOVY" : "KNIGHT"}</div>
      <div style={{ position: "absolute", left: 0, width: 480, top: 84, textAlign: "center", fontFamily: INTER, fontWeight: 600, fontSize: 24, color: JX.mute }}>{left ? "GEN.G" : "BILIBILI GAMING"}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{ background: "#121314" }}>
      <Side left /><Side left={false} />
      <div style={{ position: "absolute", left: 480, width: 960, top: 0, height: 1080, background: "#0D0E0F" }} />
      <div style={{ position: "absolute", left: 480, width: 960, top: 46, textAlign: "center", fontFamily: OSW, fontWeight: 400, fontSize: 76, color: JX.ink, opacity: head }}>WORLDS FINAL · ALL 4 GAMES</div>
      <div style={{ position: "absolute", left: 700, width: 520, top: 148, height: 2, background: "rgba(255,255,255,0.6)", opacity: head }} />
      {rows.map((r, i) => {
        const ol = eo(f, r.tl, 8), or = eo(f, r.tr, 8), os = Math.max(ol, or), y = 250 + i * 230;
        const Check = <div style={{ width: 54, height: 54, borderRadius: "50%", background: "#3BB54A", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${0.6 + 0.4 * or})` }}>
          <svg width={30} height={30}><path d="M5 16 L12 23 L25 8" fill="none" stroke="#fff" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" /></svg></div>;
        return (
          <div key={i} style={{ position: "absolute", left: 480, width: 960, top: y, height: 200 }}>
            <div style={{ position: "absolute", left: 0, width: 320, top: 6, textAlign: "right", fontFamily: INTER, fontWeight: 900, fontSize: 70, color: JX.ink, opacity: ol }}>{r.l}</div>
            {r.nl && <div style={{ position: "absolute", left: 0, width: 320, top: 96, textAlign: "right", fontFamily: INTER, fontWeight: 700, fontSize: 26, color: JX.mute, opacity: eo(f, r.tnl!, 8) }}>{r.nl}</div>}
            <div style={{ position: "absolute", left: 340, width: 280, top: 20, textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 34, lineHeight: 1.1, color: JX.ink, opacity: os }}>{r.s}</div>
            <div style={{ position: "absolute", left: 640, width: 320, top: 0, display: "flex", alignItems: "center", gap: 18, opacity: or }}>
              <span style={{ fontFamily: INTER, fontWeight: 900, fontSize: 70, color: JX.ink }}>{r.r}</span>{Check}</div>
            {r.nr && <div style={{ position: "absolute", left: 640, width: 320, top: 96, fontFamily: INTER, fontWeight: 700, fontSize: 26, color: JX.mute, opacity: eo(f, r.tnr!, 8) }}>{r.nr}</div>}
          </div>);
      })}
      <Subs show={sub} ids={["19n"]} texts={C19S.texts} clock={C19S} />
    </AbsoluteFill>
  );
};

/* ============================ [8n] the fifteen mids (ay 04:56: "what 15 mids did you check?") ============================
 * Ref: Jxmy Rlyp8PLqFS0 g07 diverging bars, one signed value per player from a zero line (the shape 3n follows), laid on its
 * side so fifteen names fit, as in 4lbvnNVGd-I g05's grammar (green above, red below, flat ends). Names come up on "fifteen",
 * the named five brighten on their names, bars grow on "Chovy", Xiaohu and knight on "Xiaohu", Faker on his second mention.
 * Per-bar numbers are left off (never said); Chovy's "1.6x" lands on "one and a half".
 * Data: analysis/models-v3/c7b_graph_mids_skill_vs_own_gap_lost_as_fav.csv (gap = own drop minus teammates' drop, Skill
 *  rating, mids with 8+ best-of-fives lost as the favourite). Chovy −0.49 own vs −0.30 teammates (1.63x). */
const C8N = voClock9(["8n"]);
export const P9_8N_DUR = C8N.dur + 15;
const MIDS: [string, number][] = [["Chovy", -0.186], ["Xiaohu", -0.167], ["knight", -0.162], ["ShowMaker", -0.153], ["Perkz", -0.115], ["Caps", -0.074], ["Jensen", -0.054],
  ["Faker", -0.03], ["Jojopyun", -0.007], ["Humanoid", 0.05], ["Creme", 0.051], ["Rookie", 0.054], ["Scout", 0.09], ["Bdd", 0.163], ["Yagao", 0.25]];
export const MidsGap: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8N;
  const Z = 1060, S = 1500, TOP = 236, RH = 50;
  const tNames = wa(0, "mid"), tBars = wa(0, "chovy"), tXk = wa(0, "xiaohu"), tFaker = wa(0, "faker", 2);
  const named: Record<string, number> = { Faker: wa(0, "faker"), Caps: wa(0, "caps"), ShowMaker: wa(0, "showmaker"), Rookie: wa(0, "rookie"), knight: wa(0, "knight") };
  const g = eo(f, tBars, 22);
  return (
    <Ground>
      <BoxTitle t="MIDS WHOSE TEAM LOST A SERIES IT WAS FAVOURED IN" sub="HOW MUCH FURTHER HE DROPPED THAN HIS TEAMMATES · SKILL RATING" o={eo(f, 0, 10)} cx={960} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g opacity={eo(f, tBars - 6, 10)}>
          {[-0.2, -0.1, 0, 0.1, 0.2].map((v) => (<g key={v}><line x1={Z + v * S} x2={Z + v * S} y1={TOP - 10} y2={TOP + 15 * RH} stroke={v === 0 ? "rgba(255,255,255,0.45)" : GRID} strokeWidth={2} />
            <text x={Z + v * S} y={TOP + 15 * RH + 34} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={24} fill={AX}>{v === 0 ? "0" : fmt(v)}</text></g>))}
          <text x={Z - 160} y={TOP + 15 * RH + 70} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={24} fill="#CFCBC0">DROPPED MORE</text>
          <text x={Z + 160} y={TOP + 15 * RH + 70} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={24} fill="#CFCBC0">DROPPED LESS</text>
        </g>
        {MIDS.map(([n, v], i) => {
          const y = TOP + i * RH, on = eo(f, tNames + i, 8);
          const lit = n === "Chovy" ? eo(f, tBars, 8) : n === "Xiaohu" || n === "knight" ? eo(f, tXk, 8) : n === "Faker" ? eo(f, tFaker, 8) : 0;
          const said = named[n] !== undefined ? eo(f, named[n], 6) : 0;
          const col = n === "Chovy" ? JX.gold : lit > 0.5 ? "#E8E4D8" : "#6E7378";
          const w = v * S * g;
          const nameCol = n === "Chovy" ? JX.gold : lit > 0.5 || said > 0.5 ? "#F4F1E8" : "#9AA0A6";
          return (
            <g key={n} opacity={on}>
              <text x={560} y={y + 32} textAnchor="end" fontFamily={INTER} fontWeight={n === "Chovy" || lit > 0.5 ? 900 : 700} fontSize={30} fill={nameCol}>{n}</text>
              <rect x={w < 0 ? Z + w : Z} y={y + 8} width={Math.abs(w)} height={RH - 16} fill={col} />
            </g>);
        })}
      </svg>
      <div style={{ position: "absolute", left: 1300, top: TOP + 10, width: 520, opacity: eo(f, wa(0, "one", 1), 10), fontFamily: INTER }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.gold, lineHeight: 1 }}>1.6×</div>
        <div style={{ fontWeight: 700, fontSize: 26, color: "#CFCBC0", marginTop: 8 }}>CHOVY'S DROP VS HIS TEAMMATES'</div>
      </div>
      <Subs show={sub} ids={["8n"]} texts={C8N.texts} clock={C8N} />
    </Ground>
  );
};

/* ============================ [U2] underdogs from behind (ay 05:09: they're usually behind, not ahead) ============================
 * Ref: Jxmy eatF7QHwga4 g08 pill bars (as T2, a different chart): two values on one axis, the narrated one in the accent.
 * Data: analysis/models-v3/c4b_ahead_underdog.json "underdog_behind": underdogs behind in gold at 15 won 19.5% of normal games
 *  and 21.7% of big games; +0.5 points after adjusting for the size of the gap (−1.3 to +2.4), so no difference. */
const CU2 = voClock9(["U2"]);
export const P9_U2_DUR = CU2.dur + 15;
export const UnderdogBehind: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CU2;
  return (
    <AbsoluteFill>
      <Pills f={f} title="UNDERDOGS BEHIND IN GOLD AT 15" sub="HOW OFTEN THEY STILL WON THE GAME" ax="WON (%)" max={30} step={5} unit="%"
        bars={[{ v: 21.7, label: "BIG GAMES", sub: "PLAYOFFS AND INTERNATIONALS", col: JX.gold, t: wa(0, "big") },
               { v: 19.5, label: "NORMAL GAMES", sub: "REGULAR SEASON", col: "#8E97A3", t: wa(0, "normal") }]} />
      <Subs show={sub} ids={["U2"]} texts={CU2.texts} clock={CU2} />
    </AbsoluteFill>
  );
};

/* ============================ [38] how the lane model turns leads into a win chance (ay 05:12: show the maths) ============================
 * Refs: MachineLoLing "What is Blindability?" definition board (sheet-02, 1:00-1:22: the term, then each part of the method
 *  appearing as it is said) for the inputs and weights on the left; Jxmy E-F0qcmdWRA g05 line chart (a single line on real
 *  axes, a dot riding it) for the S-curve on the right.
 * Data: analysis/models-v3/c10_lane_wp_full.json coefficients (log-odds per 1,000 gold): bot gold 0.511, mid gold 0.334,
 *  first dragon 0.565. Los Ratones' ten games behind at 15: c17_los_ratones_games_at_15.csv (p15, win); expected 2.1 wins,
 *  P(5 or more) = 0.034 (about 1 in 30, exact sum over the ten games' chances). Weights drawn as bars, no numbers (unsaid). */
const C38 = voClock9(["38"]);
export const P9_38_DUR = C38.dur + 15;
const LR10: [number, number][] = [[9.3, 0], [20.9, 1], [24.8, 1], [25.2, 1], [23.2, 0], [15.9, 1], [33.5, 1], [7.3, 0], [39.7, 0], [10.2, 0]];
export const ModelMaths: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C38;
  const inputs: [string, number][] = [["GOLD", wa(0, "gold")], ["XP", wa(0, "xp")], ["CS", wa(0, "cs")], ["KILLS", wa(0, "kills")], ["FIRST DRAGON", wa(0, "dragon")], ["BOTH TEAMS' ELO", wa(0, "elo")]];
  const weights: [string, number, number, string][] = [["1,000 GOLD IN BOT LANE", 0.511, wa(0, "thousand"), "#E8E4D8"], ["1,000 GOLD IN MID", 0.334, wa(0, "mid"), "#8E97A3"], ["FIRST DRAGON", 0.565, wa(0, "dragon", 2), JX.gold]];
  const tCurve = wa(0, "squeezes"), tDots = wa(0, "ten"), tTwo = wa(0, "two"), tThirty = wa(0, "thirty"), tWon = wa(0, "won");
  // curve panel
  const X0 = 1000, X1 = 1800, Y0 = 860, Y1 = 300, LO = -4, HI = 4;
  const px = (z: number) => X0 + ((z - LO) / (HI - LO)) * (X1 - X0), py = (p: number) => Y0 - p * (Y0 - Y1);
  const sig = (z: number) => 1 / (1 + Math.exp(-z));
  const draw = io(f, tCurve, 30);
  const pts: string[] = []; for (let i = 0; i <= 80 * draw; i++) { const z = LO + (i / 80) * (HI - LO); pts.push(`${px(z)},${py(sig(z))}`); }
  const ITAL: React.CSSProperties = { fontFamily: INTER, fontStyle: "italic", fontWeight: 800 };
  return (
    <Ground>
      <BoxTitle t="HOW THE LANE MODEL WORKS" sub="LOGISTIC REGRESSION" o={eo(f, 0, 10)} cx={960} />
      {/* inputs */}
      <div style={{ position: "absolute", left: 110, top: 250, width: 780 }}>
        <div style={{ ...ITAL, fontSize: 26, color: "#CFCBC0", opacity: eo(f, inputs[0][1] - 6, 8) }}>EVERY LEAD AT 15 MINUTES</div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 14, marginTop: 14 }}>
          {inputs.map(([t, at]) => (
            <div key={t} style={{ opacity: eo(f, at, 8), transform: `translateY(${(1 - eo(f, at, 8)) * 10}px)`, background: "#2A2C28", border: "2px solid rgba(255,255,255,0.25)", borderRadius: 8, padding: "8px 16px", fontFamily: OSW, fontWeight: 600, fontSize: 34, color: CREAM }}>{t}</div>))}
        </div>
      </div>
      {/* weights */}
      <div style={{ position: "absolute", left: 110, top: 520, width: 780 }}>
        <div style={{ ...ITAL, fontSize: 26, color: "#CFCBC0", opacity: eo(f, weights[0][2] - 6, 8) }}>POINTS TOWARDS WINNING</div>
        {weights.map(([t, v, at, col], i) => (
          <div key={t} style={{ marginTop: 22, opacity: eo(f, at, 8) }}>
            <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 28, color: col === JX.gold ? JX.gold : CREAM }}>{t}</div>
            <div style={{ marginTop: 6, height: 34, width: 1100 * v * io(f, at, 20), background: col, borderRadius: 4 }} />
          </div>))}
      </div>
      {/* S-curve */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, tCurve - 6, 10) }}>
        {[0, 0.5, 1].map((p) => (<g key={p}><line x1={X0} x2={X1} y1={py(p)} y2={py(p)} stroke={p === 0.5 ? "rgba(255,255,255,0.3)" : GRID} strokeWidth={2} strokeDasharray={p === 0.5 ? "8 8" : undefined} />
          <text x={X0 - 14} y={py(p) + 8} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={24} fill={AX}>{Math.round(p * 100)}%</text></g>))}
        <line x1={X0} x2={X1} y1={Y0} y2={Y0} stroke="rgba(255,255,255,0.45)" strokeWidth={2} />
        <text x={(X0 + X1) / 2} y={Y0 + 50} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={24} fill="#CFCBC0">TOTAL POINTS  →</text>
        <text transform={`translate(${X0 - 90} ${(Y0 + Y1) / 2}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={24} fill="#CFCBC0">CHANCE TO WIN</text>
        <polyline points={pts.join(" ")} fill="none" stroke={CREAM} strokeWidth={5} strokeLinecap="round" />
        {LR10.map(([p, w], i) => {
          const z = Math.log(p / (100 - p)), o = eo(f, tDots + i * 2, 8), lit = w ? eo(f, tWon + i, 8) : 0;
          const col = lit > 0.5 ? "#2FB82F" : JX.gold;
          return <circle key={i} cx={px(z)} cy={py(p / 100)} r={14 * o} fill={col} stroke="#141513" strokeWidth={3} opacity={o} />;
        })}
      </svg>
      <div style={{ position: "absolute", left: X0, top: 960, width: 820, display: "flex", gap: 40, fontFamily: INTER }}>
        <div style={{ opacity: eo(f, tTwo, 8) }}><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 48, color: CREAM }}>≈ 2</span><span style={{ fontWeight: 700, fontSize: 24, color: "#CFCBC0" }}>  WINS EXPECTED</span></div>
        <div style={{ opacity: eo(f, tThirty, 8) }}><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 48, color: CREAM }}>1 IN 30</span><span style={{ fontWeight: 700, fontSize: 24, color: "#CFCBC0" }}>  FOR 5+</span></div>
        <div style={{ opacity: eo(f, tWon, 8) }}><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 48, color: "#2FB82F" }}>5</span><span style={{ fontWeight: 700, fontSize: 24, color: "#CFCBC0" }}>  WON</span></div>
      </div>
      <div style={{ position: "absolute", left: X0, top: 250, width: 800, ...ITAL, fontSize: 26, color: "#CFCBC0", opacity: eo(f, tDots - 6, 8) }}>LOS RATONES, 10 GAMES BEHIND AT 15</div>
      <Subs show={sub} ids={["38"]} texts={C38.texts} clock={C38} />
    </Ground>
  );
};

/* ============================ [F2] deciding games: game 1 vs game 5 of the same fearless series (ay 05:25) ============================
 * Ref: Jxmy GPH4nK5sQ-8 g01 head-to-head board grammar ("value  STAT  value", the narrated side marked), here with the two
 *  games as the sides instead of two players. Data: analysis/models-v3/PLAN9-DATA.md 14b (c18_deciders.py), fearless
 *  best of fives 2025-26: players on a champion they'd played 0-4 times 1.8 → 3.0; minutes 32.9 → 33.0; kills a minute
 *  0.84 → 0.82; gold gap at 15 (size) 1,396 → 1,889. */
const CF2N = voClock9(["F2"]);
export const P9_F2N_DUR = CF2N.dur + 15;
export const DeciderBoard: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CF2N;
  const rows = [
    { l: "1.8", s: "PLAYERS ON A CHAMPION THEY'D PLAYED 0-4 TIMES", r: "3.0", t: wa(0, "three"), hot: true },
    { l: "32.9", s: "MINUTES", r: "33.0", t: wa(0, "longer", 2), hot: false },
    { l: "0.84", s: "KILLS A MINUTE", r: "0.82", t: wa(0, "kills"), hot: false },
    { l: "1,396", s: "GOLD GAP AT 15", r: "1,889", t: wa(0, "bigger"), hot: true },
  ];
  const head = eo(f, 0, 8);
  return (
    <Ground>
      <BoxTitle t="FEARLESS BEST OF FIVES, SAME SERIES" sub="2025-2026 · 85 SERIES THAT WENT TO GAME 5" o={head} cx={960} />
      <div style={{ position: "absolute", left: 360, width: 360, top: 220, textAlign: "center", fontFamily: OSW, fontWeight: 600, fontSize: 52, color: JX.mute, opacity: head }}>GAME 1</div>
      <div style={{ position: "absolute", left: 1200, width: 360, top: 220, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 52, color: JX.gold, opacity: head }}>GAME 5</div>
      {rows.map((r, i) => {
        const o = eo(f, r.t, 8), y = 330 + i * 165;
        return (
          <div key={i} style={{ position: "absolute", left: 0, width: 1920, top: y, height: 140, opacity: o }}>
            <div style={{ position: "absolute", left: 360, width: 360, top: 10, textAlign: "center", fontFamily: INTER, fontWeight: 900, fontSize: 72, color: JX.ink }}>{r.l}</div>
            <div style={{ position: "absolute", left: 760, width: 400, top: 22, textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 32, lineHeight: 1.1, color: JX.ink }}>{r.s}</div>
            <div style={{ position: "absolute", left: 1200, width: 360, top: 10, textAlign: "center", fontFamily: INTER, fontWeight: 900, fontSize: 72, color: r.hot ? JX.gold : JX.ink }}>{r.r}</div>
            <div style={{ position: "absolute", left: 360, width: 1200, top: 128, height: 2, background: GRID }} />
          </div>);
      })}
      <Subs show={sub} ids={["F2"]} texts={CF2N.texts} clock={CF2N} />
    </Ground>
  );
};

/* [F3] scaling in deciders. Ref: Jxmy eatF7QHwga4 g08 pill bars (signed, negatives hang down). Data: PLAN9-DATA 14b
 * (c18): out-scaling the enemy is worth +1.6 points in other fearless games and 5.1 less in fearless deciders (−3.5). */
const CF3N = voClock9(["F3"]);
export const P9_F3N_DUR = CF3N.dur + 15;
export const ScalingDeciders: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CF3N;
  return (
    <AbsoluteFill>
      <Pills f={f} title="OUT-SCALING THE ENEMY" sub="POINTS OF WIN CHANCE · FEARLESS 2025-2026" ax="POINTS" max={3} min={-5} step={1} unit="" signed
        bars={[{ v: 1.6, label: "OTHER GAMES", sub: "GAME 1 TO GAME 4", col: "#8E97A3", t: wa(0, "other") },
               { v: -3.5, label: "DECIDERS", sub: "GAME 5 OR GAME 3 OF 3", col: JX.bad, t: wa(0, "five") }]} />
      <Subs show={sub} ids={["F3"]} texts={CF3N.texts} clock={CF3N} />
    </AbsoluteFill>
  );
};

/* ---- C2n / C2o / C3n (ay 3 Dec 06:40 + 06:48): the clutch plays, measured with the minute-by-minute win-chance model
 * (PLAN9-DATA section 16, c21_clutch_plays.py). Grammar from our own P9 boards (ModelMaths chips, BoxTitle, Ground),
 * which follow Jxmy g07 (ground) and MachineLoLing's method card (inputs, then the accuracy). */
const CC2N = voClock9(["C2n"]);
export const P9_C2N_DUR = CC2N.dur + 15;
export const MinuteModel: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CC2N;
  const chips: [string, number][] = [["GOLD", wa(0, "gold")], ["XP", wa(0, "gold") + 4], ["KILLS", wa(0, "kills")], ["TOWERS", wa(0, "towers")], ["DRAGONS", wa(0, "objectives")], ["BARON", wa(0, "objectives") + 4], ["GRUBS · HERALD", wa(0, "objectives") + 8]];
  const tAcc = wa(0, "three"), tSy = wa(0, "Sylas"), tGa = wa(0, "Galio");
  const ITAL: React.CSSProperties = { fontFamily: INTER, fontStyle: "italic", fontWeight: 800 };
  const Play: React.FC<{ at: number; champ: string; game: string; pts: string; hi?: boolean; y: number }> = ({ at, champ, game, pts, hi, y }) => (
    <div style={{ position: "absolute", left: 1080, top: y, width: 720, opacity: eo(f, at, 8), transform: `translateX(${(1 - eo(f, at, 10)) * 30}px)`,
      display: "flex", alignItems: "baseline", justifyContent: "space-between", borderBottom: "2px solid rgba(255,255,255,0.18)", paddingBottom: 14 }}>
      <div><div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 54, color: hi ? JX.gold : CREAM, lineHeight: 1 }}>{champ}</div>
        <div style={{ fontFamily: INTER, fontWeight: 700, fontSize: 24, color: "#CFCBC0", marginTop: 6 }}>{game}</div></div>
      <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 72, color: hi ? JX.gold : CREAM }}>{pts}</div>
    </div>);
  return (
    <Ground>
      <BoxTitle t="THE WIN-CHANCE MODEL" sub="A WIN CHANCE FOR EVERY MINUTE OF EVERY GAME" o={eo(f, 0, 10)} cx={960} />
      <div style={{ position: "absolute", left: 110, top: 260, width: 820 }}>
        <div style={{ ...ITAL, fontSize: 26, color: "#CFCBC0", opacity: eo(f, wa(0, "built"), 8) }}>READS, EVERY MINUTE</div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 14, marginTop: 14 }}>
          {chips.map(([t, at]) => (
            <div key={t} style={{ opacity: eo(f, at, 8), transform: `translateY(${(1 - eo(f, at, 8)) * 10}px)`, background: "#2A2C28", border: "2px solid rgba(255,255,255,0.25)", borderRadius: 8, padding: "8px 16px", fontFamily: OSW, fontWeight: 600, fontSize: 34, color: CREAM }}>{t}</div>))}
        </div>
        <div style={{ marginTop: 70, opacity: eo(f, tAcc, 10) }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 120, color: CREAM, lineHeight: 1 }}>3 IN 4</div>
          <div style={{ ...ITAL, fontSize: 28, color: "#CFCBC0", marginTop: 8 }}>GAMES WHERE IT PICKS THE WINNER (75%)</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 1080, top: 260, width: 720, ...ITAL, fontSize: 26, color: "#CFCBC0", opacity: eo(f, tSy - 6, 8) }}>FAKER'S FIGHTS · T1 WIN CHANCE ADDED</div>
      <div style={{ position: "absolute", left: 1080, top: 680, width: 720, opacity: eo(f, wa(0, "built"), 10) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 110, color: CREAM, lineHeight: 1 }}>1,034 GAMES</div>
        <div style={{ ...ITAL, fontSize: 26, color: "#CFCBC0", marginTop: 8 }}>EVERY WORLDS AND MSI GAME SINCE 2021</div>
      </div>
      <Play at={tSy} champ="SYLAS" game="GAME 4 · 20:18" pts="+8" y={330} />
      <Play at={tGa} champ="GALIO" game="GAME 5 · 28:51 · 2-2" pts="+30" hi y={480} />
      <Subs show={sub} ids={["C2n"]} texts={CC2N.texts} clock={CC2N} />
    </Ground>
  );
};

/** a win-chance meter: one bar, team colours, the number moving on the narrated word */
const SwingMeter: React.FC<{ f: number; title: string; sub: string; left: string; right: string; lcol: string; rcol: string; steps: [number, number][]; note?: [string, number]; ids: string[]; clock: ReturnType<typeof voClock9>; sub2: boolean; t0?: number }> = ({ f, title, sub, left, right, lcol, rcol, steps, note, ids, clock, sub2, t0 = 0 }) => {
  let v = steps[0][0];
  for (let i = 1; i < steps.length; i++) v = interpolate(f, [steps[i][1], steps[i][1] + 18], [v, steps[i][0]], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const W = 1400, X = 260, show = eo(f, steps[0][1], 10);
  return (
    <Ground>
      <BoxTitle t={title} sub={sub} o={eo(f, 0, 10)} cx={960} y={70} />
      <div style={{ position: "absolute", left: X, top: 400, width: W, display: "flex", justifyContent: "space-between", fontFamily: OSW, fontWeight: 700, fontSize: 56, color: CREAM, opacity: eo(f, t0, 10) }}>
        <span style={{ color: lcol }}>{left}</span><span style={{ color: rcol }}>{right}</span></div>
      <div style={{ position: "absolute", left: X, top: 490, width: W, height: 90, background: "rgba(255,255,255,0.22)", border: "3px solid rgba(255,255,255,0.45)", borderRadius: 8, opacity: eo(f, t0, 10) }} />
      <div style={{ position: "absolute", left: X, top: 490, width: W, height: 90, background: rcol, opacity: show, borderRadius: 8, overflow: "hidden" }}>
        <div style={{ width: `${v}%`, height: "100%", background: lcol }} /></div>
      <div style={{ position: "absolute", left: X, top: 600, width: W, display: "flex", justifyContent: "space-between", fontFamily: OSW, fontWeight: 700, fontSize: 96, color: CREAM, opacity: show }}>
        <span>{Math.round(v)}%</span><span style={{ opacity: 0.55 }}>{100 - Math.round(v)}%</span></div>
      <div style={{ position: "absolute", left: X, top: 740, width: W, fontFamily: INTER, fontStyle: "italic", fontWeight: 800, fontSize: 28, color: "#CFCBC0", opacity: show }}>CHANCE TO WIN THE GAME · WIN-CHANCE MODEL</div>
      {note && <div style={{ position: "absolute", left: X, top: 820, width: W, fontFamily: OSW, fontWeight: 700, fontSize: 52, color: JX.gold, opacity: eo(f, note[1], 10) }}>{note[0]}</div>}
      <Subs show={sub2} ids={ids} texts={clock.texts} clock={clock} />
    </Ground>
  );
};
const CC2O = voClock9(["C2o"]);
export const P9_C2O_DUR = CC2O.dur + 15;
export const SwingGalio: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame(); const { wa } = CC2O;
  return <SwingMeter f={f} title="WORLDS 2024 FINAL · GAME 5" sub="T1 VS BLG · 2-2 · 28:51" left="T1" right="BLG" lcol="#E4002B" rcol="#3A8FD6"
    steps={[[61, wa(0, "sixty")], [91, wa(0, "ninety")]]} note={["+30 · THE BIGGEST SWING OF GAME 5", wa(0, "biggest")]} ids={["C2o"]} clock={CC2O} sub2={sub} />;
};
const CC3N = voClock9(["C3n"]);
export const P9_C3N_DUR = CC3N.dur + 15;
export const SwingBin: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame(); const { wa } = CC3N;
  return <SwingMeter f={f} title="WORLDS 2026 SEMIFINAL · GAME 3" sub="BLG VS T1 · 1-1 · 26:48 TO 28:17" left="BLG" right="T1" lcol="#3A8FD6" rcol="#E4002B"
    steps={[[39, wa(0, "thirty")], [58, wa(0, "dragon")], [70, wa(0, "seventy")]]} note={["IN 90 SECONDS", wa(0, "ninety")]} ids={["C3n"]} clock={CC3N} sub2={sub} t0={wa(0, "semifinal")} />;
};

/* ---- draft 9.1 (council 9 + quality gate, 3 Dec): three graphs where the screen didn't match the line.
 * Same Pills grammar as U2/F3 (Jxmy g07 rounded pills). Data:
 *  3n  CHOVY-KNIGHT-RANKED §3: LCK mids 150+ games 2022-26, lanes lost by 1,000+ gold at 15: Chovy 2.1%, next best 6.0%.
 *  R2  c11_regions_elo.json: average Elo at Worlds/MSI cross-region games, LCK 1,756 vs LEC 1,663 -> LCK 63% (Elo formula).
 *  39  c4b_graph_ahead_at_15_big_vs_normal.csv: ahead at 15 in a big game vs the same lead in a normal game,
 *      underdogs −5.0 points (−7.8 to −2.3), favourites −0.3 (−2.1 to +1.5). */
const C3N = voClock9(["3n"]);
export const P9_3N_DUR = C3N.dur + 15;
export const LanesLost: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame(); const { wa } = C3N;
  return (<><Pills f={f} title="LANES LOST BY 1,000+ GOLD AT 15" sub="LCK MIDS WITH 150+ GAMES · 2022-2026" ax="% OF HIS GAMES" max={8} step={2} unit="%"
    bars={[{ v: 2.1, label: "CHOVY", sub: "BEST IN THE LCK", col: JX.gold, img: "chovy.png", t: Math.min(wa(0, "best"), wa(0, "two")) },
           { v: 6.0, label: "NEXT BEST MID", sub: "LCK, 150+ GAMES", col: "#8E97A3", t: wa(0, "six") }]} />
    <Subs show={sub} ids={["3n"]} texts={C3N.texts} clock={C3N} /></>);
};
const CR2 = voClock9(["R2"]);
export const P9_R2_DUR = CR2.dur + 15;
export const EloRegions: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame(); const { wa } = CR2;
  return <SwingMeter f={f} title="LCK VS LEC AT WORLDS AND MSI" sub="AVERAGE ELO · LCK 1,756 · LEC 1,663" left="LCK 1,756" right="LEC 1,663" lcol="#8E97A3" rcol="#3A5A7A"
    steps={[[63, Math.min(wa(0, "lec"), 8)]]} note={["THE LCK TEAM IS EXPECTED TO WIN 63 GAMES IN 100", wa(0, "expected")]} ids={["R2"]} clock={CR2} sub2={sub} />;
};
const C39 = voClock9(["39"]);
export const P9_39_DUR = C39.dur + 15;
export const AheadBig: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame(); const { wa } = C39;
  const t = wa(0, "spot");
  return (<><Pills f={f} title="AHEAD AT 15 IN A BIG GAME" sub="WIN CHANCE VS THE SAME LEAD IN A NORMAL GAME" ax="POINTS OF WIN CHANCE" max={2} min={-8} step={2} unit="" signed
    bars={[{ v: -5.0, label: "UNDERDOGS", sub: "7,254 GAMES", col: JX.bad, t: Math.max(t, wa(0, "five") - 6) },
           { v: -0.3, label: "FAVOURITES", sub: "10,558 GAMES", col: "#8E97A3", t: wa(0, "five") + 18 }]} />
    <Subs show={sub} ids={["39"]} texts={C39.texts} clock={C39} /></>);
};

/* ============================ [M2] council 9 §6.1 (ay OK 09:43): Gen.G in Chovy's most team-first games ============================
 * Ref: same Jxmy eatF7QHwga4 g08 pill bars as U2 (two values on one axis, the narrated one in the accent).
 * Data: analysis/models-v3/PLAN9-DATA.md §6 table: help-first third, 207 games, won 81.2%, Elo expected 71.0%. */
const CM2 = voClock9(["M2"]);
export const P9_M2_DUR = CM2.dur + 15;
export const TeamFirst: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CM2;
  return (
    <AbsoluteFill>
      <Pills f={f} title="GEN.G WHEN CHOVY HELPED HIS TEAM MOST" sub="HIS MOST TEAM-FIRST THIRD OF GAMES, 2022-26" ax="WON (%)" max={100} step={20} unit="%"
        bars={[{ v: 81.2, label: "GEN.G WON", sub: "207 GAMES", col: JX.gold, t: wa(0, "eighty") },
               { v: 71.0, label: "ELO EXPECTED", sub: "SAME GAMES", col: "#8E97A3", t: wa(0, "expected") }]} />
      <Subs show={sub} ids={["M2"]} texts={CM2.texts} clock={CM2} />
    </AbsoluteFill>
  );
};

/* ===== [R3n, 10 Dec, ay picked "old look, corrected numbers"] RegionBars look (P9-R3) with audit A4 numbers
 * (analysis/audit-9dec/a4_regions_oos.py: won %, plain Elo expected %, region-corrected expected %, 2017-2026 vs other regions).
 * Bars start at plain Elo, then shrink to the corrected gap on "disappear". */
const CR3n = voClock9(["R3n"]);
export const P9_R3N_DUR = CR3n.dur + 15;
const REG11 = [
  { n: "LCK", s: "KOREA", w: 68.5, e: 59.2, c: 68.0, d: 9.3, dc: 0.5, fl: "kr" },
  { n: "LPL", s: "CHINA", w: 63.6, e: 58.1, c: 61.1, d: 5.5, dc: 2.5, fl: "cn" },
  { n: "LEC", s: "EUROPE", w: 47.7, e: 50.1, c: 47.7, d: -2.5, dc: -0.1, fl: "eu" },
  { n: "LCS", s: "NORTH AMERICA", w: 45.4, e: 50.6, c: 46.2, d: -5.2, dc: -0.9, fl: "us" },
];
export const RegionBars11: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CR3n; const sw = (k: string) => { try { return wa(0, k); } catch { return 99999; } };
  const t0 = Math.min(sw("lck"), 8), tW = sw("west"), tGave = sw("gave"), tGone = sw("disappear"), tHalf = sw("half");
  const ts = [t0, t0 + 10, tW, tW + 6];
  const m = io(f, tGone - 4, 30);
  const Z = 760, S = 26; // zero line y, px per point
  // 9.9 sweep (penguin pace: 12 s held still in 9.9): all four dim on "blind spot", Korea lights on "Korea plays bigger",
  // Europe and North America on "the West shrinks"
  const lit = (i: number) => (i === 0 ? 1 : 1 - 0.6 * eo(f, tHalf, 10));
  const ITAL: React.CSSProperties = { fontFamily: INTER, fontStyle: "italic", fontWeight: 800 };
  return (
    <AbsoluteFill style={{ background: "#121716" }}>
      {REG11.map((r, i) => {
        const x = 110 + i * 440, o = eo(f, ts[i] - 6, 10), g = eo(f, ts[i], 22), col = r.d >= 0 ? "#2FB82F" : "#D6211F";
        return (
          <div key={i} style={{ position: "absolute", left: x, top: 90, width: 400, opacity: o * lit(i) }}>
            {/* 9.2 (ay G8): country flag beside the name; league marks stay off screen (Riot rule) */}
            <div style={{ display: "flex", alignItems: "center", gap: 18 }}><Img src={staticFile(`flags/${r.fl}.svg`)} style={{ width: 88, height: 66, border: "2px solid rgba(255,255,255,0.35)" }} /><div style={{ ...ITAL, fontSize: 64, color: "#F4F1E8", lineHeight: 1 }}>{r.n}</div></div>
            <div style={{ ...ITAL, fontWeight: 500, fontSize: 24, color: "#CFCBC0", marginTop: 4 }}>{r.s}</div>
            <div style={{ display: "flex", gap: 34, marginTop: 22 }}>
              <div><div style={{ ...ITAL, fontSize: 58, color: "#F4F1E8", lineHeight: 1 }}>{r.w.toFixed(1)}%</div><div style={{ ...ITAL, fontWeight: 500, fontSize: 24, color: "#CFCBC0" }}>WON</div></div>
              <div><div style={{ ...ITAL, fontSize: 58, color: "#9AA19E", lineHeight: 1 }}>{(r.e + (r.c - r.e) * m).toFixed(1)}%</div><div style={{ ...ITAL, fontWeight: 500, fontSize: 24, color: "#CFCBC0" }}>ELO EXPECTED</div></div>
            </div>
          </div>);
      })}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, 0, 10) }}>
        {[-6, -4, -2, 0, 2, 4, 6, 8, 10, 12].map((v) => (
          <g key={v}><line x1={150} x2={1830} y1={Z - v * S} y2={Z - v * S} stroke={v === 0 ? "rgba(255,255,255,0.45)" : GRID} strokeWidth={2} />
            <text x={136} y={Z - v * S + 7} textAnchor="end" fontFamily={INTER} fontWeight={600} fontSize={24} fill={AX}>{v > 0 ? `+${v}` : v}</text></g>))}
        <text transform={`translate(70 ${Z - 130}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={24} fill="#CFCBC0">ABOVE ELO</text>
        <text transform={`translate(70 ${Z + 95}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={24} fill="#CFCBC0">BELOW</text>
        {REG11.map((r, i) => {
          const g = eo(f, ts[i], 22), dv = r.d + (r.dc - r.d) * m, h = dv * S * g, x = 110 + i * 440 + 70, col = dv >= 0 ? "#2FB82F" : "#D6211F";
          return (
            <g key={i} opacity={lit(i)}>
              <rect x={x} y={h >= 0 ? Z - h : Z} width={200} height={Math.abs(h)} fill={col} />
              <text x={x + 100} y={h >= 0 ? Z - h - 16 : Z - h + 52} textAnchor="middle" fontFamily={INTER} fontStyle="italic" fontWeight={800} fontSize={46} fill={col} opacity={g}>{fmt(dv)}</text>
            </g>);
        })}
      </svg>
      <div style={{ position: "absolute", left: 150, width: 1680, top: 1000, textAlign: "center", fontFamily: INTER, fontStyle: "italic", fontWeight: 700, fontSize: 24, color: AX }}>
        GAMES WON ABOVE ELO'S EXPECTATION, PER 100 · WORLDS AND MSI 2017-2026, GAMES AGAINST OTHER REGIONS
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 950, textAlign: "center", fontFamily: INTER, fontStyle: "italic", fontWeight: 800, fontSize: 30, color: "#E2AE3A", opacity: eo(f, tGave, 10) }}>ELO EXPECTED, ONCE IT KNOWS EACH REGION'S RECORD AT EARLIER INTERNATIONALS</div>
      <Subs show={sub} ids={["R3n"]} texts={CR3n.texts} clock={CR3n} />
    </AbsoluteFill>
  );
};


/* ===== [R5n, 10 Dec] TeamsWorlds look (P9-R5, "T1" label) with audit A4 numbers: T1 at Worlds vs other regions +20.3,
 * rest of the LCK +1.2 (the BEING KOREAN bracket), Gen.G -4.5; regular-season dots unchanged (c11, domestic). */
const CR5n = voClock9(["R5n"]);
export const P9_R5N_DUR = CR5n.dur + 15;
export const TeamsWorlds11: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CR5n; const sw = (k: string) => { try { return wa(0, k); } catch { return 99999; } };
  const Z = 700, S = 18;
  const y = (v: number) => Z - v * S;
  const T = [
    { logo: "T1.png", col: "#F2F2EE", x: 560,  // 9.2 (ay G8): white ring so the red logo shows
      a: -0.6, b: 20.3, ta: Math.min(sw("t1"), 8), tb: sw("twenty"), lb: "+20.3" },
    { logo: "GenG.png", col: JX.gold, x: 1220, a: 3.7, b: -4.5, ta: sw("gen.g") - 10, tb: sw("fewer") - 12, lb: "−4.5" },
  ];
  const kor = eo(f, sw("rest"), 14);
  return (
    <Ground>
      <BoxTitle t="T1 AND GEN.G AT WORLDS" sub="GAMES WON ABOVE ELO, PER 100 · REGULAR SEASON VS WORLDS GAMES AGAINST OTHER REGIONS (REGION-CORRECTED ELO)" o={eo(f, 0, 10)} cx={960} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[-6, -4, -2, 0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20].map((v) => (
          <g key={v}><line x1={260} x2={1660} y1={y(v)} y2={y(v)} stroke={v === 0 ? "rgba(255,255,255,0.3)" : GRID} strokeWidth={2} />
            <text x={240} y={y(v) + 7} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={24} fill={AX}>{v > 0 ? `+${v}` : v}</text></g>))}
        <text transform={`translate(170 ${Z - 60}) rotate(-90)`} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} letterSpacing={1} fill={JX.mute}>ABOVE ELO</text>
        {/* other Korean teams' band: +10.6 vs foreign teams */}
        {/* 9.2 (ay G8): no dotted lines; the split of T1's +17.5 is a bracket beside its arrow: being Korean (+10.6, other Korean
            teams vs foreign teams at the same Worlds) and the rest T1 */}
        <g opacity={kor}><path d={`M 470 ${y(0)} H 450 V ${y(1.2)} H 470`} fill="none" stroke="#8FB7FF" strokeWidth={4} />
          <text x={436} y={y(5) + 8} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={24} fill="#8FB7FF">BEING KOREAN</text><line x1={440} x2={450} y1={y(4.4)} y2={y(0.9)} stroke="#8FB7FF" strokeWidth={3} /></g>
        <g opacity={eo(f, sw("correction"), 10)}><path d={`M 470 ${y(1.2)} H 450 V ${y(20.3)} H 470`} fill="none" stroke={JX.gold} strokeWidth={4} />
          <text x={436} y={y(10.75) + 8} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.gold}>T1</text></g>
        {/* audit F3: T1 vs foreign teams at Worlds, +22.2 (c11_graph_t1_geng_worlds_vs_all.csv), on "twenty two" */}

        {T.map((t, i) => {
          const d = io(f, t.tb, 24), up = t.b >= t.a, c = up ? JX.good : JX.bad;
          const yb = y(t.a) + (y(t.b) - y(t.a)) * d;
          return d > 0 ? <g key={i}><line x1={t.x} x2={t.x} y1={y(t.a) + (up ? -40 : 40)} y2={yb + (up ? 44 : -44)} stroke={c} strokeWidth={4} />
            {d > 0.95 && <path d={up ? `M${t.x - 10} ${yb + 58} L${t.x} ${yb + 44} L${t.x + 10} ${yb + 58}` : `M${t.x - 10} ${yb - 58} L${t.x} ${yb - 44} L${t.x + 10} ${yb - 58}`} fill="none" stroke={c} strokeWidth={4} />}</g> : null;
        })}
      </svg>
      {T.map((t, i) => {
        const oa = eo(f, t.ta, 10), d = io(f, t.tb, 24), ob = eo(f, t.tb + 20, 10), c = t.b >= t.a ? JX.good : JX.bad;
        const yb = y(t.a) + (y(t.b) - y(t.a)) * d;
        return (
          <React.Fragment key={i}>
            <Disc x={t.x} y={y(t.a)} r={38} col="#6B6F73" logo={t.logo} o={oa * 0.85} />
            <div style={{ position: "absolute", left: t.x - 260, width: 200, top: y(t.a) - 22, textAlign: "right", fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.mute, opacity: oa }}>REGULAR SEASON {fmt(t.a)}</div>
            {d > 0 && <Disc x={t.x} y={yb} r={44} col={t.col} logo={t.logo} />}
            <div style={{ position: "absolute", left: t.x + 60, top: y(t.b) - 44, opacity: ob }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, lineHeight: 1, color: c }}>{t.lb}</div>
              <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 24, color: c }}>AT WORLDS</div>
            </div>
          </React.Fragment>);
      })}
      <div style={{ position: "absolute", left: 260, width: 1400, top: 1000, textAlign: "center", fontFamily: INTER, fontStyle: "italic", fontWeight: 700, fontSize: 24, color: AX }}>T1 2017-2026 · GEN.G SINCE 2018</div>
      <Subs show={sub} ids={["R5n"]} texts={CR5n.texts} clock={CR5n} />
    </Ground>
  );
};

