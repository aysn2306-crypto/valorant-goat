// 9 Dec 2026 (ay Y10, 8 Dec: "you used to say how many he's behind compared to the average mid"; ay picked the third column 9 Dec).
// REF: same as G92-2-chovy-vs-mid-c1 = E-F0qcmdWRA g08 unit chart (ref-sidebyside-9.8/2-vs-pro.jpg): 10x10 unit grids filled
// in waves, big count under each grid. Ours adds a third column, CHOVY IN THE FINAL: 4 big units (one per game of the
// Worlds 2026 final), from models-v3/c18_final_chovy_knight_by_game.csv: gold diff at 15 = +42, -785, -129, -1,209
// -> ahead in 1 of 4, lost his lane by 1,000+ in 1 of 4 (game 4). Lines: vo_p9.json "2n9".
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER } from "./jx";
import { Concrete, Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const safe = (c: ReturnType<typeof voClock9>) => (i: number, t: string, n = 1) => { try { return c.wa(i, t, n); } catch { return 99999; } };
const C = voClock9(["2n9"]);
export const G912_2N_DUR = C.dur + 15;
const CELL = 40, GAP = 6, TOP = 340;

export const ChovyThree: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = safe(C);
  const tGrid = w(0, "compared"), tAhead = w(0, "three"), tFin = w(0, "worlds"), tOne = w(0, "just"), tLost = w(0, "thousand");
  const head = eo(f, 0, 8);
  const Grid: React.FC<{ x: number; ahead: number; lost: number }> = ({ x, ahead, lost }) => {
    const cells = [];
    for (let i = 0; i < 100; i++) {
      const r = Math.floor(i / 10), c = i % 10;
      const app = eo(f, tGrid + r * 2 + c * 0.6, 6);
      const g = eo(f, tAhead + (i % 37) * 0.35, 6) * (i < ahead ? 1 : 0);
      const isLost = i >= 100 - lost;
      const red = eo(f, tAhead + 12 + (99 - i) * 1.5, 6) * (isLost ? 1 : 0);
      const bg = red > 0.01 ? JX.red : g > 0.5 ? JX.gold : "rgba(242,242,238,0.16)";
      cells.push(<div key={i} style={{ position: "absolute", left: x + c * (CELL + GAP), top: TOP + r * (CELL + GAP), width: CELL, height: CELL, borderRadius: 6, background: bg, opacity: app, transform: `scale(${0.7 + 0.3 * app})` }} />);
    }
    return <>{cells}</>;
  };
  // the final: 4 big units in a 2x2 block the same size as a 10x10 grid
  const BIG = (10 * (CELL + GAP) - GAP - 24) / 2;
  const fin = [{ v: "+42", ahead: true }, { v: "-785" }, { v: "-129" }, { v: "-1,209", lost: true }] as { v: string; ahead?: boolean; lost?: boolean }[];
  const Final: React.FC<{ x: number }> = ({ x }) => (
    <>
      {fin.map((g, i) => {
        const r = Math.floor(i / 2), c = i % 2;
        const app = eo(f, tFin + i * 3, 8);
        const gold = eo(f, tOne, 6) * (g.ahead ? 1 : 0);
        const red = eo(f, tLost, 6) * (g.lost ? 1 : 0);
        const bg = red > 0.5 ? JX.red : gold > 0.5 ? JX.gold : "rgba(242,242,238,0.16)";
        return (
          <div key={i} style={{ position: "absolute", left: x + c * (BIG + 24), top: TOP + r * (BIG + 24), width: BIG, height: BIG, borderRadius: 14, background: bg, opacity: app, transform: `scale(${0.8 + 0.2 * app})`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
            <span style={{ fontFamily: OSW, fontWeight: 600, fontSize: 30, color: bg === "rgba(242,242,238,0.16)" ? JX.mute : "#111", letterSpacing: 2 }}>GAME {i + 1}</span>
          </div>
        );
      })}
    </>
  );
  const Count: React.FC<{ x: number; v: string; t: number; col: string; lab: string; y: number }> = ({ x, v, t, col, lab, y }) => (
    <div style={{ position: "absolute", left: x, width: 470, top: y, display: "flex", alignItems: "baseline", gap: 14, opacity: eo(f, t + 6, 8) }}>
      <span style={{ fontFamily: INTER, fontWeight: 900, fontSize: 58, color: col }}>{v}</span>
      <span style={{ fontFamily: OSW, fontWeight: 500, fontSize: 26, color: JX.mute }}>{lab}</span>
    </div>
  );
  const X = [110, 730, 1350];
  const Head: React.FC<{ x: number; o: number; children: React.ReactNode }> = ({ x, o, children }) => (
    <div style={{ position: "absolute", left: x, top: 196, width: 460, height: 120, display: "flex", alignItems: "center", gap: 18, opacity: o }}>{children}</div>
  );
  const fo = eo(f, tFin, 8);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="AHEAD IN LANE AT 15 MINUTES" sub="LCK 2022 TO 2026, AND THE WORLDS 2026 FINAL" o={head} cx={960} y={34} />
      <Head x={X[0]} o={head}>
        <div style={{ width: 150, height: 100, overflow: "hidden", border: `3px solid ${JX.gold}` }}>
          <Img src={staticFile("cards/chovy_w24_desk.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "46% 30%" }} />
        </div>
        <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 46, color: JX.ink, letterSpacing: 2, lineHeight: 1 }}>CHOVY<br /><span style={{ fontSize: 26, color: JX.mute }}>EVERY 100 GAMES</span></span>
      </Head>
      <Head x={X[1]} o={head}>
        <div style={{ width: 100, height: 100, borderRadius: "50%", background: "#2A2C30", border: "3px solid rgba(255,255,255,0.3)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: OSW, fontWeight: 700, fontSize: 34, color: JX.mute }}>AVG</div>
        <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink, letterSpacing: 2, lineHeight: 1 }}>AVERAGE<br />LCK MID</span>
      </Head>
      <Head x={X[2]} o={fo}>
        <div style={{ width: 150, height: 100, overflow: "hidden", border: `3px solid ${JX.red}` }}>
          <Img src={staticFile("cards/chovy_final_clear.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 30%" }} />
        </div>
        <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink, letterSpacing: 2, lineHeight: 1 }}>CHOVY IN<br />THE FINAL</span>
      </Head>
      <Grid x={X[0]} ahead={73} lost={2} />
      <Grid x={X[1]} ahead={50} lost={8} />
      <Final x={X[2]} />
      <Count x={X[0]} v="73" t={tAhead} col={JX.gold} lab="AHEAD AT 15" y={820} />
      <Count x={X[1]} v="50" t={tAhead} col={JX.ink} lab="AHEAD AT 15" y={820} />
      <Count x={X[2]} v="1 OF 4" t={tOne} col={JX.gold} lab="AHEAD AT 15" y={820} />
      <Count x={X[0]} v="2" t={tAhead + 12} col={JX.red} lab="LANE LOST BY 1,000+" y={895} />
      <Count x={X[1]} v="8" t={tAhead + 12} col={JX.ink} lab="LANE LOST BY 1,000+" y={895} />
      <Count x={X[2]} v="1 OF 4" t={tLost} col={JX.red} lab="LANE LOST BY 1,000+" y={895} />
      <Subs show={sub} ids={["2n9"]} texts={C.texts} clock={C} />
    </AbsoluteFill>
  );
};
