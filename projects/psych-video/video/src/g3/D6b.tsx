// Draft 6 additions (2 Dec 2026, ay's variety ask): Los Ratones calendar timeline [35]-[36], Worlds 2026 path [41c],
// finals unit chart [41d]. Same kit and hold rule as D6.tsx. Player photos: Leaguepedia LEC 2026 Versus headshots
// (public/players/lr-*.png, not pushed). Logos: Leaguepedia square logos (public/logos, not pushed).
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Concrete, Subs, clamp, easeOut, k, voClock, voClock7, voClock8 } from "./lk";
import { Face, INTER, JX, OSW, Tiny } from "./jx";
import LANE from "../data/lane_scatter.json";

const UP = JX.good, DOWN = JX.red;
const ease = (f: number, a: number, n = 18) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: easeOut });
const Big: React.FC<{ children: React.ReactNode; size: number; col?: string; style?: React.CSSProperties }> = ({ children, size, col = JX.ink, style }) => (
  <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: size, lineHeight: 1, color: col, ...style }}>{children}</div>
);

/* ================================================= [35]-[36] Los Ratones calendar =================================================
 * Ref: ay's screenshot of Jxmy "pl80_nOEgbw" at 10:49 (video-research/jxmy-pl80/ay-screenshot-1049-calendar-timeline.png):
 * year and month over a row of day numbers, every day shown, a captioned photo dropping under each day something happened,
 * the row sliding left as the story moves on. Here: LEC Versus 2026, 17 Jan to 1 Feb, one Los Ratones player per match
 * day (rotating so all five appear), border = result (green won, red lost). Results: Leaguepedia (analysis/lastpick/raw). */
const CC = voClock(["35", "36"]);
export const L35_36_DUR = CC.dur + 24;
const DAYS = ["17TH", "18TH", "19TH", "20TH", "21ST", "22ND", "23RD", "24TH", "25TH", "26TH", "27TH", "28TH", "29TH", "30TH", "31ST", "1ST"];
const CG = [
  { c: 0, w: false, cap: "LOST TO FNATIC", p: "baus" },
  { c: 1, w: false, cap: "LOST TO KC BLUE", p: "velja" },
  { c: 2, w: false, cap: "LOST TO KARMINE CORP", p: "nemesis" },
  { c: 7, w: false, cap: "LOST TO GIANTX", p: "crownie" },
  { c: 8, w: true, cap: "BEAT TEAM HERETICS", p: "rekkles" },
  { c: 9, w: true, cap: "BEAT SHIFTERS", p: "baus" },
  { c: 14, w: true, cap: "BEAT MOVISTAR KOI", p: "velja" },
  { c: 15, w: true, cap: "BEAT G2", p: "nemesis" },
];
const NAMES: Record<string, string> = { baus: "BAUS", velja: "VELJA", nemesis: "NEMESIS", crownie: "CROWNIE", rekkles: "REKKLES" };
const CX0 = 180, COL = 200, CW = 180, CH = 300, DAY_Y = 340, CARD_Y = 420;
export const RatonesCalendar: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa, starts } = CC;
  const lostAt = wa(0, "lost"), wonAt = wa(1, "won");
  const land = [lostAt - 6, lostAt, lostAt + 6, lostAt + 14, wonAt, wonAt + 7, wonAt + 14, Math.max(wonAt + 22, wa(1, "g2") - 4)];
  // the row slides so the newest card sits near the right edge
  const target = (c: number) => Math.max(0, CX0 + c * COL + COL - 1760);
  let camX = 0;
  CG.forEach((g, i) => {
    const prev = i === 0 ? 0 : target(CG[i - 1].c);
    camX += (target(g.c) - prev) * ease(f, land[i] - 12, 16);
  });
  const head = k(f, 0, 10);
  const firstFour = interpolate(f, [wa(0, "four"), wa(0, "four") + 8, starts[1], starts[1] + 8], [0, 1, 1, 0], clamp);
  const inARow = k(f, wa(1, "row"), 10), longest = k(f, wa(1, "tied"), 10);
  const colX = (c: number) => CX0 + c * COL - camX;
  const months = [{ c: 0, m: "JANUARY" }, { c: 15, m: "FEBRUARY" }];
  const bracket = (c0: number, c1: number, col: string, o: number, label: React.ReactNode) => {
    const x0 = colX(c0) + (COL - CW) / 2, x1 = colX(c1) + (COL + CW) / 2, y = CARD_Y + CH + 100;
    return (
      <div style={{ position: "absolute", left: x0, width: x1 - x0, top: y, opacity: o }}>
        <div style={{ height: 22, borderLeft: `5px solid ${col}`, borderRight: `5px solid ${col}`, borderBottom: `5px solid ${col}`, transform: `scaleX(${0.6 + 0.4 * o})` }} />
        <div style={{ textAlign: "center", marginTop: 16 }}>{label}</div>
      </div>
    );
  };
  return (
    <AbsoluteFill>
      <Concrete />
      {months.map((m, i) => (
        <div key={i} style={{ position: "absolute", left: colX(m.c) - 40, width: COL + 80, top: 110, textAlign: "center", opacity: head }}>
          <Big size={110}>2026</Big>
          <Big size={44} col={JX.mute} style={{ marginTop: 6, letterSpacing: 2 }}>{m.m}</Big>
        </div>
      ))}
      {DAYS.map((d, c) => (
        <div key={c} style={{ position: "absolute", left: colX(c), width: COL, top: DAY_Y, textAlign: "center", opacity: head }}>
          <Big size={48} style={{ fontStyle: "italic", letterSpacing: 1 }}>{d}</Big>
        </div>
      ))}
      {CG.map((g, i) => {
        const t = ease(f, land[i], 12);
        if (t <= 0) return null;
        const col = g.w ? UP : DOWN;
        return (
          <div key={i} style={{ position: "absolute", left: colX(g.c) + (COL - CW) / 2, top: CARD_Y, width: CW, opacity: t, transform: `translateY(${(1 - t) * -70}px)` }}>
            <div style={{ width: CW, height: CH, background: "#2A2D33", border: `6px solid ${col}`, boxSizing: "border-box", overflow: "hidden", position: "relative" }}>
              <Img src={staticFile(`players/lr-${g.p}.png`)} style={{ position: "absolute", left: -10, bottom: 0, width: CW + 8, height: CH - 4, objectFit: "cover", objectPosition: "50% 0%" }} />
            </div>
            <Tiny col={col} size={17} style={{ marginTop: 12, textAlign: "center" }}>{g.cap}</Tiny>
            <Tiny col={JX.mute} size={15} style={{ marginTop: 4, textAlign: "center" }}>{NAMES[g.p]}</Tiny>
          </div>
        );
      })}
      {bracket(0, 7, DOWN, firstFour, <Big size={44} col={DOWN}>LOST THE FIRST FOUR</Big>)}
      {bracket(8, 15, UP, inARow, <>
        <Big size={44} col={UP}>WON FOUR IN A ROW</Big>
        <Tiny col={JX.ink} size={20} style={{ marginTop: 8, opacity: longest }}>TIED FOR THE LONGEST WIN STREAK OF THE EVENT</Tiny>
      </>)}
      <Subs show={sub} ids={["35", "36"]} texts={CC.texts} clock={CC} />
    </AbsoluteFill>
  );
};

/* ================================================= [41c] the road to the final =================================================
 * Ref: Jxmy timeline-list, "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g09: one entry per item with its logo and
 * record, read in order, arrows leading on. Here one lane per team, every series at Worlds 2026 in order (Leaguepedia,
 * analysis/lastpick/raw/games_2026.csv), both lanes running into the final. Chip border = result; BLG's two losses
 * land grey and turn red as each team is named. */
const C41c = voClock(["41c"]);
export const L41C_DUR = C41c.dur + 24;
type S = { logo: string; sc: string; w: boolean; cue?: string };
const GEN: S[] = [
  { logo: "Invictus_Gaming.png", sc: "1-0", w: true }, { logo: "Hanwha_Life_Esports.png", sc: "1-0", w: true },
  { logo: "LYON.png", sc: "2-1", w: true }, { logo: "LYON.png", sc: "3-0", w: true }, { logo: "Invictus_Gaming.png", sc: "3-0", w: true },
];
const BLG: S[] = [
  { logo: "Movistar_KOI.png", sc: "0-1", w: false, cue: "movistar" }, { logo: "Team_Liquid.png", sc: "1-0", w: true },
  { logo: "Karmine_Corp.png", sc: "1-0", w: true }, { logo: "Top_Esports.png", sc: "1-2", w: false, cue: "top" },
  { logo: "Hanwha_Life_Esports.png", sc: "2-0", w: true }, { logo: "Dplus_KIA.png", sc: "3-0", w: true }, { logo: "T1.png", sc: "3-1", w: true },
];
const LX0 = 360, LSTEP = 156, CHIP = 112, FX = 1650, FY = 540;
// Draft 8 (ay draft 7 notes 5/21, SHOT-LIST-DRAFT8 [8] and [41c]): the same graph, split over two lines. [8] shows the
// Gen.G lane only, with Chovy's CS a minute under the semi-final (7.65 vs IG, 3-0) and the final (7.75): FACTS-LOG line 115.
// [41c] starts with the Gen.G lane already there, BLG's lane builds on "BLG", the final box on "finally".
type PathMode = { C: ReturnType<typeof voClock>; mode: "d7" | "gen" | "both"; ids: string[] };
export const WorldsPath: React.FC<{ sub?: boolean; P?: PathMode }> = ({ sub = true, P = { C: C41c, mode: "d7", ids: ["41c"] } }) => {
  const f = useCurrentFrame();
  const { wa } = P.C;
  const head = k(f, 0, 10);
  const fin = P.mode === "gen" ? 0 : ease(f, wa(0, "final"), 16);
  const gAt = P.mode === "d7" ? wa(0, "gen.g") : P.mode === "gen" ? wa(0, "gen.g") : -60, bAt = P.mode === "gen" ? 1e9 : wa(0, "blg");
  const lanes = [
    { team: "GenG.png", y: 300, s: GEN, at: (i: number) => gAt + i * 5 },
    ...(P.mode === "gen" ? [] : [{ team: "Bilibili_Gaming.png", y: 780, s: BLG, at: (i: number) => bAt + i * 5 }]),
  ];
  const noLossAt = P.mode === "both" ? -30 : wa(0, "single");
  const noLoss = interpolate(f, [noLossAt, noLossAt + 8], [0, 1], clamp);
  const semi = P.mode === "gen" ? ease(f, wa(0, "semi"), 12) : 0, csFin = P.mode === "gen" ? ease(f, wa(0, "punishing"), 12) : 0;
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 70, textAlign: "center", opacity: head }}>
        <Big size={64} style={{ letterSpacing: 2 }}>WORLDS 2026, EVERY SERIES</Big>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {lanes.map((L, li) => {
          const last = LX0 + (L.s.length - 1) * LSTEP;
          const o = ease(f, L.at(L.s.length - 1) + 6, 16) * fin;
          return (
            <g key={li}>
              <line x1={190} x2={last} y1={L.y} y2={L.y} stroke="#fff" strokeOpacity={0.25 * head} strokeWidth={4} />
              <path d={`M ${last} ${L.y} C ${last + 160} ${L.y}, ${FX - 200} ${FY}, ${FX - 80} ${FY}`} fill="none" stroke="#fff" strokeOpacity={0.5}
                strokeWidth={4} strokeDasharray={900} strokeDashoffset={900 * (1 - o)} />
            </g>
          );
        })}
      </svg>
      {lanes.map((L, li) => (
        <React.Fragment key={li}>
          <Img src={staticFile(`logos/${L.team}`)} style={{ position: "absolute", left: 190 - 70, top: L.y - 70, width: 140, height: 140, objectFit: "contain", opacity: head }} />
          {L.s.map((s, i) => {
            const t = ease(f, L.at(i), 12);
            if (t <= 0) return null;
            const red = s.cue ? k(f, wa(0, s.cue), 8) : 0;
            const col = s.w ? UP : red > 0.5 ? DOWN : JX.grey;
            const pop = s.cue ? 1 + 0.12 * interpolate(f, [wa(0, s.cue), wa(0, s.cue) + 6, wa(0, s.cue) + 14], [0, 1, 0], clamp) : 1;
            const x = LX0 + i * LSTEP;
            return (
              <div key={i} style={{ position: "absolute", left: x - CHIP / 2, top: L.y - CHIP / 2, width: CHIP, opacity: t, transform: `scale(${(0.8 + 0.2 * t) * pop})` }}>
                <div style={{ width: CHIP, height: CHIP, borderRadius: 16, background: "#E9EAE6", border: `7px solid ${col}`, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center" }}>
                  <Img src={staticFile(`logos/${s.logo}`)} style={{ width: 74, height: 74, objectFit: "contain" }} />
                </div>
                <div style={{ textAlign: "center", marginTop: 10 }}><Big size={34} col={col}>{s.sc}</Big></div>
              </div>
            );
          })}
        </React.Fragment>
      ))}
      <div style={{ position: "absolute", left: LX0 - CHIP / 2, top: 300 - CHIP / 2 - 70, opacity: noLoss }}>
        <Tiny col={UP} size={22}>NO SERIES LOST</Tiny>
      </div>
      <div style={{ position: "absolute", left: FX - 90, top: FY - 70, width: 260, height: 140, borderRadius: 18, border: `5px solid ${JX.ink}`, boxSizing: "border-box",
        display: "flex", alignItems: "center", justifyContent: "center", opacity: fin, transform: `scale(${0.85 + 0.15 * fin})` }}>
        <Big size={64} style={{ letterSpacing: 3 }}>FINAL</Big>
      </div>
      {P.mode === "gen" && (
        <div style={{ position: "absolute", left: LX0 + 4 * LSTEP - 170, width: 340, top: 300 + CHIP / 2 + 70, textAlign: "center", opacity: semi }}>
          <Tiny col={JX.mute} size={22}>SEMI-FINAL · CHOVY</Tiny><Big size={64}>7.65 CS A MIN</Big>
        </div>)}
      {P.mode === "gen" && (
        <div style={{ position: "absolute", left: FX - 200, width: 360, top: 300 + CHIP / 2 + 70, textAlign: "center", opacity: csFin }}>
          <Tiny col={JX.mute} size={22}>FINAL · CHOVY</Tiny><Big size={64}>7.75</Big>
        </div>)}
      <Subs show={sub} ids={P.ids} texts={P.C.texts} clock={P.C} />
    </AbsoluteFill>
  );
};
const C8P = voClock8(["8"]), C41c8 = voClock8(["41c"]);
export const L8_PATH_DUR = C8P.dur + 20, L41C_D8_DUR = C41c8.dur + 24;
export const WorldsPathGen8: React.FC<{ sub?: boolean }> = ({ sub = true }) => <WorldsPath sub={sub} P={{ C: C8P, mode: "gen", ids: ["8"] }} />;
export const WorldsPathBoth8: React.FC<{ sub?: boolean }> = ({ sub = true }) => <WorldsPath sub={sub} P={{ C: C41c8, mode: "both", ids: ["41c"] }} />;

/* ================================================= [41d] knockouts after an earlier loss =================================================
 * Ref: Jxmy stacked columns by year, "Rlyp8PLqFS0" g09 (one block per event stacked into a column per season, the blocks
 * that count filled, the rest dark). Here one block per knockout best-of-five (139, 2014-2026) where only one team had
 * already lost a series at that event; filled = that team won the series (59, 42.4%); the model expected 40.5%.
 * Data: analysis/models-v2/prior_adversity_series.csv (REPORT.md M8). Empty until "knockout": the paper page covers the
 * research half of the line in the edit. */
const C41d = voClock(["41d"]);
export const L41D_DUR = C41d.dur + 24;
const KY = [{ y: 2014, w: 0, n: 3 }, { y: 2015, w: 1, n: 6 }, { y: 2016, w: 1, n: 1 }, { y: 2017, w: 1, n: 5 }, { y: 2018, w: 0, n: 4 }, { y: 2019, w: 2, n: 7 },
  { y: 2020, w: 9, n: 11 }, { y: 2021, w: 6, n: 13 }, { y: 2022, w: 7, n: 11 }, { y: 2023, w: 6, n: 18 }, { y: 2024, w: 7, n: 16 }, { y: 2025, w: 9, n: 18 }, { y: 2026, w: 10, n: 26 }];
const KX0 = 170, KP = 96, KW = 76, KH = 17, KG = 4, KBASE = 900;
export const FinalsUnits: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C41d;
  const at = wa(0, "knockout"), wonAt = wa(0, "forty", 1), expAt = wa(0, "forty", 2), luckAt = wa(0, "luck");
  const head = ease(f, at - 4, 12);
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: KX0, top: 90, opacity: head }}>
        <Big size={56}>TEAMS THAT HAD ALREADY LOST A SERIES AT THE EVENT</Big>
        <Tiny col={JX.mute} size={22} style={{ marginTop: 14 }}>EVERY BLOCK IS A KNOCKOUT SERIES · WHITE = THEY WON IT</Tiny>
      </div>
      {KY.map((c, ci) => {
        const x = KX0 + ci * KP;
        return (
          <React.Fragment key={c.y}>
            {Array.from({ length: c.n }).map((_, i) => {
              const t = ease(f, at + ci * 5 + i, 8), won = i < c.w;
              return <div key={i} style={{ position: "absolute", left: x, top: KBASE - (i + 1) * (KH + KG), width: KW, height: KH, borderRadius: 4, opacity: t,
                transform: `translateY(${(1 - t) * -30}px)`, background: won ? JX.ink : "#3A3E45", border: won ? "none" : "2px solid #575C64", boxSizing: "border-box" }} />;
            })}
            <div style={{ position: "absolute", left: x - 10, width: KW + 20, top: KBASE + 14, textAlign: "center", opacity: ease(f, at + ci * 5, 8) }}>
              <Tiny col={JX.mute} size={20}>{c.y}</Tiny>
            </div>
          </React.Fragment>
        );
      })}
      <div style={{ position: "absolute", left: 1500, top: 330, opacity: ease(f, wonAt, 12) }}>
        <Big size={150}>42%</Big>
        <Tiny col={JX.ink} size={22} style={{ marginTop: 8 }}>WON THE SERIES</Tiny>
      </div>
      <div style={{ position: "absolute", left: 1500, top: 560, opacity: ease(f, expAt, 12) }}>
        <Big size={110} col={JX.grey}>40%</Big>
        <Tiny col={JX.mute} size={22} style={{ marginTop: 8 }}>THE MODEL EXPECTED</Tiny>
      </div>
      <div style={{ position: "absolute", left: 1500, top: 760, opacity: k(f, luckAt, 10) }}>
        <span style={{ background: "#3A3E45", color: JX.ink, fontFamily: OSW, fontWeight: 700, fontSize: 32, padding: "8px 22px", borderRadius: 30 }}>COULD JUST BE LUCK</span>
      </div>
      <Subs show={sub} ids={["41d"]} texts={C41d.texts} clock={C41d} />
    </AbsoluteFill>
  );
};

/* ================================================= [28b] DRX: one in three =================================================
 * Ref: Jxmy big number, "The Odds Of This Happening Are 1 In 12,728,144" (l38FEWdJnhg) g04 ("1 / IN / 12,000,538" stacked,
 * centred) and "NBA Myths" (E-F0qcmdWRA) g09 (the odds set over a real photo). Number: T1 68%, DRX 32% by our Elo before
 * the Worlds 2022 final (analysis/chovy/series_faker.csv, T1 0.684). Photo: DRX desk frame (public/footage/drx-deft-desk.jpg). */
const C28 = voClock(["28b"]);
export const L28B_DUR6 = C28.dur + 24;
export const DrxOneInThree: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C28;
  const ph = k(f, 0, 12), n1 = ease(f, wa(0, "one") - 2, 10), n2 = ease(f, wa(0, "three") - 2, 10), tag = k(f, wa(0, "chance"), 10);
  const push = interpolate(f, [0, C28.dur + 24], [1.04, 1.12]);
  return (
    <AbsoluteFill style={{ background: JX.dark }}>
      <Img src={staticFile("footage/drx-deft-desk.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: ph,
        transform: `scale(${push})`, filter: "brightness(0.42) saturate(0.8)" }} />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 250, textAlign: "center" }}>
        <Big size={230} style={{ opacity: n1, transform: `translateY(${(1 - n1) * 30}px)` }}>1</Big>
        <Big size={70} style={{ opacity: n1, letterSpacing: 6, marginTop: -6 }}>IN</Big>
        <Big size={230} style={{ opacity: n2, transform: `scale(${0.85 + 0.15 * n2})` }}>3</Big>
        <Tiny col={JX.ink} size={26} style={{ marginTop: 22, opacity: tag, letterSpacing: 2 }}>DRX'S CHANCE IN THE 2022 FINAL</Tiny>
      </div>
      <Subs show={sub} ids={["28b"]} texts={C28.texts} clock={C28} />
    </AbsoluteFill>
  );
};

/* ================================================= [7b] damage share, as a lifeline stack =================================================
 * Ref: Jxmy "This Is The Only Way To Settle This Debate" (XMaPrXzclaQ) g08, 11:51-12:10: a column of round icons, each
 * with a big percentage, added one by one beside a framed close-up of the person. Here two rows (all year, the final)
 * beside Chovy's player cam from the final (F26_1075 at 106 s, label CHOVY). Data: lane_final.csv damageshare
 * 0.251 season, 0.264 final. Same as always, so both numbers stay ink (no better/worse colour). */
const C7b = voClock(["7b"]);
export const L7B_DUR6 = C7b.dur + 24;
const IconCal = () => (<svg width={58} height={58} viewBox="0 0 24 24"><path d="M5 5h14v15H5zM5 9h14M9 3v4M15 3v4" fill="none" stroke={JX.ink} strokeWidth={1.8} strokeLinejoin="round" /></svg>);
const IconCup = () => (<svg width={58} height={58} viewBox="0 0 24 24"><path d="M7 3h10v3h3v2a4 4 0 0 1-4 4h-.3A5 5 0 0 1 13 14.9V18h3v3H8v-3h3v-3.1A5 5 0 0 1 8.3 12H8a4 4 0 0 1-4-4V6h3V3z" fill="none" stroke={JX.ink} strokeWidth={1.6} strokeLinejoin="round" /></svg>);
export const DamageStack: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C7b;
  const head = k(f, 0, 10), ph = ease(f, wa(0, "chovy"), 16);
  const rows = [
    { icon: <IconCal />, t: "ALL YEAR", v: "25%", at: wa(0, "same") - 10 },
    { icon: <IconCup />, t: "THE FINAL", v: "26%", at: wa(0, "final") },
  ];
  const job = k(f, wa(0, "job"), 10);
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 220, top: 250, opacity: head }}><Big size={40} col={JX.mute} style={{ letterSpacing: 2 }}>CHOVY'S SHARE OF GEN.G'S DAMAGE</Big></div>
      {rows.map((r, i) => {
        const t = ease(f, r.at, 14);
        return (
          <div key={i} style={{ position: "absolute", left: 220, top: 360 + i * 200, display: "flex", alignItems: "center", gap: 40, opacity: t, transform: `translateX(${(1 - t) * -30}px)` }}>
            <div style={{ width: 130, height: 130, borderRadius: "50%", border: `5px solid ${JX.ink}`, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center", background: "#22252B" }}>{r.icon}</div>
            <div><Big size={140}>{r.v}</Big><Tiny col={JX.mute} size={22} style={{ marginTop: 4 }}>{r.t}</Tiny></div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 220, top: 790, opacity: job }}><Big size={48} col={JX.ink}>STILL DOING HIS JOB IN FIGHTS</Big></div>
      <div style={{ position: "absolute", left: 1140, top: 170, width: 500, height: 736, borderRadius: 26, overflow: "hidden", border: `6px solid ${JX.ink}`, boxSizing: "border-box",
        opacity: ph, transform: `scale(${0.94 + 0.06 * ph})` }}>
        <Img src={staticFile("cards/chovy_final_cam2.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>
      <Subs show={sub} ids={["7b"]} texts={C7b.texts} clock={C7b} />
    </AbsoluteFill>
  );
};

/* ================================================= [m56] after a win, as record cards =================================================
 * Ref: Jxmy record counter, "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I) g04 / g06: a badge on
 * the left, a small label, the record, and the percentage set big to the right; a second card slides in under the first.
 * Data: analysis/draft6/momentum_g2g.json: after a win 55.5% vs 54.0% expected; after a stomp (<27 min) 63.2% vs 59.5%. */
const CM6 = voClock(["m56"]);
export const LM56_DUR6 = CM6.dur + 24;
export const AfterWinCards: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CM6;
  const cards = [
    { badge: "W", t: "JUST WON THE LAST GAME", ex: "54.0%", won: "55.5%", gap: "+1.5%", at: wa(0, "won"), wAt: wa(0, "more") - 6, gAt: wa(0, "more") + 4 },
    { badge: "27'", t: "JUST STOMPED IT, UNDER 27 MIN", ex: "59.5%", won: "63.2%", gap: "+3.7%", at: wa(0, "stomped"), wAt: wa(0, "four") - 8, gAt: wa(0, "four") + 2 },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      {cards.map((c, i) => {
        const t = ease(f, c.at, 16), w = k(f, c.wAt, 10), g = k(f, c.gAt, 10), y = 200 + i * 370;
        return (
          <div key={i} style={{ position: "absolute", left: 230, top: y, opacity: t, transform: `translateY(${(1 - t) * 30}px)`, display: "flex", alignItems: "center", gap: 70 }}>
            <div style={{ width: 210, height: 210, borderRadius: "50%", border: `8px solid ${UP}`, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <Big size={c.badge.length > 1 ? 86 : 110} col={UP}>{c.badge}</Big></div>
            <div style={{ width: 520 }}>
              <Tiny col={JX.ink} size={24}>{c.t}</Tiny>
              <Tiny col={JX.mute} size={20} style={{ marginTop: 26 }}>EXPECTED NEXT GAME</Tiny>
              <Big size={96} col={JX.grey} style={{ marginTop: 6 }}>{c.ex}</Big>
            </div>
            <div style={{ opacity: w }}>
              <Tiny col={JX.mute} size={20}>WON THE NEXT GAME</Tiny>
              <div style={{ display: "flex", alignItems: "baseline", gap: 26, marginTop: 6 }}>
                <Big size={150} col={UP}>{c.won}</Big>
                <span style={{ opacity: g, background: UP, color: JX.dark, fontFamily: OSW, fontWeight: 700, fontSize: 44, padding: "4px 20px", borderRadius: 30 }}>{c.gap}</span>
              </div>
            </div>
          </div>
        );
      })}
      <Subs show={sub} ids={["m56"]} texts={CM6.texts} clock={CM6} />
    </AbsoluteFill>
  );
};

/* ================================================= [48] game 4 or 5: comfort vs first time, as two options =================================================
 * Ref: Jxmy text explainer, "Are NBA Players Getting Too Good At Basketball?" (NKrTSqZXOI8) g02, 2:20: two framed panels
 * side by side under a heading ("OPTION 1 / OPTION 2"), one caption under each. Here COMFORT PICK (blue) and FIRST TIME
 * (orange), each with its result against Elo in game 4 or 5 of a big series, then the gap between them. Data:
 * analysis/models-v2/m12_lastpick_merged.json game4_5 wins_above_elo: comfort -0.9%, first time -2.8% (gap 1.9%; pooled
 * estimate 2.1%, the "about two percent" of the line). */
const C48b = voClock(["48"]);
export const L48_DUR7 = C48b.dur + 24;
export const ComfortOptions: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C48b;
  const head = k(f, 0, 10);
  const P = [
    { t: "COMFORT PICK", v: "−0.9%", col: JX.blue, x: 300, at: wa(0, "four") },
    { t: "FIRST TIME", v: "−2.8%", col: JX.bad, x: 1020, at: wa(0, "four") + 8 },
  ];
  const gap = k(f, wa(0, "only"), 10), tiny = k(f, wa(0, "small"), 10);
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 120, textAlign: "center", opacity: head }}>
        <Big size={60} style={{ letterSpacing: 3 }}>GAME 4 OR 5 OF A BIG SERIES</Big>
        <Tiny col={JX.mute} size={22} style={{ marginTop: 12 }}>WINS COMPARED WITH WHAT WAS EXPECTED</Tiny>
      </div>
      {P.map((p, i) => {
        const t = ease(f, p.at, 14);
        return (
          <div key={i} style={{ position: "absolute", left: p.x, top: 330, width: 600, opacity: t, transform: `translateY(${(1 - t) * 24}px)` }}>
            <div style={{ height: 380, borderRadius: 22, border: `8px solid ${p.col}`, boxSizing: "border-box", background: `${p.col}22`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
              <Big size={170} col={JX.ink}>{p.v}</Big>
            </div>
            <div style={{ textAlign: "center", marginTop: 20 }}><Big size={54} col={p.col} style={{ letterSpacing: 2 }}>{p.t}</Big></div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 900, width: 120, top: 470, textAlign: "center", opacity: gap }}>
        <Big size={44} col={JX.ink}>~2%</Big><Tiny col={JX.mute} size={18} style={{ marginTop: 6 }}>GAP</Tiny>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 900, textAlign: "center", opacity: tiny }}><Big size={56} col={JX.ink}>NOT ZERO, BUT SMALL</Big></div>
      <Subs show={sub} ids={["48"]} texts={C48b.texts} clock={C48b} />
    </AbsoluteFill>
  );
};

/* ================================================= [8d] big series above expected, as a number line =================================================
 * Ref: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g06, 4:58: one value axis, each player a face sitting at
 * his number with the value beside it, and the leader left far out on his own (the big gap). Data (unchanged from the
 * draft 6 8d, analysis/chovy/series_*.csv, won minus the sum of Elo chances): Chovy 50 won / 50.7 expected (−0.7),
 * Faker 84 / 71.1 (+12.9); knight 66 / 58.6 (+7.4) after the models-v2 name merge (2 Dec). */
const C8d = voClock(["8d"]);
export const L8D_DUR6 = C8d.dur + 24;
const NL = [
  { name: "CHOVY", src: "chovy.png", ring: JX.gold, v: -0.7, cue: "chovy", up: true },
  { name: "KNIGHT", src: "knight.png", ring: JX.blue, v: 7.4, cue: "chovy", up: true },
  { name: "FAKER", src: "faker.png", ring: JX.red, v: 12.9, cue: "faker", up: true },
];
const NX0 = 420, NPX = 82, NY = 600; // x of 0, px per series
export const AboveExpectedLine: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8d;
  const head = k(f, 0, 10);
  const xv = (v: number) => NX0 + v * NPX;
  const fk = ease(f, wa(0, "faker"), 30), gap = k(f, wa(0, "thirteen"), 10), opp = k(f, wa(0, "opposite"), 10);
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
      {NL.map((p, i) => {
        const o = k(f, wa(0, p.cue) + (i === 1 ? 14 : 0), 10);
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

/* ================================================= [8gh] is choking a trait? the fair lane scatter =================================================
 * Ref: Jxmy "Luka Doncic Is The Worst Defender In NBA History" (Rlyp8PLqFS0) g04, 5:06-5:29: a scatter of round player
 * faces (plain dots where there's no photo) on a dark plot, the camera close on the crowd of faces. One scatter at a time
 * (ay n13): first each player's lane in one half of his normal games against the other half (438 players, a tight line),
 * then the same dots move to his big-series dip, half against half (137 players with 20+ big series, a cloud).
 * Data: analysis/models-v2/scatter_points_lane.csv (m11; r 0.81 normal, r -0.17 big-series dip). */
const C8gh = voClock(["8gh"]);
export const L8GH_DUR6 = C8gh.dur + 24;
type SP = { n: string; a: number; b: number; ba?: number; bb?: number; face?: string };
const SPTS = LANE as SP[];
const SX = 960, SY = 560, SPX = 0.8; // centre, px per gold
const NAMED: Record<string, { col: string; t: string }> = { Faker: { col: JX.red, t: "FAKER" }, Chovy: { col: JX.gold, t: "CHOVY" }, Knight: { col: JX.blue, t: "KNIGHT" } };
export const LaneTraitScatter: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8gh;
  const head = k(f, 0, 10);
  const dotsAt = wa(0, "split"), lineAt = wa(0, "line"), mv = ease(f, wa(0, "big", 2), 26), cloud = k(f, wa(0, "cloud"), 10);
  const lineK = ease(f, lineAt - 4, 16) * (1 - mv);
  const ax = (txt1: string, txt2: string) => (
    <>
      <div style={{ position: "absolute", left: SX - 400, width: 800, top: SY + 430, textAlign: "center" }}><Tiny col={JX.mute} size={20}>{txt1} →</Tiny></div>
      <div style={{ position: "absolute", left: SX - 470 - 400, width: 800, top: SY - 12, textAlign: "center", transform: "rotate(-90deg)", transformOrigin: "50% 50%" }}><Tiny col={JX.mute} size={20}>{txt2} →</Tiny></div>
    </>
  );
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 40, textAlign: "center", opacity: head }}>
        <Big size={54} style={{ letterSpacing: 2 }}>{mv < 0.5 ? "LANE GOLD AT 15, NORMAL GAMES" : "HOW MUCH HE DROPS IN BIG SERIES"}</Big>
        <Tiny col={JX.mute} size={20} style={{ marginTop: 8 }}>EVERY DOT IS A PLAYER · TOP RIGHT = {mv < 0.5 ? "GOOD IN BOTH HALVES" : "BETTER IN BIG SERIES IN BOTH HALVES"}</Tiny>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        <rect x={SX - 400} y={SY - 400} width={800} height={800} fill="#ffffff" fillOpacity={0.03} />
        <line x1={SX - 400} x2={SX + 400} y1={SY} y2={SY} stroke="#fff" strokeOpacity={0.25} strokeWidth={2} />
        <line x1={SX} x2={SX} y1={SY - 400} y2={SY + 400} stroke="#fff" strokeOpacity={0.25} strokeWidth={2} />
        <line x1={SX - 400} y1={SY + 400} x2={SX - 400 + 800 * lineK} y2={SY + 400 - 800 * lineK} stroke={UP} strokeWidth={6} strokeLinecap="round" opacity={lineK > 0 ? 0.9 : 0} />
      </svg>
      <div style={{ opacity: head * (1 - mv) }}>{ax("ONE HALF OF HIS GAMES", "THE OTHER HALF")}</div>
      <div style={{ opacity: mv }}>{ax("DROP IN ONE HALF OF HIS BIG SERIES", "THE OTHER HALF")}</div>
      {SPTS.map((p, i) => {
        const has = p.ba !== undefined;
        const t = ease(f, dotsAt + (i % 30), 10) * (has ? 1 : 1 - mv);
        if (t <= 0) return null;
        const x0 = p.a, y0 = p.b, x1 = has ? p.ba! : p.a, y1 = has ? p.bb! : p.b;
        const zs = SPX * (1 + mv), lim = 480 / (1 + mv);
        const x = SX + Math.max(-lim, Math.min(lim, x0 + (x1 - x0) * mv)) * zs, y = SY - Math.max(-lim, Math.min(lim, y0 + (y1 - y0) * mv)) * zs;
        const nm = NAMED[p.n];
        if (nm) return null;
        return p.face ? (
          <div key={i} style={{ position: "absolute", left: x - 19, top: y - 19, width: 38, height: 38, borderRadius: "50%", overflow: "hidden", border: "2px solid #E6E6E0", boxSizing: "border-box", background: "#2A2D33", opacity: t }}>
            <Img src={staticFile(`players/${p.face}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 20%" }} />
          </div>
        ) : <div key={i} style={{ position: "absolute", left: x - 7, top: y - 7, width: 14, height: 14, borderRadius: "50%", background: JX.grey, opacity: 0.75 * t }} />;
      })}
      {SPTS.filter((p) => NAMED[p.n]).map((p, i) => {
        const nm = NAMED[p.n], t = k(f, lineAt + 8 + i * 6, 10);
        const zs = SPX * (1 + mv);
        const x = SX + (p.a + ((p.ba ?? p.a) - p.a) * mv) * zs, y = SY - (p.b + ((p.bb ?? p.b) - p.b) * mv) * zs;
        return (
          <React.Fragment key={p.n}>
            <Face x={x} y={y} r={34} col={nm.col} src={p.face!} s={0.6 + 0.4 * t} dim={Math.max(0.0001, t)} />
            <div style={{ position: "absolute", left: x - 80, width: 160, textAlign: "center", top: y + 38, opacity: t }}><Tiny col={JX.ink} size={20} style={{ textShadow: "0 2px 6px #000" }}>{nm.t}</Tiny></div>
          </React.Fragment>
        );
      })}
      <div style={{ position: "absolute", left: SX + 430, top: SY - 40, opacity: cloud }}><Big size={64}>JUST A CLOUD</Big></div>
      <Subs show={sub} ids={["8gh"]} texts={C8gh.texts} clock={C8gh} />
    </AbsoluteFill>
  );
};

/* ================================================= [m56] the hot hand, flat =================================================
 * Ref: Jxmy lollipops, "This MVP Race Makes No Sense" (eatF7QHwga4) g09/g10: a stem from the zero line to a dot per
 * group, the value beside it, green only where something stands out. Here one stem per win streak (1 to 5+ in a row),
 * all sitting on the "what their level says" line. Data: analysis/models-v2/m13_hot_hand_curve.json (won minus Elo after
 * 1-5+ straight wins: -0.5, +0.1, -0.8, +1.0, -0.2) and m7 (after any win, learning model 56.6% vs 56.4% actual). */
const Cm56 = voClock(["m56"]);
export const LM56_DUR7 = Cm56.dur + 24;
const HH = [{ x: "1", v: -0.5, cue: "won" }, { x: "2", v: 0.1, cue: "two" }, { x: "3", v: -0.8, cue: "three" }, { x: "4", v: 1.0, cue: "three" }, { x: "5+", v: -0.2, cue: "five" }];
export const HotHandFlat: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = Cm56;
  const head = k(f, 0, 10), zero = k(f, wa(0, "learns"), 12), gone = k(f, wa(0, "disappears"), 12);
  const X0 = 520, XS = 230, Z = 600, PY = 70; // px per percent
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 110, textAlign: "center", opacity: head }}>
        <Big size={60} style={{ letterSpacing: 3 }}>AFTER WINNING SEVERAL IN A ROW</Big>
        <Tiny col={JX.mute} size={22} style={{ marginTop: 12 }}>NEXT GAME WON, COMPARED WITH WHAT THEIR LEVEL SAYS</Tiny>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[-3, -2, -1, 1, 2, 3].map((v) => (
          <g key={v} opacity={head}>
            <line x1={X0 - 120} x2={X0 + 4 * XS + 120} y1={Z - v * PY} y2={Z - v * PY} stroke="#fff" strokeOpacity={0.06} strokeWidth={2} />
            <text x={X0 - 140} y={Z - v * PY + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={20} fill={JX.mute}>{v > 0 ? `+${v}%` : `−${-v}%`}</text>
          </g>))}
        <line x1={X0 - 120} x2={X0 + 4 * XS + 120} y1={Z} y2={Z} stroke={JX.ink} strokeWidth={4} strokeDasharray="16 10" opacity={0.35 + 0.65 * zero} />
      </svg>
      <div style={{ position: "absolute", left: X0 + 4 * XS + 140, top: Z - 26, opacity: zero }}><Tiny col={JX.ink} size={20}>WHAT THEIR<br />LEVEL SAYS</Tiny></div>
      {HH.map((h, i) => {
        const t = ease(f, wa(0, h.cue) + (i === 3 ? 8 : 0), 14), x = X0 + i * XS, y = Z - h.v * PY * t;
        return (
          <div key={i} style={{ opacity: t }}>
            <div style={{ position: "absolute", left: x - 3, top: Math.min(y, Z), width: 6, height: Math.abs(y - Z), background: JX.grey }} />
            <div style={{ position: "absolute", left: x - 20, top: y - 20, width: 40, height: 40, borderRadius: "50%", background: JX.grey, border: `4px solid ${JX.ink}`, boxSizing: "border-box" }} />
            <div style={{ position: "absolute", left: x - 100, width: 200, top: h.v >= 0 ? y - 74 : y + 28, textAlign: "center" }}><Big size={40}>{h.v > 0 ? "+" : h.v < 0 ? "−" : ""}{Math.abs(h.v).toFixed(1)}%</Big></div>
            <div style={{ position: "absolute", left: x - 100, width: 200, top: Z + 220, textAlign: "center" }}><Big size={64}>{h.x}</Big></div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: X0 - 120, width: 4 * XS + 240, top: Z + 300, textAlign: "center", opacity: head }}><Tiny col={JX.mute} size={22}>WINS IN A ROW BEFORE THE GAME</Tiny></div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 262, textAlign: "center", opacity: gone * (1 - k(f, wa(0, "two"), 10)) }}>
        <Big size={46} col={JX.ink}>AFTER A WIN: 56.4% WON, 56.6% EXPECTED</Big>
      </div>
      <Subs show={sub} ids={["m56"]} texts={Cm56.texts} clock={Cm56} />
    </AbsoluteFill>
  );
};

/* ================================================= [V1]-[V3b] the ranking, as a spotlit list =================================================
 * Ref: Jxmy ranked list with spotlight, "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I) g11 (top-5
 * reveal: numbered rows, the one being talked about lit, the rest dimmed) and "This MVP Race Makes No Sense" (eatF7QHwga4)
 * g02 (tall rows, big rank number, the lit row in colour). Order: analysis/models-v2/effect_ladder.csv (ay 03:22). A chip
 * on a row only shows the number the voice says. */
const CV7 = voClock(["V1", "V2", "V3", "V3b"]);
export const LV_DUR7 = CV7.dur + 24;
export const RankingList: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CV7;
  const head = k(f, 0, 10);
  const R = [
    { t: "EXPECTED TO LOSE ANYWAY", at: wa(0, "biggest"), chip: "FAVOURITE LOSES 4 IN 10", chipAt: wa(0, "four") },
    { t: "PEAKING AT THE RIGHT TIME", at: wa(1, "second"), chip: "T1 AT WORLDS", chipAt: wa(1, "t1") },
    { t: "THE PICK", at: wa(2, "third"), chip: "ABOUT 2%", chipAt: wa(2, "two") },
    { t: "EXPECTATIONS", at: wa(2, "fourth"), chip: "A FEW % AT MOST", chipAt: wa(2, "few") },
    { t: "PRESSURE", at: wa(3, "pressure"), chip: "HITS SINGLE PLAYERS", chipAt: wa(3, "single") },
    { t: "MOMENTUM", at: wa(3, "momentum"), chip: "NOT REALLY THERE", chipAt: wa(3, "isn") },
  ];
  const cur = R.reduce((acc, r, i) => (f >= r.at ? i : acc), -1);
  const notThis = interpolate(f, [wa(0, "wasn"), wa(0, "wasn") + 8, wa(1, "second") - 4, wa(1, "second")], [0, 1, 1, 0], clamp);
  const RY = 220, RH = 112;
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 80, textAlign: "center", opacity: head }}>
        <Big size={70} style={{ letterSpacing: 3 }}>WHY PROS "CHOKE", RANKED</Big>
      </div>
      {R.map((r, i) => {
        const o = ease(f, r.at, 14), lit = i === cur, y = RY + i * RH, chip = lit ? k(f, r.chipAt, 10) : 0;
        return (
          <div key={i} style={{ position: "absolute", left: 300, top: y, width: 1320, height: RH - 18, opacity: o * (lit ? 1 : 0.42), transform: `translateX(${(1 - o) * 40}px)`,
            display: "flex", alignItems: "center", background: lit ? "#2A2D33" : "transparent", borderRadius: 14 }}>
            <div style={{ width: 130, flexShrink: 0, height: RH - 18, borderRadius: "14px 0 0 14px", background: lit ? JX.gold : "#33373E", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <Big size={78} col={lit ? JX.dark : JX.ink}>{i + 1}</Big></div>
            <div style={{ marginLeft: 40, flex: 1, whiteSpace: "nowrap" }}><Big size={56}>{r.t}</Big></div>
            <div style={{ marginRight: 30, opacity: chip }}><span style={{ background: JX.ink, color: JX.dark, fontFamily: OSW, fontWeight: 700, fontSize: 30, padding: "6px 20px", borderRadius: 30, whiteSpace: "nowrap" }}>{r.chip}</span></div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 300, width: 1320, top: RY + RH + 30, textAlign: "center", opacity: notThis }}>
        <span style={{ background: JX.red, color: "#fff", fontFamily: OSW, fontWeight: 700, fontSize: 40, padding: "6px 28px", borderRadius: 34 }}>THE 2026 FINAL WASN'T THIS ONE: GEN.G WERE CLEAR FAVOURITES</span>
      </div>
      <Subs show={sub} ids={["V1", "V2", "V3", "V3b"]} texts={CV7.texts} clock={CV7} />
    </AbsoluteFill>
  );
};

/* ================================================= [6]-[7] lane at 15, stat table =================================================
 * Ref: Jxmy stat table with jersey columns, "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) g12 lineups-and-rotations
 * (one tall column per player: dark number cells stacked on top, the player's cut-out in team colour underneath, columns
 * filling in left to right as each one is named). Here the two cells are ALL YEAR and THE FINAL (gold lead at 15 over the
 * player opposite); THE FINAL is red when behind, green when ahead. Data: analysis/draft6/lane_final.csv (unchanged lines). */
const C67T = voClock(["6", "7"]);
export const L6_7_DUR7 = C67T.dur + 24;
const LT = [
  { n: "CHOVY", src: "chovy.png", g: true, s: 288, fi: -520 },
  { n: "CANYON", src: "canyon.png", g: true, s: 60, fi: -330 },
  { n: "KIIN", src: "kiin.png", g: true, s: 302, fi: -320 },
  { n: "RULER", src: "ruler.png", g: true, s: 95, fi: 700 },
  { n: "KNIGHT", src: "knight.png", g: false, s: 488, fi: 520 },
  { n: "BIN", src: "bin.png", g: false, s: 371, fi: 320 },
];
const TCW = 212, TCG = 18, TX0 = 300, TTOP = 230;
const tcx = (i: number) => TX0 + i * (TCW + TCG) + (i >= 4 ? 46 : 0);
export const LaneTable: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C67T;
  const head = k(f, 0, 10);
  const cue = [
    { s: wa(0, "year"), fi: wa(0, "final") },
    { s: wa(0, "canyon"), fi: wa(0, "canyon") + 12 },
    { s: wa(0, "kiin"), fi: wa(0, "kiin") + 12 },
    { s: wa(0, "ruler"), fi: wa(0, "seven") },
    { s: wa(1, "year"), fi: wa(1, "again") },
    { s: wa(1, "blg"), fi: wa(1, "blg") + 12 },
  ];
  const fmt = (v: number) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v)}`;
  const cell = (top: number, h: number, children: React.ReactNode, o: number, bg = "#0F1012") => (
    <div style={{ position: "absolute", top, height: h, left: 0, width: TCW, background: bg, opacity: o, display: "flex", alignItems: "center", justifyContent: "center" }}>{children}</div>
  );
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: TX0, top: 80, opacity: head }}>
        <Big size={60}>GOLD LEAD AT 15 MINUTES</Big>
        <Tiny col={JX.mute} size={22} style={{ marginTop: 12 }}>OVER THE PLAYER OPPOSITE</Tiny>
      </div>
      <div style={{ position: "absolute", left: 60, width: TX0 - 84, top: TTOP + 70, height: 100, display: "flex", alignItems: "center", justifyContent: "flex-end", opacity: head }}>
        <Tiny col={JX.mute} size={22}>ALL YEAR</Tiny></div>
      <div style={{ position: "absolute", left: 60, width: TX0 - 84, top: TTOP + 176, height: 130, display: "flex", alignItems: "center", justifyContent: "flex-end", opacity: head }}>
        <Tiny col={JX.ink} size={24}>THE FINAL</Tiny></div>
      {LT.map((r, i) => {
        const o = ease(f, cue[i].s - 4, 12), fo = ease(f, cue[i].fi, 12);
        const team = r.g ? JX.gold : JX.blue;
        const fcol = r.fi >= 0 ? UP : DOWN;
        return (
          <div key={r.n} style={{ position: "absolute", left: tcx(i), top: TTOP, width: TCW, height: 672, opacity: o, transform: `translateY(${(1 - o) * 40}px)` }}>
            {cell(0, 64, <Big size={40}>{r.n}</Big>, 1, "#26292F")}
            {cell(70, 100, <Big size={56}>{fmt(r.s)}</Big>, 1)}
            {cell(176, 130, <Big size={76} col={fo > 0.5 ? fcol : JX.ink}>{fmt(r.fi)}</Big>, fo, fo > 0.5 ? `${fcol}33` : "#0F1012")}
            <div style={{ position: "absolute", top: 312, left: 0, width: TCW, height: 360, background: `linear-gradient(180deg, ${team}, ${team}99)`, overflow: "hidden" }}>
              <Img src={staticFile(`players/${r.src}`)} style={{ position: "absolute", bottom: 0, left: -60, width: TCW + 120, height: TCW + 120, objectFit: "cover" }} />
            </div>
          </div>
        );
      })}
      <Subs show={sub} ids={["6", "7"]} texts={C67T.texts} clock={C67T} />
    </AbsoluteFill>
  );
};

/* ================================================= [8j]-[8k] do favourites freeze? small multiples =================================================
 * Ref: Jxmy small multiples, "Are NBA Players Today Actually Better Than Players Of The Past?" (WyYOm44eQyI) g10 (the same
 * small chart repeated in panels side by side under one title, each panel filling in as it's talked about). Here the
 * repeated chart is a ring: how often the favourite won, with a tick where it was expected to land. Regular season and
 * finals: Elo (models-v2 M1, 65.0 vs 64.4; REPORT row 8j, 59.8 vs 59.5). Game 5s: the learning model (M2, 56.4 vs 55.6). */
const CJ7 = voClock7(["8j", "8k"]); // draft 7: [8k] 17.26 s with the "gaps get bigger" beat
export const L8JK_DUR7 = CJ7.dur + 24;
const RINGS = [
  { t: "REGULAR SEASON", n: "19,029 GAMES", won: 64.4, ex: 65.0 },
  { t: "FINALS", n: "731 GAMES", won: 59.5, ex: 59.8 },
  { t: "GAME 5S", n: "381 GAMES", won: 55.6, ex: 56.4 },
];
export const FreezeRings: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CJ7;
  const head = k(f, 0, 10);
  const cue = [
    { p: wa(0, "favourites"), arc: wa(0, "supposed"), tick: wa(0, "supposed") },
    { p: wa(0, "finals"), arc: wa(0, "fifty"), tick: wa(0, "sixty") },
    { p: wa(1, "fives"), arc: wa(1, "fives") + 8, tick: wa(1, "couple") },
  ];
  const CXS = [400, 960, 1520], CY = 600, R = 165, SW = 36;
  // [8k] "in big games the gaps get bigger": rings step out, two bars from one zero line (models-v2 REPORT-2 N2 "Why":
  // favourites' laners +49 gold at 15 vs their normal games, underdogs' -44)
  const gapIn = ease(f, wa(1, "gaps"), 14), out = 1 - gapIn;
  const favT = ease(f, wa(1, "favourite"), 20), dogT = ease(f, wa(1, "underdog"), 20);
  const pt = (pct: number, rr: number, cx: number) => {
    const a = (pct / 100) * 2 * Math.PI - Math.PI / 2;
    return [cx + rr * Math.cos(a), CY + rr * Math.sin(a)];
  };
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 80, textAlign: "center", opacity: head * out }}>
        <Big size={64}>HOW OFTEN THE FAVOURITE WON</Big>
      </div>
      {RINGS.map((g, i) => {
        const po = ease(f, cue[i].p - 4, 12), at = ease(f, cue[i].arc, 24), to = ease(f, cue[i].tick, 10), cx = CXS[i];
        const v = g.won * at, [ex, ey] = pt(v, R, cx), large = v > 50 ? 1 : 0;
        const [t1x, t1y] = pt(g.ex, R - SW / 2 - 14, cx), [t2x, t2y] = pt(g.ex, R + SW / 2 + 14, cx);
        return (
          <AbsoluteFill key={g.t} style={{ opacity: out }}>
            <div style={{ position: "absolute", left: cx - 260, width: 520, top: 250, height: 700, borderRadius: 20, background: "#1D2025", opacity: po }} />
            <div style={{ position: "absolute", left: cx - 260, width: 520, top: 280, textAlign: "center", opacity: po }}>
              <Big size={46}>{g.t}</Big>
              <Tiny col={JX.mute} size={18} style={{ marginTop: 8 }}>{g.n}</Tiny>
            </div>
            <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: po }}>
              <circle cx={cx} cy={CY} r={R} fill="none" stroke="#33373E" strokeWidth={SW} />
              {at > 0.001 && <path d={`M ${cx} ${CY - R} A ${R} ${R} 0 ${large} 1 ${ex} ${ey}`} fill="none" stroke={JX.ink} strokeWidth={SW} />}
              <line x1={t1x} y1={t1y} x2={t2x} y2={t2y} stroke={JX.gold} strokeWidth={8} strokeLinecap="round" opacity={to} />
            </svg>
            <div style={{ position: "absolute", left: cx - 150, width: 300, top: CY - 52, textAlign: "center", opacity: at }}>
              <Big size={84}>{v.toFixed(1)}%</Big>
              <Tiny col={JX.mute} size={18} style={{ marginTop: 6 }}>WON</Tiny>
            </div>
            <div style={{ position: "absolute", left: cx - 220, width: 440, top: CY + R + 50, textAlign: "center", opacity: to }}>
              <Big size={40} col={JX.gold}>EXPECTED {g.ex.toFixed(1)}%</Big>
            </div>
          </AbsoluteFill>
        );
      })}
      {gapIn > 0 && <GapBars o={gapIn} fav={favT} dog={dogT} />}
      <Subs show={sub} ids={["8j", "8k"]} texts={CJ7.texts} clock={CJ7} />
    </AbsoluteFill>
  );
};

/** [8k] beat: big games widen the lane gap. One zero line, the favourite's bar up, the underdog's down. */
export const GapBars: React.FC<{ o: number; fav: number; dog: number }> = ({ o, fav, dog }) => {
  const Z = 600, S = 4.2, W = 260;
  const bars = [
    { t: "FAVOURITE'S LANERS", v: 49, x: 960 - 330, t0: fav, col: JX.ink },
    { t: "UNDERDOG'S LANERS", v: -44, x: 960 + 70, t0: dog, col: JX.gold },
  ];
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 80, textAlign: "center" }}>
        <Big size={64}>IN BIG GAMES, THE GAPS GET BIGGER</Big>
        <Tiny col={JX.mute} size={22} style={{ marginTop: 14 }}>LANE GOLD AT 15 MINUTES, COMPARED WITH THEIR NORMAL GAMES</Tiny>
      </div>
      <div style={{ position: "absolute", left: 960 - 520, width: 1040, top: Z - 1, height: 3, background: "#8E97A3" }} />
      {bars.map((b) => {
        const h = Math.abs(b.v) * S * b.t0, up = b.v > 0;
        return (
          <React.Fragment key={b.t}>
            <div style={{ position: "absolute", left: b.x, width: W, top: up ? Z - h : Z + 2, height: h, background: b.col, borderRadius: up ? "6px 6px 0 0" : "0 0 6px 6px", opacity: b.t0 > 0 ? 1 : 0 }} />
            <div style={{ position: "absolute", left: b.x - 40, width: W + 80, textAlign: "center", top: up ? Z - h - 92 : Z + h + 14, opacity: b.t0 }}>
              <Big size={60} col={b.col}>{up ? "+" : ""}{Math.round(b.v * b.t0)}</Big>
            </div>
            <div style={{ position: "absolute", left: b.x - 40, width: W + 80, textAlign: "center", top: up ? Z + 22 : Z - 62, opacity: b.t0 }}>
              <Tiny col={JX.mute} size={24}>{b.t}</Tiny>
            </div>
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};
