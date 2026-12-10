// Draft 9.2 graphics (4 Dec 2026), ay's notes of 3 Dec 23:29-23:58 and 4 Dec 01:04 (draft-v9/AY-NOTES-DRAFT9-1*.md,
// INTRO-PROPOSAL-9-2.md, KNIGHT-CLIP-ORDER-9-2.md). Lines and words: src/data/vo_p9.json (SCRIPT-10.md, scratch voice).
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER, Face } from "./jx";
import { Concrete, Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";
import ALL from "../data/d92_all_players.json";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const safe = (c: ReturnType<typeof voClock9>) => (i: number, t: string, n = 1) => { try { return c.wa(i, t, n); } catch { return 99999; } };

/* ============================ [O1-O4] Intro: Chovy vs Faker since 2018, silhouettes then the reveal ============================
 * Ref 1: Jxmy "Are NBA Players Today Actually Better..." (WyYOm44eQyI) g05 "Just like Mike", 6:03-6:45. Strips opened:
 *  g05 folder: strip_p01.jpg, strip_p03.jpg (tile at 6:29 enlarged to ref92/mike_tile.png). Measured:
 *  [F 6:03.50] hard cut from footage; dark ground; real cut-out full height on the left with the team mark behind his upper
 *   body; plain WHITE silhouette of the second player on the right; light grey title box top centre with a dark pill sub;
 *   centre panel about 40% wide with a thin border, two column headers in small caps, four rows: big white number, grey
 *   label in the middle, big white number; a blue underline under the better value of each row; footnote under the panel.
 *  [F 6:27] the right silhouette is swapped for the real player (hard swap, team mark appears behind him).
 * Ref 2 (the reveal move ay asked to mix in): NKrTSqZXOI8 g10 "Are the stats lying to us?", 8:51-9:14, strip_p01.jpg:
 *  [F 8:51-8:56] one player and his column alone; [F 8:56.5-8:57] the second player and his column slide in from the right
 *   in about 0.5 s, when he is first talked about.
 * Ours: both players white silhouettes (ay 23:48: stickers blacked out or white), Chovy's column lands word by word on O1,
 *  Faker's silhouette slides in on "another" (O2) and his numbers land on their words; underlines (our gold accent) on
 *  "better"; reveal on "Faker" / "Chovy" (O3); WORLDS WON row on O4, the one row where Faker's number is the better one.
 * Data: Oracle's Elixir June 2018-2026, LCK and internationals (INTRO-PROPOSAL-9-2.md); Worlds titles from Leaguepedia
 *  (T1 2023, 2024, 2025). */
const CI = voClock9(["O1", "O2", "O3", "O4"]);
export const G92_INTRO_DUR = CI.dur + 15;
export const IntroBoard: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CI);
  const slideR = w(1, "another") - 4;
  const better = w(2, "better");
  const revF = w(2, "faker"), revC = w(2, "chovy");
  const rows = [
    { lab: "WIN RATE", l: "69%", r: "64%", tl: w(0, "sixty"), tr: w(1, "sixty"), win: "l" },
    { lab: "KDA", l: "5.7", r: "3.9", tl: w(0, "five"), tr: w(1, "three", 1), win: "l" },
    { lab: "DPM", l: "630", r: "560", tl: w(0, "hundred"), tr: w(1, "hundred"), win: "l" }, // 9.9 (ay V1/V2): cue "six" prefix-matched "sixty" so DPM landed with win rate; label DPM // 9.7 (ay N1): simple counting stats like Jxmy's points/rebounds/assists, not CS (same OE data, INTRO-PROPOSAL-9-2.md table)
    { lab: "DEATHS A GAME", l: "1.7", r: "2.2", tl: w(0, "twice"), tr: w(1, "dies"), win: "l" },
    { lab: "WORLDS WON", l: "0", r: "3", tl: w(3, "hasn"), tr: w(3, "three"), win: "r" },
  ];
  const head = eo(f, 0, 8);
  const sx = interpolate(f, [slideR, slideR + 14], [560, 0], { ...clamp, easing: Easing.out(Easing.cubic) });
  const Side: React.FC<{ left: boolean }> = ({ left }) => {
    const rev = left ? revC : revF;
    const on = f >= rev ? 1 : 0;
    const pop = interpolate(f, [rev, rev + 3, rev + 9], [1, 1.04, 1], clamp);
    const col = left ? JX.gold : JX.red;
    return (
      <div style={{ position: "absolute", left: left ? 0 : 1380, top: 0, width: 540, height: 1080, transform: `translateX(${left ? 0 : sx}px)`, opacity: left ? head : 1 }}>
        <div style={{ position: "absolute", left: 70, top: 170, width: 400, height: 520, background: col, opacity: on * 0.9 }} />
        <div style={{ position: "absolute", left: 10, top: 330, width: 520, height: 520, transform: `scale(${pop})`, transformOrigin: "50% 100%" }}>
          <Img src={staticFile(`players/${left ? "chovy" : "faker"}.png`)} style={{ width: "100%", height: "100%", objectFit: "contain", filter: on ? "none" : "brightness(0) invert(1)" }} />
        </div>
        <div style={{ position: "absolute", left: 0, width: 540, top: 880, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 64, letterSpacing: 3, color: JX.ink, opacity: on }}>{left ? "CHOVY" : "FAKER"}</div>
      </div>
    );
  };
  const P = { l: 560, w: 800, t: 190, h: 690 };
  return (
    <AbsoluteFill>
      <Concrete />
      <Side left />
      {f >= slideR - 4 && <Side left={false} />}
      <div style={{ position: "absolute", left: P.l, top: P.t, width: P.w, height: P.h, border: "2px solid rgba(255,255,255,0.16)", background: "rgba(0,0,0,0.25)", opacity: head }} />
      <BoxTitle t="SINCE 2018" sub="EVERY LCK AND INTERNATIONAL GAME" o={head} cx={960} y={34} />
      {[0, 1].map((s) => (
        <div key={s} style={{ position: "absolute", left: s ? 1095 : 625, width: 200, top: 214, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 1.5,
          color: JX.mute, opacity: s ? eo(f, slideR, 10) : head }}>{f >= (s ? revF : revC) ? (s ? "FAKER" : "CHOVY") : "MID LANER"}</div>
      ))}
      {rows.map((r, i) => {
        const y = 270 + i * 120;
        const ol = eo(f, r.tl, 8), or = eo(f, r.tr, 8), lab = eo(f, Math.min(r.tl, r.tr), 8);
        const uT = i === 4 ? r.tr + 8 : better;
        const u = io(f, uT, 12);
        const Num: React.FC<{ v: string; x: number; o: number; underline: boolean }> = ({ v, x, o, underline }) => (
          <div style={{ position: "absolute", left: x - 150, width: 300, top: y, height: 100, textAlign: "center", opacity: o, transform: `translateY(${(1 - o) * 14}px)` }}>
            <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 74, lineHeight: "90px", color: JX.ink }}>{v}</div>
            {underline && <div style={{ position: "absolute", left: 150 - 80 * u, width: 160 * u, top: 94, height: 6, background: JX.gold }} />}
          </div>
        );
        return (
          <React.Fragment key={i}>
            <Num v={r.l} x={725} o={ol} underline={r.win === "l"} />
            <div style={{ position: "absolute", left: 880, width: 160, top: y + (r.lab.length > 10 ? 12 : 28), textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 30, lineHeight: 1.05, color: JX.mute, opacity: lab }}>{r.lab}</div>
            <Num v={r.r} x={1195} o={or} underline={r.win === "r"} />
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["O1", "O2", "O3", "O4"]} texts={CI.texts} clock={CI} />
    </AbsoluteFill>
  );
};

/* ============================ [2] Chovy vs the average LCK mid: 100 games each ============================
 * Ref: Jxmy E-F0qcmdWRA g08 unit chart (every 7 footer as a grid of faces, the ones that failed grey out), strip_p01.jpg
 *  opened (tile at about 2/3 of the span enlarged in ref92/u_h.png top). Measured: black ground, one title line, a grid of
 *  identical units filling row by row, then a subset changes state while the rest stays; no axes, the count is the chart.
 * Ours: two 10 x 10 grids of games (Chovy with an HD Riot photo, Worlds 2024; the average LCK mid as a plain silhouette
 *  card), cells turn gold for "ahead at 15" on "three games out of four" (73 vs 50), then red for "lost lane by 1,000+"
 *  on "two games out of every hundred" (2 vs 8); CS a minute lands on "nine". Data: LCK mids 2022-26 (Oracle's Elixir):
 *  Chovy ahead at 15 in 72.6%, behind by 1k+ in 2.1%; average 50% and 8.3%; season CS a minute 9.6 (GRAPH-DATA-AUDIT-9 Q1). */
const C2 = voClock9(["2"]);
export const G92_2_DUR = C2.dur + 15;
export const ChovyVsMid: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C2);
  const tGrid = w(0, "compared"), tAhead = w(0, "three"), tLost = w(0, "two"), tCs = w(0, "nine");
  const head = eo(f, 0, 8);
  const Grid: React.FC<{ x: number; ahead: number; lost: number }> = ({ x, ahead, lost }) => {
    const cells = [];
    for (let i = 0; i < 100; i++) {
      const r = Math.floor(i / 10), c = i % 10;
      const app = eo(f, tGrid + r * 2 + c * 0.6, 6);
      const g = eo(f, tAhead + (i % 37) * 0.35, 6) * (i < ahead ? 1 : 0);
      const isLost = i >= 100 - lost;
      const red = eo(f, tLost + (99 - i) * 1.5, 6) * (isLost ? 1 : 0);
      const bg = red > 0.01 ? JX.red : g > 0.5 ? JX.gold : "rgba(242,242,238,0.16)";
      cells.push(<div key={i} style={{ position: "absolute", left: x + c * 46, top: 330 + r * 46, width: 38, height: 38, borderRadius: 6, background: bg, opacity: app, transform: `scale(${0.7 + 0.3 * app})` }} />);
    }
    return <>{cells}</>;
  };
  const Count: React.FC<{ x: number; v: string; t: number; col: string; lab: string; y: number }> = ({ x, v, t, col, lab, y }) => {
    const o = eo(f, t + 6, 8);
    return (
      <div style={{ position: "absolute", left: x, width: 450, top: y, display: "flex", alignItems: "baseline", gap: 16, opacity: o }}>
        <span style={{ fontFamily: INTER, fontWeight: 900, fontSize: 64, color: col }}>{v}</span>
        <span style={{ fontFamily: OSW, fontWeight: 500, fontSize: 30, color: JX.mute }}>{lab}</span>
      </div>
    );
  };
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="OUT OF EVERY 100 GAMES" sub="LCK 2022 TO 2026" o={head} cx={960} y={34} />
      {/* headers */}
      <div style={{ position: "absolute", left: 300, top: 190, width: 450, height: 120, display: "flex", alignItems: "center", gap: 20, opacity: head }}>
        <div style={{ width: 160, height: 106, overflow: "hidden", border: `3px solid ${JX.gold}` }}>
          <Img src={staticFile("cards/chovy_w24_desk.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "46% 30%" }} />
        </div>
        <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.ink, letterSpacing: 2 }}>CHOVY</span>
      </div>
      <div style={{ position: "absolute", left: 1170, top: 190, width: 460, height: 120, display: "flex", alignItems: "center", gap: 20, opacity: head }}>
        <div style={{ width: 106, height: 106, borderRadius: "50%", background: "#2A2C30", border: "3px solid rgba(255,255,255,0.3)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: OSW, fontWeight: 700, fontSize: 36, color: JX.mute }}>AVG</div>
        <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 44, color: JX.ink, letterSpacing: 2, lineHeight: 1 }}>AVERAGE<br />LCK MID</span>
      </div>
      <Grid x={300} ahead={73} lost={2} />
      <Grid x={1170} ahead={50} lost={8} />
      <Count x={300} v="73" t={tAhead} col={JX.gold} lab="AHEAD AT 15" y={810} />
      <Count x={1170} v="50" t={tAhead} col={JX.ink} lab="AHEAD AT 15" y={810} />
      <Count x={300} v="2" t={tLost} col={JX.red} lab="LANE LOST BY 1,000+" y={890} />
      <Count x={1170} v="8" t={tLost} col={JX.ink} lab="LANE LOST BY 1,000+" y={890} />
      <div style={{ position: "absolute", left: 790, width: 340, top: 470, textAlign: "center", opacity: eo(f, tCs, 10), transform: `scale(${0.9 + 0.1 * eo(f, tCs, 10)})` }}>
        <div style={{ fontFamily: INTER, fontWeight: 900, fontSize: 110, color: JX.gold, lineHeight: 1 }}>9.6</div>
        <div style={{ fontFamily: OSW, fontWeight: 500, fontSize: 30, color: JX.mute, marginTop: 8 }}>CHOVY'S CS A MINUTE<br />ALL YEAR</div>
      </div>
      <Subs show={sub} ids={["2"]} texts={C2.texts} clock={C2} />
    </AbsoluteFill>
  );
};

/* ============================ [2b] The final: CS a minute, Chovy's year vs the final vs knight ============================
 * Ref: Jxmy Rlyp8PLqFS0 g07 horizontal bars with a face at the start of each bar (the 8n lab graph uses the diverging form;
 *  this is the plain one-sided form). Bars grow left to right in about 0.6 s, value at the bar end, the narrated bar in the
 *  accent and the rest one neutral step. Ours: "CHOVY ALL YEAR 9.6" stays as a grey ghost; on "dropped" Chovy's final bar
 *  shrinks from 9.6 to 7.7 (gold, the narrated one); knight's 8.5 grows on "knight". Data: CLAIMS-CHECK line 2 (7.72 vs 8.5),
 *  season 9.6 (GRAPH-DATA-AUDIT-9 Q1). knight is only in this panel (ay 23:29). */
const C2B = voClock9(["2b"]);
export const G92_2B_DUR = C2B.dur + 15;
export const FinalCs: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C2B);
  const head = eo(f, 0, 8);
  const tDrop = w(0, "dropped"), tK = w(0, "knight", 2);
  const X0 = 520, PX = 1180 / 10; // 10 CS a minute = 1180 px
  const chovyFinal = interpolate(f, [tDrop, tDrop + 22], [9.6, 7.7], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const kGrow = eo(f, tK, 18);
  const bars = [
    { y: 300, src: "chovy.png", col: JX.gold, name: "CHOVY · ALL YEAR", v: 9.6, show: head, fill: "rgba(242,242,238,0.22)", num: "9.6" },
    { y: 520, src: "chovy.png", col: JX.gold, name: "CHOVY · WORLDS FINAL", v: chovyFinal, show: eo(f, tDrop - 6, 6), fill: JX.gold, num: chovyFinal.toFixed(1) },
    { y: 740, src: "knight.png", col: JX.blue, name: "KNIGHT · WORLDS FINAL", v: 8.5 * kGrow, show: eo(f, tK - 6, 8), fill: "rgba(242,242,238,0.55)", num: (8.5 * kGrow).toFixed(1) },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="CS A MINUTE" sub="WORLDS FINAL VS BLG · 4 GAMES" o={head} cx={960} y={34} />
      {bars.map((b, i) => (
        <div key={i} style={{ opacity: b.show }}>
          <Face x={X0 - 110} y={b.y + 60} r={70} col={b.col} src={b.src} />
          <div style={{ position: "absolute", left: X0, top: b.y - 40, fontFamily: INTER, fontWeight: 800, fontSize: 26, letterSpacing: 1, color: JX.mute }}>{b.name}</div>
          <div style={{ position: "absolute", left: X0, top: b.y, width: b.v * PX, height: 120, background: b.fill, borderRadius: "0 10px 10px 0" }} />
          <div style={{ position: "absolute", left: X0 + b.v * PX + 24, top: b.y + 10, fontFamily: INTER, fontWeight: 900, fontSize: 90, lineHeight: "100px", color: i === 1 ? JX.gold : JX.ink }}>{b.num}</div>
        </div>
      ))}
      <Subs show={sub} ids={["2b"]} texts={C2B.texts} clock={C2B} />
    </AbsoluteFill>
  );
};

/* ============================ [8d-8e] Every player with 20+ best of fives: series won above Elo ============================
 * ay 01:04 (G4): one graph with all players, Chovy −0.7 and Faker +12.9, then the correction.
 * Ref: Jxmy GPH4nK5sQ-8 g06 number line (one value axis, faces at their numbers, the leader far out on his own; the draft 7
 *  version ay liked) widened to the whole pool as a dot strip like Jxmy eatF7QHwga4 g09 dot plot (one dot per team, the
 *  narrated ones lit). Ours: 203 grey dots stacked by value on one axis; Chovy and Faker as faces with their values on their
 *  words; on "correct" every dot slides to its calibrated value (Chovy −0.7 to +1.9, Faker stays first); on "underdog" chips
 *  with 19 and 47 (24 won) land under the faces. Data: analysis/models-v3/d92_2_series_above_elo_all_players.csv. */
const C8 = voClock9(["8d", "8en", "E1"]);  // draft 10: 8e re-voiced as 8en ("people call GOATs, like the ones up here")  // 9.9 sweep: E1 now plays over the live graph (was a frozen frame for 12 s)
export const G92_8D_DUR = C8.dur + 45; // 9.9 (ay V26): hold 1 s+ after the last face lands
type Row = [string, number, number];
const ROWS = ALL as Row[];
export const AllPlayers: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C8);
  const head = eo(f, 0, 8);
  const tDots = Math.min(w(0, "two"), 24), tChovy = w(0, "chovy"), tFaker = w(0, "faker");
  const tCor = w(1, "correct"), tDog = w(1, "nineteen"), tDog2 = w(1, "forty");
  const m = io(f, tCor, 30);
  // 9.9 sweep (penguin pace + MachineLoLing dim-the-rest): on "GOAT" the dots outside the Chovy-Faker gap dim; on E1's
  // "next to Faker" everything dims except Chovy and Faker, and the section ends on the two of them
  const tGoat = w(1, "goat"), tNext = w(2, "next");
  const dimOut = 1 - 0.65 * eo(f, tGoat, 12), dimAll = 1 - 0.7 * eo(f, tNext, 12);
  const MIN = -8, MAX = 16, L = 160, R = 1760, AXY = 600;
  const X = (v: number) => L + ((v - MIN) / (MAX - MIN)) * (R - L);
  // stack by 0.5 bins, alternating up/down from the axis
  const val = (r: Row) => r[1] * (1 - m) + r[2] * m;
  const bins: Record<string, number> = {};
  const dots = ROWS.map((r, i) => {
    const v = val(r);
    const b = Math.round(v * 2);
    const k = (bins[b] = (bins[b] ?? 0) + 1) - 1;
    const dy = (k % 2 === 0 ? -1 : 1) * Math.ceil(k / 2) * 14;
    return { r, i, x: X(b / 2), y: AXY + dy };
  });
  const lit = (name: string) => name === "Chovy" || name === "Faker";
  const ch = dots.find((d) => d.r[0] === "Chovy")!, fk = dots.find((d) => d.r[0] === "Faker")!;
  const chV = val(ch.r), fkV = val(fk.r);
  const fmt = (v: number) => `${v >= 0 ? "+" : "−"}${Math.abs(v).toFixed(1)}`;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="BEST OF FIVES WON ABOVE ELO" sub="ALL 203 PLAYERS WITH 20+ ON STAGE" o={head} cx={960} y={34} />
      {/* axis */}
      <div style={{ position: "absolute", left: L, top: AXY + 160, width: R - L, height: 2, background: "rgba(255,255,255,0.35)", opacity: head }} />
      {[-5, 0, 5, 10, 15].map((t) => (
        <div key={t} style={{ position: "absolute", left: X(t) - 150, width: 300, top: AXY + 172, textAlign: "center", whiteSpace: "nowrap", fontFamily: INTER, fontWeight: 700, fontSize: 26, color: t === 0 ? JX.ink : JX.mute, opacity: head }}>{t > 0 ? `+${t}` : t < 0 ? `−${-t}` : "0 = AS EXPECTED"}</div>
      ))}
      <div style={{ position: "absolute", left: X(0) - 1, top: 420, width: 2, height: AXY + 160 - 420, background: "rgba(255,255,255,0.18)", opacity: head }} />
      {dots.map((d) => {
        const o = eo(f, tDots + (d.i % 40) * 0.5, 8) * (val(d.r) >= 8 ? dimAll : Math.min(dimOut, dimAll));
        if (lit(d.r[0])) return null;
        return <div key={d.i} style={{ position: "absolute", left: d.x - 7, top: d.y - 7, width: 14, height: 14, borderRadius: "50%", border: "2.5px solid rgba(240,240,236,0.9)", boxSizing: "border-box", opacity: o }} />;{/* 9.8 ref: Jxmy GPH4nK5sQ-8 g06 hollow white rings */}
      })}
      {[{ d: ch, t: tChovy, v: chV, col: JX.gold, src: "chovy.png", up: true, name: "CHOVY" }, { d: fk, t: tFaker, v: fkV, col: JX.red, src: "faker.png", up: true, name: "FAKER" }].map((p, i) => {
        const o = eo(f, p.t, 10);
        const fy = 360;
        return (
          <div key={i} style={{ opacity: o }}>
            <div style={{ position: "absolute", left: p.d.x - 2, top: fy + 70, width: 4, height: p.d.y - fy - 70, background: p.col }} />
            <div style={{ position: "absolute", left: p.d.x - 9, top: p.d.y - 9, width: 18, height: 18, borderRadius: "50%", background: p.col }} />
            <Face x={p.d.x} y={fy} r={70} col={p.col} src={p.src} s={0.8 + 0.2 * o} />
            <div style={{ position: "absolute", left: i === 0 ? p.d.x + 90 : p.d.x - 390, width: 300, top: fy - 58, textAlign: i === 0 ? "left" : "right" }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: JX.ink }}>{p.name}</div>
              <div style={{ fontFamily: INTER, fontWeight: 900, fontSize: 56, color: i === 0 ? JX.gold : JX.ink, lineHeight: 1.05 }}>{i === 1 && f >= tCor ? "1ST" : fmt(p.v)}</div>
            </div>
          </div>
        );
      })}
      {/* correction tag */}
      <div style={{ position: "absolute", left: 660, width: 600, textAlign: "center", top: AXY + 320, fontFamily: INTER, fontWeight: 800, fontSize: 26, letterSpacing: 1, color: JX.ink, background: "rgba(255,255,255,0.08)", padding: "8px 18px", opacity: eo(f, tCor, 10)}}>CORRECTED FOR ELO'S BIG FAVOURITES</div>
      {/* underdog chips */}
      {[{ d: ch, t: tDog, txt: "UNDERDOG IN 19 SERIES" }, { d: fk, t: tDog2, txt: "UNDERDOG IN 47 · WON 24" }].map((c, i) => (
        <div key={i} style={{ position: "absolute", left: Math.min(c.d.x - 210, 1340), width: 420, top: AXY + 236, textAlign: "center", opacity: eo(f, c.t, 10) }}>
          <span style={{ display: "inline-block", background: JX.dark, border: "2px solid rgba(255,255,255,0.25)", borderRadius: 30, padding: "8px 22px", fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.ink }}>{c.txt}</span>
        </div>
      ))}
      {/* 9.8 (ay P13, 9.7 note at 7:04): no arrow into space; each named player sits on his own dot. Three players between
          Chovy and Faker (corrected values, d92_2 csv rank_cal 2, 3, 5): Bin +12.6, Caps +10.7, knight +10.4. Each gets
          his dot lit, a thin stem up to a small face and his name + value, faces in a row above the cluster. */}
      {(() => {
        const tUp = w(1, "here")  // 9.9 (ay V11): on "the players up here", not "Chovy moves up";
        // 9.9 (ay V11): faces sit in the gap between Chovy and Faker (row x 1150-1410, above the dots), name + value under each
        const near: [string, string, string, number][] = [["knight (Zhuo Ding)", "knight.png", "KNIGHT", 1250], ["Caps", "caps.png", "CAPS", 1390], ["Bin (Chen Ze-Bin)", "bin.png", "BIN", 1530]];
        return near.map(([key, src, n, fx], i) => {
          const d = dots.find((q) => q.r[0] === key)!; const o = eo(f, tUp + i * 4, 8), fy = 450;
          return (<div key={n} style={{ opacity: o * dimAll }}>
            <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
              <line x1={fx} y1={fy + 112} x2={d.x} y2={d.y - 9} stroke="rgba(255,255,255,0.75)" strokeWidth={3} />
              <circle cx={d.x} cy={d.y} r={9} fill={JX.ink} />
            </svg>
            <Face x={fx} y={fy} r={38} col={JX.ink} src={src} s={0.85 + 0.15 * o} />
            <div style={{ position: "absolute", left: fx - 60, width: 120, top: fy + 44, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 24, letterSpacing: 1, color: JX.ink, lineHeight: 1.05 }}>{n}<br /><span style={{ fontFamily: INTER, fontWeight: 900, fontSize: 28 }}>{fmt(val(d.r))}</span></div>
          </div>);
        });
      })()}
      <Subs show={sub} ids={["8d", "8en", "E1"]} texts={C8.texts} clock={C8} />
    </AbsoluteFill>
  );
};

/* ======================================= batch 2 (4 Dec): lines whose data landed overnight ======================================= */
const back = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });
const Lbl: React.FC<{ x: number; y: number; w?: number; o?: number; size?: number; col?: string; align?: "left" | "right" | "center"; children: React.ReactNode }> = ({ x, y, w = 400, o = 1, size = 30, col = JX.ink, align = "left", children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: align, opacity: o, fontFamily: INTER, fontWeight: 800, fontSize: size, color: col, lineHeight: 1.15 }}>{children}</div>
);
const Big: React.FC<{ x: number; y: number; w?: number; o?: number; size?: number; col?: string; align?: "left" | "right" | "center"; children: React.ReactNode }> = ({ x, y, w = 400, o = 1, size = 120, col = JX.ink, align = "left", children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: align, opacity: o, fontFamily: OSW, fontWeight: 700, fontSize: size, color: col, lineHeight: 1 }}>{children}</div>
);

/* [U1] underdogs as counts (ay G12). Ref: Jxmy Rlyp8PLqFS0 g07 horizontal bars (one bar per row from a common zero, value at
 *  the bar end, the narrated bar in the accent, the rest one neutral step); the question title kept from the graph lab U1.
 * Ours: per situation two bars on one count axis: UNDERDOGS WON (gold) and ELO EXPECTED (outline), on their words.
 * Data: DRAFT92-DATA §12 (finals 296 vs 294; Worlds/MSI knockouts 216 vs 216; game fives 139 vs 139). */
const CU1 = voClock9(["U1"]);
export const G92_U1_DUR = CU1.dur + 15;
export const UnderdogCounts: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CU1);
  const q = io(f, w(0, "finals") - 6, 14);
  const rows = [
    { n: "FINALS", won: 296, exp: 294, tw: w(0, "two", 1), te: w(0, "two", 2) },
    { n: "WORLDS AND MSI KNOCKOUTS", won: 216, exp: 216, tw: w(0, "two", 3), te: w(0, "exactly", 1) },
    { n: "GAME FIVES", won: 139, exp: 139, tw: w(0, "hundred", 4), te: w(0, "exactly", 2) },
  ];
  const X0 = 720, S = 3.4;
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: interpolate(q, [0, 1], [300, 40]), textAlign: "center", transform: `scale(${1 - 0.55 * q})`, transformOrigin: "50% 0" }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 1.05, color: JX.ink, opacity: back(f, w(0, "checked"), 10) }}>DO UNDERDOGS PLAY BETTER</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 1.05, color: JX.gold, opacity: back(f, w(0, "nothing"), 10) }}>WITH NOTHING TO LOSE?</div>
      </div>
      <div style={{ position: "absolute", left: X0, top: 250, display: "flex", gap: 44, opacity: q, fontFamily: INTER, fontWeight: 800, fontSize: 28, alignItems: "center", color: JX.ink }}>
        <span style={{ display: "flex", alignItems: "center", gap: 12 }}><span style={{ width: 34, height: 22, background: JX.gold, display: "inline-block" }} />GAMES UNDERDOGS WON</span>
        <span style={{ display: "flex", alignItems: "center", gap: 12 }}><span style={{ width: 34, height: 22, border: "4px solid #E6E8EA", boxSizing: "border-box", display: "inline-block" }} />ELO EXPECTED</span>
      </div>
      {rows.map((r, i) => {
        const y = 360 + i * 210, gw = io(f, r.tw, 18), ge = io(f, r.te, 18);
        return (
          <div key={r.n} style={{ opacity: q }}>
            <Big x={60} y={y + 4} w={620} size={50} align="right" o={eo(f, r.tw - 10, 8)}>{r.n}</Big>
            <div style={{ position: "absolute", left: X0, top: y, width: r.won * S * gw, height: 62, background: JX.gold }} />
            <Lbl x={X0 + r.won * S * gw + 16} y={y + 8} o={eo(f, r.tw + 8, 8)} size={40} col={JX.gold}>{r.won}</Lbl>
            <div style={{ position: "absolute", left: X0, top: y + 74, width: r.exp * S * ge, height: 62, border: "4px solid #E6E8EA", boxSizing: "border-box" }} />
            <Lbl x={X0 + r.exp * S * ge + 16} y={y + 82} o={eo(f, r.te + 8, 8)} size={40}>{r.exp}</Lbl>
          </div>);
      })}
      <div style={{ position: "absolute", left: X0, top: 340, width: 4, height: 640, background: "rgba(255,255,255,0.4)", opacity: q }} />
      <Subs show={sub} ids={["U1"]} texts={CU1.texts} clock={CU1} />
    </AbsoluteFill>
  );
};

/* [U2] the real "one in five" (ay G13). Ref: Jxmy 4lbvnNVGd-I g05 bars from a zero line (flat tops, value above, thin grid).
 * Ours: two columns, NORMAL GAMES and BIG GAMES, height = share of behind underdogs that came back, counts under each, a
 *  white tick for the model's expectation on the big one. Data: DRAFT92-DATA §12: normal 1,492 of 7,667 (19.5%), expected
 *  1,492; big 579 of 2,666 (21.7%), expected 566 (21.2%). */
const CU2 = voClock9(["U2"]);
export const G92_U2_DUR = CU2.dur + 15;
export const OneInFive: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CU2);
  const head = eo(f, 0, 8);
  const tBig = w(0, "big"), tBack = w(0, "five", 1), tNormal = w(0, "normal"), tExp = w(0, "sixty");
  const Z = 860, S = 22; // px per %
  const cols = [
    { n: "BIG GAMES", v: 21.7, c: "579 OF 2,666", x: 1060, t: tBack, col: JX.gold },
    { n: "NORMAL GAMES", v: 19.5, c: "1,492 OF 7,667", x: 560, t: tNormal, col: "#BFC3C9" },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="UNDERDOGS BEHIND AT 15 MINUTES" sub="HOW OFTEN THEY CAME BACK AND WON" o={head} cx={960} y={34} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, tBig - 10, 10) }}>
        {[0, 10, 20, 30].map((v) => (<g key={v}><line x1={440} x2={1500} y1={Z - v * S} y2={Z - v * S} stroke={v === 0 ? "#BFC3C9" : "rgba(255,255,255,0.1)"} strokeWidth={v === 0 ? 3 : 2} />
          <text x={420} y={Z - v * S + 9} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={26} fill={JX.mute}>{v}%</text></g>))}
      </svg>
      {cols.map((c) => {
        const g = io(f, c.t, 20), h = c.v * S * g;
        return (
          <div key={c.n} style={{ opacity: eo(f, c.t - 6, 8) }}>
            <div style={{ position: "absolute", left: c.x, top: Z - h, width: 300, height: h, background: c.col }} />
            <Big x={c.x} y={Z - h - 130} w={300} align="center" size={110} col={c.col === JX.gold ? JX.gold : JX.ink}>1 IN 5</Big>
            <Lbl x={c.x} y={Z + 16} w={300} align="center">{c.n}</Lbl>
            <Lbl x={c.x} y={Z + 56} w={300} align="center" col={JX.mute} size={26}>{c.c} ({c.v}%)</Lbl>
          </div>);
      })}
      <div style={{ position: "absolute", left: 1040, top: Z - 21.2 * S - 3, width: 340, height: 6, background: JX.ink, opacity: eo(f, tExp, 8) }} />
      <Lbl x={1390} y={Z - 21.2 * S - 20} w={360} o={eo(f, tExp, 8)} size={26}>SAME DEFICITS IN NORMAL GAMES: 566</Lbl>
      <Subs show={sub} ids={["U2"]} texts={CU2.texts} clock={CU2} />
    </AbsoluteFill>
  );
};

/* [D3n] surprise picks, regular season vs big games. Ref: Jxmy eatF7QHwga4 g09 dot plot (one row per group on one scale,
 *  the dot slides from a flat line to its value, a ring for the expectation). Ours: win rate of surprise picks (gold dot) and
 *  Elo's expectation (ring), two rows. Data: DRAFT92-DATA §9, 60 days: regular 49.9% vs 49.6%; big 45.4% vs 47.0%. */
const CD3 = voClock9(["D3n"]);
export const G92_D3_DUR = CD3.dur + 15;
export const SurpriseDots: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CD3);
  const X0 = 720, X1 = 1760, vx = (v: number) => X0 + ((v - 40) / 15) * (X1 - X0);
  const rows = [
    { n: "REGULAR SEASON", won: 49.9, elo: 49.6, t: w(0, "regular"), te: w(0, "expects") },
    { n: "PLAYOFFS AND INTERNATIONALS", won: 45.4, elo: 47.0, t: w(0, "playoffs"), te: w(0, "expected") },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="DO SURPRISE PICKS WIN MORE?" sub="WIN RATE OF SURPRISE PICKS VS WHAT ELO EXPECTED" o={eo(f, 0, 8)} cx={960} y={34} />
      <div style={{ position: "absolute", left: X0, top: 250, display: "flex", gap: 44, fontFamily: INTER, fontWeight: 800, fontSize: 28, alignItems: "center", color: JX.ink }}>
        <span style={{ display: "flex", alignItems: "center", gap: 12 }}><span style={{ width: 30, height: 30, borderRadius: "50%", background: JX.gold, display: "inline-block" }} />SURPRISE PICKS WON</span>
        <span style={{ display: "flex", alignItems: "center", gap: 12 }}><span style={{ width: 38, height: 38, borderRadius: "50%", border: "5px solid #E6E8EA", boxSizing: "border-box", display: "inline-block" }} />ELO EXPECTED</span>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[40, 45, 50, 55].map((v) => (<g key={v}><line x1={vx(v)} x2={vx(v)} y1={340} y2={880} stroke="rgba(255,255,255,0.12)" strokeWidth={2} />
          <text x={vx(v)} y={930} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={30} fill={JX.mute}>{v}%</text></g>))}
      </svg>
      {rows.map((r, i) => {
        const y = 480 + i * 260, slide = io(f, r.t + 8, 18), x = interpolate(slide, [0, 1], [X0, vx(r.won)]), ring = back(f, r.te, 10);
        return (
          <div key={r.n} style={{ opacity: eo(f, r.t, 8) }}>
            <div style={{ position: "absolute", left: X0, top: y - 2, width: X1 - X0, height: 4, background: "rgba(255,255,255,0.25)" }} />
            <Big x={40} y={y - 30} w={620} size={50} align="right">{r.n}</Big>
            <div style={{ position: "absolute", left: x - 26, top: y - 26, width: 52, height: 52, borderRadius: "50%", background: JX.gold }} />
            <Big x={x - 100} y={y - 110} w={200} size={52} align="center" col={JX.gold} o={eo(f, r.t + 20, 8)}>{r.won}%</Big>
            <div style={{ position: "absolute", left: vx(r.elo) - 42, top: y - 42, width: 84, height: 84, borderRadius: "50%", border: "7px solid #E6E8EA", boxSizing: "border-box", transform: `scale(${ring})` }} />
            <Lbl x={vx(r.elo) - 160} y={y + 50} w={320} align="center" o={eo(f, r.te, 8)} size={30}>ELO {r.elo}%</Lbl>
          </div>);
      })}
      <Subs show={sub} ids={["D3n"]} texts={CD3.texts} clock={CD3} />
    </AbsoluteFill>
  );
};

/* [H2] comfort vs rarely played, plain X/Y (ay G18/G19). Ref: MachineLoLing grouped bars by tier (chart-refs-2026-11-18/02,
 *  15:24-15:38: categories on x, value on y, one colour per series, legend top right) without error bars (ay draft 5 note 35).
 * Ours: x = COMFORT (HIS OWN TOP 3) and RARELY PLAYED, HIGH SPREAD; y = games won; two bars each, WON and ELO EXPECTED.
 * Data: DRAFT92-DATA §10, veterans (300+ stage games), late picks in big games: 992 vs 967; 401 vs 381. */
const CH2 = voClock9(["H2"]);
export const G92_H2_DUR = CH2.dur + 15;
export const ComfortXY: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CH2);
  const tDef = w(0, "three", 1), tVet = w(0, "three", 2), tC = w(0, "big"), tCe = w(0, "sixty"), tR = w(0, "rarely", 1), tRe = w(0, "eighty");
  const Z = 900, S = 0.55;
  const groups = [
    { n: ["COMFORT", "ONE OF HIS OWN TOP 3"], x: 420, won: 992, exp: 967, tw: tC, te: tCe },
    { n: ["RARELY PLAYED", "HIGH SPREAD, UNDER 5 GAMES"], x: 1080, won: 401, exp: 381, tw: tR, te: tRe },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="LATE PICKS IN BIG GAMES" sub="PLAYERS WITH 300+ GAMES ON STAGE · GAMES WON" o={eo(f, 0, 8)} cx={960} y={34} />
      <Lbl x={1380} y={200} w={480} o={eo(f, tDef, 8)} size={26} col={JX.mute}>COMFORT = ONE OF HIS OWN<br />3 MOST PLAYED CHAMPIONS</Lbl>
      <Lbl x={1380} y={290} w={480} o={eo(f, tVet, 8)} size={26} col={JX.mute}>ONLY PLAYERS WITH 300+<br />GAMES ON STAGE</Lbl>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, tC - 10, 10) }}>
        {[0, 250, 500, 750, 1000].map((v) => (<g key={v}><line x1={300} x2={1700} y1={Z - v * S} y2={Z - v * S} stroke={v === 0 ? "#BFC3C9" : "rgba(255,255,255,0.1)"} strokeWidth={v === 0 ? 3 : 2} />
          <text x={280} y={Z - v * S + 9} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={26} fill={JX.mute}>{v.toLocaleString("en-US")}</text></g>))}
      </svg>
      {groups.map((g) => {
        const a = io(f, g.tw, 18), b = io(f, g.te, 18);
        return (
          <div key={g.n[0]} style={{ opacity: eo(f, g.tw - 8, 8) }}>
            <div style={{ position: "absolute", left: g.x, top: Z - g.won * S * a, width: 200, height: g.won * S * a, background: JX.gold }} />
            <Big x={g.x} y={Z - g.won * S - 70} w={200} size={56} align="center" col={JX.gold} o={eo(f, g.tw + 10, 8)}>{g.won}</Big>
            <div style={{ position: "absolute", left: g.x + 220, top: Z - g.exp * S * b, width: 200, height: g.exp * S * b, border: "5px solid #E6E8EA", boxSizing: "border-box" }} />
            <Big x={g.x + 220} y={Z - g.exp * S - 70} w={200} size={56} align="center" o={eo(f, g.te + 10, 8)}>{g.exp}</Big>
            <Lbl x={g.x} y={Z + 14} w={200} align="center" size={24} col={JX.gold}>WON</Lbl>
            <Lbl x={g.x + 220} y={Z + 14} w={200} align="center" size={24} o={b}>ELO EXPECTED</Lbl>
            <Big x={g.x - 40} y={Z + 56} w={500} size={44} align="center">{g.n[0]}</Big>
            <Lbl x={g.x - 40} y={Z + 108} w={500} align="center" size={22} col={JX.mute}>{g.n[1]}</Lbl>
          </div>);
      })}
      <Subs show={sub} ids={["H2"]} texts={CH2.texts} clock={CH2} />
    </AbsoluteFill>
  );
};

/* [H3] examples both ways (ay G20). Ref: Jxmy Rlyp8PLqFS0 g06 photo card (player cut-out, name, the one fact, a result chip).
 * Ours: three cards land on their names: ON (Shen, 1 game before, MSI 2025 game 5, BLG won), Khan (first Lucian on stage,
 *  Worlds 2019 quarterfinal, SKT won), Kingen (Aatrox, his #2 champion, Worlds 2022 final game 4, DRX won).
 *  Data: DRAFT92-DATA §10 example table (to be checked on the VODs). */
const CH3 = voClock9(["H3"]);
export const G92_H3_DUR = CH3.dur + 15;
export const PickCards: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CH3);
  const cards = [
    { p: "khan", n: "KHAN", c: "Lucian", k: "RARELY PLAYED", fact: "FIRST TIME ON STAGE", ev: "WORLDS 2019 QUARTERFINAL", res: "SKT WON", t: w(0, "khan"), col: "#BFC3C9" },
    { p: "kingen", n: "KINGEN", c: "Aatrox", k: "COMFORT", fact: "HIS 2ND MOST PLAYED", ev: "WORLDS 2022 FINAL · GAME 4", res: "DRX WON", t: w(0, "kingen"), col: JX.gold },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="IT'S WORKED BOTH WAYS" sub="LATE PICKS IN BIG GAMES" o={eo(f, 0, 8)} cx={960} y={34} />
      {cards.map((c, i) => {
        const o = back(f, c.t, 12), x = 410 + i * 580;  // 9.5: ON card removed (that MSI game 5 was Ashe)
        return (
          <div key={c.n} style={{ position: "absolute", left: x, top: 220, width: 520, height: 720, background: "#1B1D21", border: `4px solid ${c.col}`, opacity: Math.min(1, o * 1.3), transform: `translateY(${(1 - o) * 40}px)` }}>
            <div style={{ position: "absolute", left: 0, top: 0, width: 520, padding: "12px 0", textAlign: "center", background: c.col, fontFamily: INTER, fontWeight: 800, fontSize: 28, letterSpacing: 2, color: JX.dark }}>{c.k}</div>
            <Img src={staticFile(`players/${c.p}.png`)} style={{ position: "absolute", left: 60, top: 70, width: 400, height: 400, objectFit: "contain" }} />
            <Img src={staticFile(`champions/${c.c}.png`)} style={{ position: "absolute", left: 380, top: 360, width: 120, height: 120, border: `4px solid ${c.col}` }} />
            <Big x={0} y={480} w={520} size={64} align="center">{c.n} · {c.c.toUpperCase()}</Big>
            <Lbl x={0} y={560} w={520} align="center" size={28} col={c.col === JX.gold ? JX.gold : JX.ink}>{c.fact}</Lbl>
            <Lbl x={0} y={604} w={520} align="center" size={26} col={JX.mute}>{c.ev}</Lbl>
            <Lbl x={0} y={652} w={520} align="center" size={30} col={JX.good}>{c.res}</Lbl>
          </div>);
      })}
      <Subs show={sub} ids={["H3"]} texts={CH3.texts} clock={CH3} />
    </AbsoluteFill>
  );
};

/* [M2] does Gen.G win more when Chovy is more selfish? (ay S3). Ref: Jxmy eatF7QHwga4 g09 dot plot (one row per measure, a
 *  zero line, dots placed on the value) without error bars. Ours: three measures, Chovy's effect (gold) and every mid's
 *  (grey), win-chance points per step more selfish, game state and Elo held; NO DIFFERENCE stamp on "barely".
 *  Data: DRAFT92-DATA §5 (Chovy −0.6 / +0.3 / +0.7; every mid +0.3 / +0.3 / 0.0). */
const CM2 = voClock9(["M2"]);
export const G92_M2_DUR = CM2.dur + 15;
export const SelfishTest: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CM2);
  const X0 = 760, X1 = 1720, vx = (v: number) => X0 + ((v + 5) / 10) * (X1 - X0);
  const rows = [
    { n: "BIGGER SHARE OF THE FARM", c: -0.6, a: 0.3, t: w(0, "farm") },
    { n: "BIGGER SHARE OF THE GOLD", c: 0.3, a: 0.3, t: w(0, "gold") },
    { n: "IN FEWER OF THE KILLS", c: 0.7, a: 0.0, t: w(0, "fewer") },
  ];
  const tBar = w(0, "barely"), tMid = w(0, "mid");
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="DOES GEN.G WIN MORE WHEN CHOVY IS SELFISH?" sub="GEN.G GAMES SINCE 2022 · WIN CHANCE, TEAM STRENGTH AND GAME STATE HELD" o={eo(f, 0, 8)} cx={960} y={34} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, rows[0].t - 10, 10) }}>
        {[-5, 0, 5].map((v) => (<g key={v}><line x1={vx(v)} x2={vx(v)} y1={300} y2={880} stroke={v === 0 ? "#BFC3C9" : "rgba(255,255,255,0.12)"} strokeWidth={v === 0 ? 3 : 2} />
          <text x={vx(v)} y={930} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={28} fill={JX.mute}>{v > 0 ? `+${v}` : v < 0 ? `−${-v}` : "0"}</text></g>))}
        <text x={vx(-5)} y={975} fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.mute}>◀ WINS LESS</text>
        <text x={vx(5)} y={975} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.mute}>WINS MORE ▶</text>
      </svg>
      {rows.map((r, i) => {
        const y = 400 + i * 190;
        return (
          <div key={r.n} style={{ opacity: eo(f, r.t, 8) }}>
            <Big x={40} y={y - 26} w={680} size={44} align="right">{r.n}</Big>
            <div style={{ position: "absolute", left: vx(r.c) - 24, top: y - 24, width: 48, height: 48, borderRadius: "50%", background: JX.gold }} />
            <div style={{ position: "absolute", left: vx(r.a) - 16, top: y + 34, width: 32, height: 32, borderRadius: "50%", background: "#8A9099", opacity: eo(f, tMid, 8) }} />
          </div>);
      })}
      <div style={{ position: "absolute", left: 1380, top: 210, display: "flex", gap: 30, fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.ink }}>
        <span style={{ display: "flex", alignItems: "center", gap: 10, opacity: eo(f, rows[0].t, 8) }}><span style={{ width: 26, height: 26, borderRadius: "50%", background: JX.gold, display: "inline-block" }} />CHOVY</span>
        <span style={{ display: "flex", alignItems: "center", gap: 10, opacity: eo(f, tMid, 8) }}><span style={{ width: 22, height: 22, borderRadius: "50%", background: "#8A9099", display: "inline-block" }} />EVERY MID</span>
      </div>
      <div style={{ position: "absolute", left: vx(0) - 230, top: 830, width: 460, textAlign: "center", padding: "8px 0", border: `4px solid ${JX.ink}`, background: "#1B1D21", fontFamily: OSW, fontWeight: 700, fontSize: 44, letterSpacing: 3, color: JX.ink, opacity: back(f, tBar, 10) }}>NO REAL DIFFERENCE</div>
      <Subs show={sub} ids={["M2"]} texts={CM2.texts} clock={CM2} />
    </AbsoluteFill>
  );
};

/* [m54n + 29b] down 0-2 as counts, then the 2-0 lead (ay G9/G10). Ref: Jxmy l38FEWdJnhg g04 big number count-up (a stacked
 *  number centred, heavy condensed caps, small words between, counting up on the voice). Ours: 742 TEAMS DOWN 0-2; MODEL
 *  EXPECTED 58 / CAME BACK 57; then 2-0 UP: CLOSED OUT 685 OF 742 (model about 684). Data: DRAFT92-DATA §6. */
const C02 = voClock9(["m54n", "29b"]);
export const G92_02_DUR = C02.dur + 15;
export const ZeroTwo: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C02);
  const t742 = w(0, "seven"), tExp = w(0, "fifty", 1), tDid = w(0, "fifty", 2), tFoot = w(1, "football"), t685 = w(1, "six"), tModel = w(1, "model");
  const count = (to: number, a: number, n = 24) => Math.round(to * io(f, a, n)).toLocaleString("en-US");
  if (f < tFoot) {
    return (
      <AbsoluteFill>
        <Concrete />
        <Big x={0} y={130} w={1920} align="center" size={90} o={eo(f, 0, 8)}>DOWN 0-2 IN A BEST OF FIVE</Big>
        <Big x={0} y={260} w={1920} align="center" size={260} o={eo(f, t742 - 4, 6)}>{count(742, t742)}</Big>
        <Lbl x={0} y={530} w={1920} align="center" size={40} col={JX.mute} o={eo(f, t742, 8)}>TEAMS IN PRO PLAY</Lbl>
        <div style={{ position: "absolute", left: 360, top: 640, width: 500, textAlign: "center", opacity: eo(f, tExp, 8) }}>
          <Lbl x={0} y={0} w={500} align="center" size={34} col={JX.mute}>THE MODEL EXPECTED</Lbl>
          <Big x={0} y={50} w={500} align="center" size={170}>{count(58, tExp, 16)}</Big>
          <Lbl x={0} y={230} w={500} align="center" size={34} col={JX.mute}>TO COME BACK</Lbl>
        </div>
        <div style={{ position: "absolute", left: 1060, top: 640, width: 500, textAlign: "center", opacity: eo(f, tDid, 8) }}>
          <Lbl x={0} y={0} w={500} align="center" size={34} col={JX.gold}>CAME BACK</Lbl>
          <Big x={0} y={50} w={500} align="center" size={170} col={JX.gold}>{count(57, tDid, 16)}</Big>
        </div>
        <Subs show={sub} ids={["m54n", "29b"]} texts={C02.texts} clock={C02} />
      </AbsoluteFill>);
  }
  return (
    <AbsoluteFill>
      <Concrete />
      <Big x={0} y={130} w={1920} align="center" size={90} o={eo(f, tFoot, 8)}>2-0 UP IN A BEST OF FIVE</Big>
      <Big x={0} y={300} w={1920} align="center" size={260} col={JX.gold} o={eo(f, t685 - 4, 6)}>{count(685, t685)}</Big>
      <Lbl x={0} y={570} w={1920} align="center" size={44} o={eo(f, t685, 8)}>OF 742 CLOSED IT OUT</Lbl>
      <Lbl x={0} y={680} w={1920} align="center" size={36} col={JX.mute} o={eo(f, tModel, 8)}>THE MODEL EXPECTED ABOUT 684</Lbl>
      <Subs show={sub} ids={["m54n", "29b"]} texts={C02.texts} clock={C02} />
    </AbsoluteFill>
  );
};

/* [m54n] 9.7 (ay N28: "don't talk about the model, just say how many teams clawed back from 0-2, 57, and the %"). Same
 *  big-number grammar as ZeroTwo (ref Jxmy l38FEWdJnhg g04 count-up); the MODEL EXPECTED block and the 2-0 half are gone
 *  (the 2-0 half went with ay N32). 57 / 742 = 7.7%, said "about eight percent". */
const C02B = voClock9(["m54n"]);
export const G92_02B_DUR = C02B.dur + 15;
export const ZeroTwo97: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C02B);
  const t742 = w(0, "seven"), tDid = w(0, "fifty"), tPct = w(0, "point"); // 9.8 (ay P17): exact 7.7%, no "about"
  const count = (to: number, a: number, n = 24) => Math.round(to * io(f, a, n)).toLocaleString("en-US");
  return (
    <AbsoluteFill>
      <Concrete />
      <Big x={0} y={130} w={1920} align="center" size={90} o={eo(f, 0, 8)}>DOWN 0-2 IN A BEST OF FIVE</Big>
      <Big x={0} y={260} w={1920} align="center" size={260} o={eo(f, t742 - 4, 6)}>{count(742, t742)}</Big>
      <Lbl x={0} y={530} w={1920} align="center" size={40} col={JX.mute} o={eo(f, t742, 8)}>TEAMS IN PRO PLAY</Lbl>
      <div style={{ position: "absolute", left: 460, top: 640, width: 500, textAlign: "center", opacity: eo(f, tDid, 8) }}>
        <Lbl x={0} y={0} w={500} align="center" size={34} col={JX.gold}>CAME BACK</Lbl>
        <Big x={0} y={50} w={500} align="center" size={170} col={JX.gold}>{count(57, tDid, 16)}</Big>
      </div>
      <div style={{ position: "absolute", left: 960, top: 640, width: 500, textAlign: "center", opacity: eo(f, tPct, 8) }}>
        <Lbl x={0} y={0} w={500} align="center" size={34} col={JX.mute}>OF ALL 742</Lbl>
        <Big x={0} y={50} w={500} align="center" size={170}>7.7%</Big>
      </div>
      <Subs show={sub} ids={["m54n"]} texts={C02B.texts} clock={C02B} />
    </AbsoluteFill>);
};

/* [38b] every Los Ratones game ever (ay G15 new segment). Ref: Jxmy l38FEWdJnhg g04 big number, then Rlyp8PLqFS0 g07 bars.
 * Ours: logo, 121 GAMES on "hundred", 56 BEHIND AT 15 on "fifty", then two bars WON FROM BEHIND 33 (gold) vs A NORMAL TEAM 16
 *  (grey) on "thirty"/"sixteen"; COMEBACK KINGS on "kings". Data: DRAFT92-DATA §8 (NLC 2025, EMEA Masters 2025, LEC 2026). */
const C38B = voClock9(["38b"]);
export const G92_38B_DUR = C38B.dur + 15;
export const RatonesEver: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C38B);
  const t121 = w(0, "hundred"), t56 = w(0, "fifty"), t33 = w(0, "thirty"), t16 = w(0, "sixteen"), tOther = w(0, "other"), tKings = w(0, "kings");
  const S = 24;
  return (
    <AbsoluteFill>
      <Concrete />
      <Img src={staticFile("logos/Los_Ratones.png")} style={{ position: "absolute", left: 120, top: 120, width: 220, height: 220, objectFit: "contain", opacity: eo(f, 0, 10) }} />
      <Big x={380} y={130} w={1300} size={80} o={eo(f, 0, 10)}>EVERY LOS RATONES GAME</Big>
      <Lbl x={384} y={230} w={1300} size={30} col={JX.mute} o={eo(f, 0, 10)}>NLC 2025 · EMEA MASTERS 2025 · LEC 2026</Lbl>
      <div style={{ position: "absolute", left: 384, top: 300, display: "flex", gap: 60 }}>
        <div style={{ opacity: eo(f, t121, 8) }}><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 90, color: JX.ink }}>121</span><span style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.mute }}> GAMES</span></div>
        <div style={{ opacity: eo(f, t56, 8) }}><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 90, color: JX.ink }}>56</span><span style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.mute }}> BEHIND AT 15</span></div>
      </div>
      {[{ n: "LOS RATONES WON", v: 33, t: t33, col: JX.gold }, { n: "A NORMAL TEAM WINS", v: 16, t: t16, col: "#8A9099" }].map((b, i) => {
        const g = io(f, b.t, 18), y = 520 + i * 170;
        return (
          <div key={b.n} style={{ opacity: eo(f, b.t - 4, 8) }}>
            <Big x={100} y={y + 20} w={560} size={44} align="right" col={i ? JX.ink : JX.gold}>{b.n}</Big>
            <div style={{ position: "absolute", left: 700, top: y, width: b.v * S * g, height: 110, background: b.col }} />
            <Big x={700 + b.v * S * g + 20} y={y + 6} w={200} size={100} col={i ? JX.ink : JX.gold}>{b.v}</Big>
          </div>);
      })}
      <Lbl x={700} y={870} w={1100} size={28} col={JX.mute} o={eo(f, tOther, 8)}>OTHER TEAMS THAT DOMINATED TIER 2: ABOUT HALF AS FAR ABOVE EXPECTED</Lbl>
      <div style={{ position: "absolute", left: 1320, top: 300, padding: "10px 26px", background: JX.gold, fontFamily: OSW, fontWeight: 700, fontSize: 64, letterSpacing: 3, color: JX.dark, opacity: back(f, tKings, 10), transform: `rotate(-3deg) scale(${0.8 + 0.2 * back(f, tKings, 10)})` }}>COMEBACK KINGS</div>
      <Subs show={sub} ids={["38b"]} texts={C38B.texts} clock={C38B} />
    </AbsoluteFill>
  );
};

/* [R4] each region at home (ay G8: flags in place of league marks, which the Riot rule keeps off screen). Ref: Jxmy
 *  4lbvnNVGd-I g05 diverging bars (zero line, green up, red down), same grammar as R3 so it reads as its follow-up.
 * Ours: per region two bars, HOME and AWAY, games won above Elo per 100; NA's home bar lit with 39 OF 96 / ELO 51.
 *  Data: DRAFT92-DATA §11: LCK +8.6 / +8.7; LPL +2.5 / +4.1; LEC −3.4 / −4.0; LCS −12.3 / −4.3. */
const CR4 = voClock9(["R4"]);
export const G92_R4_DUR = CR4.dur + 15;
export const RegionsHome: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CR4);
  const R = [
    { fl: "kr", n: "KOREA", h: 8.6, a: 8.7, t: w(0, "korea") },
    { fl: "cn", n: "CHINA", h: 2.5, a: 4.1, t: w(0, "china") },
    { fl: "eu", n: "EUROPE", h: -3.4, a: -4.0, t: w(0, "europe") },
    { fl: "us", n: "NORTH AMERICA", h: -12.3, a: -4.3, t: w(0, "north") },
  ];
  const Z = 620, S = 20, tNA = w(0, "thirty");
  return (
    <AbsoluteFill style={{ background: "#121716" }}>
      <BoxTitle t="DOES PLAYING AT HOME HELP?" sub="WORLDS AND MSI · GAMES WON ABOVE ELO, PER 100" o={eo(f, 0, 8)} cx={960} y={30} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[-12, -8, -4, 0, 4, 8].map((v) => (<g key={v}><line x1={170} x2={1820} y1={Z - v * S} y2={Z - v * S} stroke={v === 0 ? "rgba(255,255,255,0.45)" : "rgba(255,255,255,0.07)"} strokeWidth={2} />
          <text x={150} y={Z - v * S + 8} textAnchor="end" fontFamily={INTER} fontWeight={600} fontSize={24} fill="#8C8C8C">{v > 0 ? `+${v}` : v < 0 ? `−${-v}` : "0"}</text></g>))}
      </svg>
      {R.map((r, i) => {
        const x = 230 + i * 400, o = eo(f, r.t - 4, 8), g = io(f, r.t, 18);
        const bar = (v: number, dx: number, col: string, lab: string) => {
          const h = Math.abs(v) * S * g;
          return (<>
            <div style={{ position: "absolute", left: x + dx, top: v >= 0 ? Z - h : Z, width: 130, height: h, background: col }} />
            <Lbl x={x + dx - 20} y={v >= 0 ? Z - h - 46 : Z + h + 8} w={170} align="center" size={32} col={col === "#6B7178" ? JX.ink : col} o={g}>{v > 0 ? "+" : "−"}{Math.abs(v).toFixed(1)}</Lbl>
            <Lbl x={x + dx - 20} y={v >= 0 ? Z + 12 : Z - 40} w={170} align="center" size={22} col={JX.mute} o={g}>{lab}</Lbl>
          </>);
        };
        return (
          <div key={r.n} style={{ opacity: o }}>
            <Img src={staticFile(`flags/${r.fl}.svg`)} style={{ position: "absolute", left: x + 55, top: 170, width: 180, height: 135, border: "3px solid rgba(255,255,255,0.3)" }} />
            <Lbl x={x - 30} y={318} w={350} align="center" size={30}>{r.n}</Lbl>
            {bar(r.h, 0, r.h >= 0 ? "#2FB82F" : "#D6211F", "HOME")}
            {bar(r.a, 160, "#6B7178", "AWAY")}
          </div>);
      })}
      <div style={{ position: "absolute", left: 1150, top: 965, padding: "10px 22px", border: "3px solid #D6211F", background: "#1B1D21", fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.ink, opacity: eo(f, tNA, 8) }}>NA AT HOME: WON 39 OF 96 · ELO EXPECTED 51</div>
      <Subs show={sub} ids={["R4"]} texts={CR4.texts} clock={CR4} />
    </AbsoluteFill>
  );
};

/* [35-37] Los Ratones' LEC run, game by game (replaces the dots-on-a-line strip ay disliked, G15). Ref: Jxmy GPH4nK5sQ-8 g02
 *  player lineup (a row of faces that light or grey out as they are talked about) with E-F0qcmdWRA g08's greyout.
 * Ours: eleven opponent logos in game order; L on the first four on "four"; W/L on the next six on "five", G2 lit on "G2";
 *  on "behind" a BEHIND AT 15 chip under games 1-10 one by one; game 11 stays "?" (ay G12: keep Vitality for the end).
 * Data: d92_8_graph_lec_win_chance_at_15_dots.csv (results and behind at 15, LEC 2026 Versus). */
const CLR = voClock9(["35", "36", "37"]);
export const G92_LR_DUR = CLR.dur + 15;
const LR11: [string, number][] = [["Fnatic", 0], ["Karmine_Corp_Blue", 0], ["Karmine_Corp", 0], ["GIANTX", 0], ["Team_Heretics", 1], ["Shifters", 1], ["Movistar_KOI", 1], ["G2_Esports", 1], ["Natus_Vincere", 0], ["SK_Gaming", 1], ["Team_Vitality", 0]];
export const RatonesRun: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CLR);
  const tFour = w(0, "four"), tFive = w(1, "five"), tG2 = w(1, "g2"), tBehind = w(2, "behind"), tWins = w(2, "every");
  const TW = 150, GAP = 14, X0 = (1920 - (11 * TW + 10 * GAP)) / 2, Y = 380;
  return (
    <AbsoluteFill>
      <Concrete />
      <Img src={staticFile("logos/Los_Ratones.png")} style={{ position: "absolute", left: 120, top: 70, width: 150, height: 150, objectFit: "contain" }} />
      <Big x={300} y={92} w={1400} size={76}>LOS RATONES IN THE LEC</Big>
      <Lbl x={304} y={180} w={1200} size={28} col={JX.mute}>LEC 2026 VERSUS · EVERY GAME IN ORDER</Lbl>
      {LR11.map(([team, won], i) => {
        const x = X0 + i * (TW + GAP), last = i === 10;
        const tRes = i < 4 ? tFour + i * 3 : i < 10 ? tFive + (i - 4) * 3 : 99999;
        const r = eo(f, tRes, 8), isG2 = team === "G2_Esports" && f >= tG2;
        const b = eo(f, tBehind + i * 2, 6);
        const winLit = won && f >= tWins;
        return (
          <div key={i} style={{ position: "absolute", left: x, top: Y, width: TW, opacity: eo(f, i * 1.5, 8) }}>
            <div style={{ width: TW, height: TW, background: "#1B1D21", border: `4px solid ${isG2 || winLit ? JX.gold : "#3A3E45"}`, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center" }}>
              {last ? <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 90, color: JX.mute }}>?</span>
                : <Img src={staticFile(`logos/${team}.png`)} style={{ width: 104, height: 104, objectFit: "contain", filter: r > 0.5 && !won ? "grayscale(1) brightness(0.55)" : "none" }} />}
            </div>
            <div style={{ marginTop: 12, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 64, color: won ? JX.gold : "#8A9099", opacity: r }}>{won ? "W" : "L"}</div>
            {!last && <div style={{ marginTop: 14, padding: "6px 0", textAlign: "center", background: "#D6211F", fontFamily: INTER, fontWeight: 800, fontSize: 20, color: JX.ink, opacity: b }}>BEHIND AT 15</div>}
          </div>);
      })}
      <Lbl x={X0} y={Y + 360} w={1400} size={34} o={eo(f, tBehind + 22, 8)}>BEHIND IN GOLD AT 15 MINUTES IN 10 OF 11 GAMES, <span style={{ color: JX.gold, opacity: eo(f, tWins, 8) }}>INCLUDING ALL 5 WINS</span></Lbl>
      <Subs show={sub} ids={["35", "36", "37"]} texts={CLR.texts} clock={CLR} />
    </AbsoluteFill>
  );
};

/* [V0n] the verdict that closes the Chovy segment (ay 03:27-03:28): the 8d swarm again in its corrected state, Chovy's tag
 *  turns into his rank on "seventieth", and "NOT A CHOKER · NOT CLUTCH" lands under him on "choker" / "clutch".
 * Ref: same Jxmy GPH4nK5sQ-8 g06 number line as 8d (a callback to a graph already shown, as Jxmy returns to his opening chart
 *  for the verdict); Faker stays on screen dimmed so the scale is clear. Data: d92_2 csv, corrected values (Chovy 70th of 203). */
const CV = voClock9(["V0n"]);
export const G92_V0_DUR = CV.dur + 15;
export const Verdict: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(CV);
  const head = eo(f, 0, 10);
  const tRank = w(0, "seventieth"), tNot = w(0, "choker"), tNot2 = w(0, "clutch");
  const MIN = -8, MAX = 16, L = 160, R = 1760, AXY = 600;
  const X = (v: number) => L + ((v - MIN) / (MAX - MIN)) * (R - L);
  const bins: Record<string, number> = {};
  const dots = ROWS.map((r, i) => {
    const b = Math.round(r[2] * 2);
    const k = (bins[b] = (bins[b] ?? 0) + 1) - 1;
    const dy = (k % 2 === 0 ? -1 : 1) * Math.ceil(k / 2) * 14;
    return { r, i, x: X(b / 2), y: AXY + dy };
  });
  const ch = dots.find((d) => d.r[0] === "Chovy")!, fk = dots.find((d) => d.r[0] === "Faker")!;
  const rk = eo(f, tRank, 10), fy = 360;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="BEST OF FIVES WON ABOVE ELO" sub="ALL 203 PLAYERS · CORRECTED FOR ELO'S BIG FAVOURITES" o={head} cx={960} y={34} />
      <div style={{ position: "absolute", left: L, top: AXY + 160, width: R - L, height: 2, background: "rgba(255,255,255,0.35)", opacity: head }} />
      {[-5, 0, 5, 10, 15].map((t) => (
        <div key={t} style={{ position: "absolute", left: X(t) - 150, width: 300, top: AXY + 172, textAlign: "center", whiteSpace: "nowrap", fontFamily: INTER, fontWeight: 700, fontSize: 26, color: t === 0 ? JX.ink : JX.mute, opacity: head }}>{t > 0 ? `+${t}` : t < 0 ? `−${-t}` : "0 = AS EXPECTED"}</div>
      ))}
      <div style={{ position: "absolute", left: X(0) - 1, top: 420, width: 2, height: AXY + 160 - 420, background: "rgba(255,255,255,0.18)", opacity: head }} />
      {dots.map((d) => (d.r[0] === "Chovy" || d.r[0] === "Faker") ? null :
        <div key={d.i} style={{ position: "absolute", left: d.x - 6, top: d.y - 6, width: 12, height: 12, borderRadius: "50%", background: "rgba(167,173,181,0.55)", opacity: head }} />)}
      {/* Faker, dimmed, for scale */}
      <div style={{ opacity: head * 0.45 }}>
        <div style={{ position: "absolute", left: fk.x - 2, top: fy + 70, width: 4, height: fk.y - fy - 70, background: JX.red }} />
        <div style={{ position: "absolute", left: fk.x - 9, top: fk.y - 9, width: 18, height: 18, borderRadius: "50%", background: JX.red }} />
        <Face x={fk.x} y={fy} r={70} col={JX.red} src="faker.png" />
        <div style={{ position: "absolute", left: fk.x - 390, width: 300, top: fy - 58, textAlign: "right" }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: JX.ink }}>FAKER</div>
          <div style={{ fontFamily: INTER, fontWeight: 900, fontSize: 56, color: JX.ink, lineHeight: 1.05 }}>1ST</div>
        </div>
      </div>
      {/* Chovy */}
      <div style={{ opacity: head }}>
        <div style={{ position: "absolute", left: ch.x - 2, top: fy + 70, width: 4, height: ch.y - fy - 70, background: JX.gold }} />
        <div style={{ position: "absolute", left: ch.x - 9, top: ch.y - 9, width: 18, height: 18, borderRadius: "50%", background: JX.gold }} />
        <Face x={ch.x} y={fy} r={70} col={JX.gold} src="chovy.png" s={1 + 0.08 * rk} />
        <div style={{ position: "absolute", left: ch.x + 90, width: 420, top: fy - 58 }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 34, letterSpacing: 2, color: JX.ink }}>CHOVY</div>
          <div style={{ position: "relative", height: 60 }}>
            <div style={{ position: "absolute", fontFamily: INTER, fontWeight: 900, fontSize: 56, color: JX.gold, lineHeight: 1.05, opacity: 1 - rk }}>+1.9</div>
            <div style={{ position: "absolute", fontFamily: INTER, fontWeight: 900, fontSize: 56, color: JX.gold, lineHeight: 1.05, opacity: rk, whiteSpace: "nowrap" }}>70TH <span style={{ fontSize: 34, color: JX.ink }}>OF 203</span></div>
          </div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: AXY + 250, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 64, letterSpacing: 3 }}>
        <span style={{ color: JX.ink, opacity: eo(f, tNot, 8) }}>NOT A CHOKER</span>
        <span style={{ color: JX.mute, opacity: eo(f, tNot2, 8), margin: "0 28px" }}>·</span>
        <span style={{ color: JX.ink, opacity: eo(f, tNot2, 8) }}>NOT CLUTCH</span>
      </div>
      <Subs show={sub} ids={["V0n"]} texts={CV.texts} clock={CV} />
    </AbsoluteFill>
  );
};
