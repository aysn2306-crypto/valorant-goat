// 9 Dec 2026 [CL1] Leverage Index + Clutch with shrinkage (ay approved Y12; models-v3/c35-leverage-clutch, contested version:
// 84 players with 20+ Worlds/MSI knockout games, clutch in win-chance points per game, raw then shrunk toward 0).
// REF: Jxmy GPH4nK5sQ-8 g06 dot plot (hollow white rings stacked on a number line), as G92-8d-all-players-c7
// (ref-sidebyside-9.9/8d-vs-pro.jpg); the raw-to-corrected slide is the same move as 8d's Elo correction.
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { JX, INTER } from "./jx";
import { Concrete, Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";
import DATA from "../data/c35_clutch.json";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const safe = (c: ReturnType<typeof voClock9>) => (i: number, t: string, n = 1) => { try { return c.wa(i, t, n); } catch { return 99999; } };
const C0 = voClock9(["CL1"]);
export const G912_CL1_DUR = C0.dur + 15;
const C10 = voClock9(["CL1n"]);
export const G10_CL1_DUR = C10.dur + 15;
type Row = [string, number, number];
const ROWS = DATA as Row[];

export const ClutchShrink10: React.FC<{ sub?: boolean }> = ({ sub = true }) => <ClutchShrink sub={sub} v10 />;
export const ClutchShrink: React.FC<{ sub?: boolean; v10?: boolean }> = ({ sub = true, v10 = false }) => {
  const f = useCurrentFrame();
  const C = v10 ? C10 : C0; const ID = v10 ? "CL1n" : "CL1";
  const w = safe(C);
  const head = eo(f, 0, 8);
  const tDots = Math.min(w(0, "baseball"), 30), tLuck = w(0, "luck"), tGone = w(0, "disappear");
  const m = io(f, tLuck, 30);
  const MIN = -0.5, MAX = 0.5, L = 200, R = 1720, AXY = 620;
  const X = (v: number) => L + ((Math.max(MIN, Math.min(MAX, v)) - MIN) / (MAX - MIN)) * (R - L);
  // beeswarm on a 16 px grid, laid out once for the raw values and once for the shrunk ones; dots glide between the two
  // (a per-frame layout reshuffled the cells and made a jump frame)
  const pack = (pick: (r: Row) => number) => {
    const used = new Set<string>(); const pos: { x: number; y: number }[] = [];
    const order = ROWS.map((r, i) => ({ i, v: pick(r) })).sort((p, q) => Math.abs(p.v) - Math.abs(q.v));
    for (const o of order) {
      const c0 = Math.round(X(o.v) / 16); let done = false;
      for (let dc = 0; dc < 60 && !done; dc++) for (const c of dc === 0 ? [c0] : [c0 + dc, c0 - dc]) {
        if (done) break;
        for (let k = 0; k <= 14; k++) {
          const row = (k % 2 === 0 ? -1 : 1) * Math.ceil(k / 2);
          const key = c + ":" + row;
          if (!used.has(key)) { used.add(key); pos[o.i] = { x: c * 16, y: AXY + row * 16 }; done = true; break; }
        }
      }
    }
    return pos;
  };
  const P0 = pack((r) => r[1]), P1 = pack((r) => r[2]);
  const dots = ROWS.map((_, i) => ({ i, x: P0[i].x + (P1[i].x - P0[i].x) * m, y: P0[i].y + (P1[i].y - P0[i].y) * m }));
  const ticks = [-0.4, -0.2, 0, 0.2, 0.4];
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="CLUTCH BY LEVERAGE INDEX" sub="84 PLAYERS, 20+ WORLDS AND MSI KNOCKOUT GAMES" o={head} cx={960} y={34} />
      <div style={{ position: "absolute", left: L, top: AXY + 160, width: R - L, height: 2, background: "rgba(255,255,255,0.35)", opacity: head }} />
      {ticks.map((t) => (
        <div key={t} style={{ position: "absolute", left: X(t) - 150, width: 300, top: AXY + 172, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 26, color: t === 0 ? JX.ink : JX.mute, opacity: head }}>{t === 0 ? "0" : `${t > 0 ? "+" : "−"}${Math.abs(t).toFixed(1)}`}</div>
      ))}
      <div style={{ position: "absolute", left: L, width: R - L, top: AXY + 214, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 24, letterSpacing: 1, color: JX.mute, opacity: head }}>WIN CHANCE ADDED WHEN IT MATTERS MOST, PER GAME (POINTS)</div>
      <div style={{ position: "absolute", left: X(0) - 1, top: 320, width: 2, height: AXY + 160 - 320, background: "rgba(255,255,255,0.18)", opacity: head }} />
      {dots.map((d) => (
        <div key={d.i} style={{ position: "absolute", left: d.x - 7, top: d.y - 7, width: 14, height: 14, borderRadius: "50%", border: "2.5px solid rgba(240,240,236,0.9)", boxSizing: "border-box", opacity: eo(f, tDots + (d.i % 40) * 0.5, 8) }} />
      ))}
      <div style={{ position: "absolute", left: 610, width: 700, textAlign: "center", top: 250, fontFamily: INTER, fontWeight: 800, fontSize: 28, letterSpacing: 1, color: JX.ink, background: "rgba(255,255,255,0.08)", padding: "8px 18px", opacity: eo(f, tLuck, 10) }}>AFTER TAKING OUT LUCK</div>
      <div style={{ position: "absolute", left: X(-0.075), width: X(0.075) - X(-0.075), top: AXY - 140, height: 280, border: `3px solid ${JX.gold}`, borderRadius: 16, opacity: eo(f, tGone, 10) }} />
      {v10 && <div style={{ position: "absolute", left: 0, width: 1920, top: AXY + 290, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 30, letterSpacing: 1, color: JX.ink, opacity: eo(f, w(0, "tennis"), 10) }}>TENNIS, 12 YEARS OF US OPEN POINTS: SOME PLAYERS DO PLAY THE BIG POINTS BETTER</div>}
      <Subs show={sub} ids={[ID]} texts={C.texts} clock={C} />
    </AbsoluteFill>
  );
};
