// Draft 6 additions (2 Dec 2026, ay's variety ask): Los Ratones calendar timeline [35]-[36], Worlds 2026 path [41c],
// finals unit chart [41d]. Same kit and hold rule as D6.tsx. Player photos: Leaguepedia LEC 2026 Versus headshots
// (public/players/lr-*.png, not pushed). Logos: Leaguepedia square logos (public/logos, not pushed).
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Concrete, Subs, clamp, easeOut, k, voClock } from "./lk";
import { Face, INTER, JX, OSW, Tiny } from "./jx";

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
export const WorldsPath: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C41c;
  const head = k(f, 0, 10);
  const fin = ease(f, wa(0, "final"), 16);
  const gAt = wa(0, "gen.g"), bAt = wa(0, "blg");
  const lanes = [
    { team: "GenG.png", y: 300, s: GEN, at: (i: number) => gAt + i * 5 },
    { team: "Bilibili_Gaming.png", y: 780, s: BLG, at: (i: number) => bAt + i * 5 },
  ];
  const noLoss = interpolate(f, [wa(0, "single"), wa(0, "single") + 8], [0, 1], clamp);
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
      <Subs show={sub} ids={["41c"]} texts={C41c.texts} clock={C41c} />
    </AbsoluteFill>
  );
};

/* ================================================= [41d] finals after an earlier loss =================================================
 * Ref: Jxmy unit chart, "Are NBA Players Getting Too Good At Basketball?" (NKrTSqZXOI8) g03: one tile per game in a grid,
 * the ones that count lit, the rest grey. Here one tile per final (54) where only one team had already lost a series at
 * that event; lit green = that team won (22). The model's 37% is the dashed outline round the first 20 tiles.
 * Data: analysis/draft6/already_lost.json (54 finals, 22 won, 20.1 expected). Tiles wait for "finals": the paper page
 * covers the research half of the line in the edit. No CI shown, the line itself says the sample is small. */
const C41d = voClock(["41d"]);
export const L41D_DUR = C41d.dur + 24;
const NCOL = 9, TS = 84, TG = 16, GX0 = (1920 - (NCOL * TS + (NCOL - 1) * TG)) / 2 - 220, GY0 = 250;
export const FinalsUnits: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C41d;
  const tilesAt = wa(0, "finals"), wonAt = wa(0, "forty"), expAt = wa(0, "thirty"), nAt = wa(0, "fifty");
  const tx = (i: number) => GX0 + (i % NCOL) * (TS + TG), ty = (i: number) => GY0 + Math.floor(i / NCOL) * (TS + TG);
  const exp = ease(f, expAt, 14);
  const n54 = k(f, nAt, 10);
  // outline of the first 20 tiles: two full rows plus two tiles
  const ox = GX0 - 9, oy = GY0 - 9, rowW = NCOL * TS + (NCOL - 1) * TG + 18, rowH = TS + TG;
  const pathD = `M ${ox} ${oy} H ${ox + rowW} V ${oy + 2 * rowH} H ${tx(19) + TS + 9} V ${oy + 3 * rowH} H ${ox} Z`;
  return (
    <AbsoluteFill>
      <Concrete />
      {Array.from({ length: 54 }).map((_, i) => {
        const t = ease(f, tilesAt + Math.floor(i / 3), 10);
        const lit = i < 22 ? ease(f, wonAt + i, 8) : 0;
        return (
          <div key={i} style={{ position: "absolute", left: tx(i), top: ty(i), width: TS, height: TS, borderRadius: 12, opacity: t, transform: `scale(${0.7 + 0.3 * t})`,
            background: lit > 0.5 ? UP : "#3A3E45", border: `3px solid ${lit > 0.5 ? UP : "#575C64"}`, boxSizing: "border-box",
            display: "flex", alignItems: "center", justifyContent: "center" }}>
            <svg width={44} height={44} viewBox="0 0 24 24" opacity={lit > 0.5 ? 0.9 : 0.35}>
              <path d="M7 3h10v3h3v2a4 4 0 0 1-4 4h-.3A5 5 0 0 1 13 14.9V18h3v3H8v-3h3v-3.1A5 5 0 0 1 8.3 12H8a4 4 0 0 1-4-4V6h3V3zm-1 5a2 2 0 0 0 1.2 1.8C7.1 9.2 7 8.6 7 8H6zm11 0v0c0 .6-.1 1.2-.2 1.8A2 2 0 0 0 18 8h-1z" fill={lit > 0.5 ? JX.dark : JX.ink} />
            </svg>
          </div>
        );
      })}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <path d={pathD} fill="none" stroke={JX.ink} strokeWidth={5} strokeDasharray="14 10" opacity={exp} />
      </svg>
      <div style={{ position: "absolute", left: 1330, top: 250, opacity: ease(f, wonAt, 12) }}>
        <Big size={150} col={UP}>41%</Big>
        <Tiny col={JX.ink} size={22} style={{ marginTop: 8 }}>WON THE FINAL</Tiny>
      </div>
      <div style={{ position: "absolute", left: 1330, top: 520, opacity: exp }}>
        <Big size={110} col={JX.grey}>37%</Big>
        <Tiny col={JX.mute} size={22} style={{ marginTop: 8 }}>THE MODEL EXPECTED</Tiny>
      </div>
      <div style={{ position: "absolute", left: GX0, top: GY0 + 6 * (TS + TG) + 20, opacity: n54 }}>
        <Tiny col={JX.mute} size={24}>54 FINALS</Tiny>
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
        <div style={{ height: 26, borderLeft: `5px solid ${UP}`, borderRight: `5px solid ${UP}`, borderBottom: `5px solid ${UP}` }} />
        <div style={{ textAlign: "center", marginTop: 14 }}><Big size={72} col={UP}>13 MORE THAN EXPECTED</Big></div>
      </div>
      {NL.map((p, i) => {
        const o = k(f, wa(0, p.cue) + (i === 1 ? 14 : 0), 10);
        const v = p.name === "FAKER" ? p.v * fk : p.v;
        const x = xv(v), cy = p.up ? NY - 170 : NY + 150;
        return (
          <div key={i} style={{ opacity: o }}>
            <div style={{ position: "absolute", left: x - 2, top: Math.min(cy, NY), width: 4, height: Math.abs(cy - NY), background: JX.ink, opacity: 0.5 }} />
            <div style={{ position: "absolute", left: x - 11, top: NY - 11, width: 22, height: 22, borderRadius: "50%", background: p.name === "FAKER" ? UP : JX.ink }} />
            <Face x={x} y={cy} r={70} col={p.ring} src={p.src} />
            <div style={{ position: "absolute", left: x - 150, width: 300, top: p.up ? cy - 158 : cy + 78, textAlign: "center" }}>
              <Big size={38}>{p.name}</Big>
              <Big size={36} col={p.name === "FAKER" ? UP : JX.ink}>{p.v > 0 ? "+" : "−"}{Math.abs(p.v).toFixed(1)}</Big>
            </div>
          </div>
        );
      })}
      <Subs show={sub} ids={["8d"]} texts={C8d.texts} clock={C8d} />
    </AbsoluteFill>
  );
};
