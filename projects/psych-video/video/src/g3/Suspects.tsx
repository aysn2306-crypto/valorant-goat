// DRAFT-4 suspects graphs, Jxmy-style kit (jx.tsx).
//  8g-8h  Is choking a trait? Two scatters (normal games vs big series, one half of each career vs the other).
//         Ref: Jxmy GPH4nK5sQ-8 g10 (dots on a grid with faces), WyYOm44eQyI g10 small multiples side by side.
//         Data: analysis/suspects/trait.py + trait_points.csv (203 players, 20+ big series; alternate series split;
//         normal games r 0.89, big series r -0.13, 95% -0.27 to 0.02).
//  8j-8k  Do favourites freeze? Grouped pill pairs (Elo said vs favourite won). Ref: Jxmy eatF7QHwga4 g06 all-in-one
//         metrics (pill bars in groups, value in a circle on top). Data: analysis/suspects/pressure.json.
//  28b    Worlds 2022 final, Elo win chance before it: T1 68%, DRX 32% (analysis/chovy/series_faker.csv, T1 0.684).
//         Ref: Jxmy 3hZ6Su5PVnI g02 head-to-head (two sides facing, a sign between).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Concrete, Subs, TitleTag, clamp, easeOut, k, voClock } from "./lk";
import { Badge, Face, INTER, JX, OSW, Tiny } from "./jx";
import TP from "../data/trait_points.json";

const PTS = TP as { n: string; a: number; b: number; ra: number; rb: number }[];

/* ------------------------------------------------ 8g-8h ------------------------------------------------ */
const CG = voClock(["8g", "8h"]);
export const L8GH_DUR = CG.dur + 24;
type Pan = { x0: number; lo: number; hi: number; get: (p: typeof PTS[0]) => [number, number]; col: string; r: string; title: string; sub: string };
const PW = 620, PH = 520, PY = 270;
const fit = (xs: number[], ys: number[]) => {
  const mx = xs.reduce((a, b) => a + b) / xs.length, my = ys.reduce((a, b) => a + b) / ys.length;
  let sxy = 0, sxx = 0; xs.forEach((x, i) => { sxy += (x - mx) * (ys[i] - my); sxx += (x - mx) ** 2; });
  const m = sxy / sxx; return { m, c: my - m * mx };
};
const PAN: Pan[] = [
  { x0: 200, lo: -0.4, hi: 0.7, get: (p) => [p.ra, p.rb], col: JX.blue, r: "0.89", title: "NORMAL GAMES", sub: "HOW WELL HE PLAYED" },
  { x0: 1080, lo: -3, hi: 4, get: (p) => [p.a / 10, p.b / 10], col: JX.gold, r: "−0.13", title: "BIG SERIES", sub: "SERIES WON ABOVE ELO, PER 10" },
];
export const TraitScatter: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa, starts } = CG;
  const head = k(f, 0, 10);
  const dots = wa(0, "hundred");
  const lit = [k(f, wa(1, "normal")), k(f, wa(1, "big"))];
  const faces = k(f, wa(1, "nothing") + 10);
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="IS CHOKING A TRAIT?" sub="203 PLAYERS WITH 20+ BIG SERIES · EACH CAREER SPLIT INTO TWO HALVES" o={head} x={560} />
      {PAN.map((P, pi) => {
        const X = (v: number) => P.x0 + ((v - P.lo) / (P.hi - P.lo)) * PW;
        const Y = (v: number) => PY + PH - ((v - P.lo) / (P.hi - P.lo)) * PH;
        const xy = PTS.map(P.get);
        const L = fit(xy.map((q) => q[0]), xy.map((q) => q[1]));
        const other = 1 - lit[pi] * 0;
        const ticks = pi === 0 ? [-0.4, -0.2, 0, 0.2, 0.4, 0.6] : [-3, -2, -1, 0, 1, 2, 3, 4];
        const o = k(f, pi === 0 ? wa(0, "if") : wa(0, "if") + 10, 10);
        const dim = pi === 0 ? 1 - 0.5 * lit[1] : 1;
        return (
          <div key={pi} style={{ opacity: o * dim }}>
            <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
              <rect x={P.x0} y={PY} width={PW} height={PH} fill="rgba(255,255,255,0.03)" />
              {ticks.map((t) => (
                <g key={t}>
                  <line x1={X(t)} x2={X(t)} y1={PY} y2={PY + PH} stroke="#fff" strokeOpacity={t === 0 ? 0.3 : 0.06} strokeWidth={2} />
                  <line x1={P.x0} x2={P.x0 + PW} y1={Y(t)} y2={Y(t)} stroke="#fff" strokeOpacity={t === 0 ? 0.3 : 0.06} strokeWidth={2} />
                  <text x={X(t)} y={PY + PH + 28} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={17} fill={JX.mute}>{t > 0 ? `+${t}` : `${t}`.replace("-", "−")}</text>
                  <text x={P.x0 - 12} y={Y(t) + 6} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={17} fill={JX.mute}>{t > 0 ? `+${t}` : `${t}`.replace("-", "−")}</text>
                </g>))}
              {xy.map(([a, b], i) => {
                const t = interpolate(f, [dots + i * 0.25, dots + i * 0.25 + 8], [0, 1], clamp);
                return <circle key={i} cx={X(a)} cy={Y(b)} r={7.5 * t} fill={P.col} fillOpacity={0.75} stroke="#0d0e10" strokeWidth={1.5} />;
              })}
              {lit[pi] > 0 && (() => {
                const t = interpolate(f, [pi === 0 ? wa(1, "normal") : wa(1, "big"), (pi === 0 ? wa(1, "normal") : wa(1, "big")) + 20], [0, 1], { ...clamp, easing: easeOut });
                const a0 = pi === 0 ? -0.33 : P.lo, a1 = pi === 0 ? 0.62 : P.hi; const x1 = a0, x2 = a0 + (a1 - a0) * t;
                return <line x1={X(x1)} y1={Y(L.m * x1 + L.c)} x2={X(x2)} y2={Y(L.m * x2 + L.c)} stroke={pi === 0 ? JX.good : JX.red} strokeWidth={6} strokeLinecap="round" />;
              })()}
            </svg>
            <div style={{ position: "absolute", left: P.x0, width: PW, top: PY - 62, textAlign: "center" }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 36, color: JX.ink, lineHeight: 1 }}><span style={{ color: P.col }}>●</span> {P.title}</div>
              <Tiny col={JX.mute} size={15}>{P.sub}: ONE HALF (ACROSS) VS THE OTHER (UP)</Tiny>
            </div>
            <div style={{ position: "absolute", left: P.x0, width: PW, top: PY + PH + 44, display: "flex", justifyContent: "center", alignItems: "center", gap: 18, opacity: lit[pi] }}>
              <Tiny col={JX.mute} size={18}>CORRELATION</Tiny>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 72, lineHeight: 1, color: pi === 0 ? JX.good : JX.red }}>{P.r}</div>
            </div>
          </div>
        );
      })}
      {/* two names in the big-series cloud */}
      {[{ n: "Chovy", src: "chovy.png", col: JX.gold }, { n: "Faker", src: "faker.png", col: JX.red }].map((p, i) => {
        const P = PAN[1], q = PTS.find((x) => x.n === p.n)!;
        const X = P.x0 + ((q.a / 10 - P.lo) / (P.hi - P.lo)) * PW, Y = PY + PH - ((q.b / 10 - P.lo) / (P.hi - P.lo)) * PH;
        return (
          <React.Fragment key={i}>
            <Face x={X} y={Y} r={30} col={p.col} src={p.src} s={faces} />
            <div style={{ position: "absolute", left: X + 38, top: Y - 12, opacity: faces, background: "rgba(13,14,16,0.85)", padding: "2px 8px", borderRadius: 6 }}><Tiny size={16}>{p.n}</Tiny></div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["8g", "8h"]} texts={CG.texts} clock={CG} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ 8j-8k ------------------------------------------------ */
const CJ = voClock(["8j", "8k"]);
export const L8JK_DUR = CJ.dur + 24;
const GRP = [
  { name: "REGULAR SEASON", n: "19,066 GAMES", elo: 65.0, won: 64.4, ci: [-1.2, 0.1] },
  { name: "FINALS", n: "731 GAMES", elo: 59.8, won: 59.5, ci: [-4.0, 3.3] },
  { name: "GAME 5 DECIDERS", n: "382 GAMES", elo: 56.8, won: 55.2, ci: [-6.7, 3.2] },
];
const BZ = 880, BPP = 8.6, GX0 = [330, 820, 1310], PBW = 130;
export const PressureBars: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CJ;
  const head = k(f, 0, 10);
  const cue = [
    { elo: wa(0, "favourites"), won: wa(0, "favourites") + 10 },
    { elo: wa(0, "seven"), won: wa(0, "fifty") },
    { elo: wa(1, "even"), won: wa(1, "even") + 12 },
  ];
  const ci = k(f, wa(1, "couple"), 12);
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="DO FAVOURITES FREEZE IN BIG GAMES?" sub="HOW OFTEN THE FAVOURITE WON VS WHAT ELO SAID BEFORE THE GAME · 2014-2026" o={head} x={470} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[0, 10, 20, 30, 40, 50, 60, 70].map((v) => (
          <g key={v} opacity={head}>
            <line x1={250} x2={1720} y1={BZ - v * BPP} y2={BZ - v * BPP} stroke="#fff" strokeOpacity={v === 0 ? 0.5 : 0.06} strokeWidth={2} />
            <text x={230} y={BZ - v * BPP + 7} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={18} fill={JX.mute}>{v}%</text>
          </g>))}
      </svg>
      <div style={{ position: "absolute", left: 1500, top: 205, display: "flex", gap: 26, opacity: head }}>
        <Tiny col={JX.grey} size={17}>● ELO SAID</Tiny><Tiny col={JX.blue} size={17}>● FAVOURITE WON</Tiny>
      </div>
      {GRP.map((g, i) => {
        const ge = interpolate(f, [cue[i].elo, cue[i].elo + 18], [0, 1], { ...clamp, easing: easeOut });
        const gw = interpolate(f, [cue[i].won, cue[i].won + 18], [0, 1], { ...clamp, easing: easeOut });
        const bars = [{ v: g.elo, t: ge, col: JX.grey, x: GX0[i] }, { v: g.won, t: gw, col: JX.blue, x: GX0[i] + PBW + 24 }];
        const lo = g.elo + g.ci[0], hi = g.elo + g.ci[1];
        const wx = GX0[i] + PBW + 24 + PBW / 2;
        return (
          <React.Fragment key={i}>
            <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: ci * gw }}>
              <line x1={wx} x2={wx} y1={BZ - hi * BPP} y2={BZ - lo * BPP} stroke={JX.ink} strokeWidth={4} />
              <line x1={wx - 22} x2={wx + 22} y1={BZ - hi * BPP} y2={BZ - hi * BPP} stroke={JX.ink} strokeWidth={4} />
              <line x1={wx - 22} x2={wx + 22} y1={BZ - lo * BPP} y2={BZ - lo * BPP} stroke={JX.ink} strokeWidth={4} />
              <line x1={GX0[i] - 10} x2={GX0[i] + 2 * PBW + 34} y1={BZ - g.elo * BPP} y2={BZ - g.elo * BPP} stroke={JX.grey} strokeWidth={3} strokeDasharray="10 8" />
            </svg>
            {bars.map((b, j) => {
              const h = b.v * BPP * b.t;
              return (
                <React.Fragment key={j}>
                  <div style={{ position: "absolute", left: b.x, top: BZ - h, width: PBW, height: h, borderRadius: `${PBW / 2}px ${PBW / 2}px 0 0`, background: `linear-gradient(180deg, ${b.col}, ${b.col}c8 40%, ${b.col}30 100%)` }} />
                  <Badge x={b.x + PBW / 2} y={BZ - h + PBW / 2} r={PBW / 2 - 8} col={b.col} text={b.v.toFixed(1)} s={k(f, (j ? cue[i].won : cue[i].elo) + 12, 8)} size={36} />
                </React.Fragment>
              );
            })}
            <div style={{ position: "absolute", left: GX0[i] - 40, width: 2 * PBW + 104, top: BZ + 14, textAlign: "center", opacity: k(f, cue[i].elo, 8) }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 34, color: JX.ink, lineHeight: 1.1 }}>{g.name}</div>
              <Tiny col={JX.mute} size={15}>{g.n}</Tiny>
            </div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["8j", "8k"]} texts={CJ.texts} clock={CJ} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ 28b ------------------------------------------------ */
const CD = voClock(["28b"]);
export const L28B_DUR = CD.dur + 24;
export const DrxOdds: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CD;
  const head = k(f, 0, 10);
  const fill = interpolate(f, [wa(0, "drx"), wa(0, "drx") + 24], [0, 1], { ...clamp, easing: easeOut });
  const tag = k(f, wa(0, "one"), 10);
  const t1 = 68.4, X0 = 260, W = 1400, Y = 640;
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="WORLDS 2022 FINAL" sub="EACH TEAM'S ELO WIN CHANCE BEFORE THE SERIES" o={head} x={710} />
      <Face x={460} y={420} r={130} col={JX.red} src="faker.png" s={head} />
      <Face x={1460} y={420} r={130} col={JX.blue} src="deft.png" s={head} />
      <div style={{ position: "absolute", left: 610, top: 330, opacity: head }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink, lineHeight: 1 }}>T1</div>
        <Tiny col={JX.mute} size={17}>THE FAVOURITE</Tiny>
      </div>
      <div style={{ position: "absolute", right: 1920 - 1310, top: 330, textAlign: "right", opacity: head }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink, lineHeight: 1 }}>DRX</div>
        <Tiny col={JX.mute} size={17}>THE 4TH SEED</Tiny>
      </div>
      <div style={{ position: "absolute", left: X0, top: Y, width: W, height: 110, borderRadius: 55, background: "rgba(255,255,255,0.06)", overflow: "hidden" }}>
        <div style={{ position: "absolute", left: 0, top: 0, height: 110, width: W * (t1 / 100) * fill, background: `linear-gradient(90deg, ${JX.red}50, ${JX.red})` }} />
        <div style={{ position: "absolute", right: 0, top: 0, height: 110, width: W * (1 - t1 / 100) * fill, background: `linear-gradient(270deg, ${JX.blue}50, ${JX.blue})` }} />
      </div>
      <div style={{ position: "absolute", left: X0 + 40, top: Y + 8, fontFamily: OSW, fontWeight: 700, fontSize: 84, lineHeight: 1.1, color: JX.ink, opacity: k(f, wa(0, "drx") + 18, 8) }}>68%</div>
      <div style={{ position: "absolute", right: 1920 - X0 - W + 40, top: Y + 8, fontFamily: OSW, fontWeight: 700, fontSize: 84, lineHeight: 1.1, color: JX.ink, opacity: k(f, wa(0, "drx") + 18, 8) }}>32%</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: Y + 150, textAlign: "center", opacity: tag, transform: `scale(${0.9 + 0.1 * tag})` }}>
        <span style={{ display: "inline-block", background: JX.gold, color: JX.dark, fontFamily: OSW, fontWeight: 700, fontSize: 52, letterSpacing: 2, padding: "6px 34px", borderRadius: 40 }}>DRX: ABOUT 1 IN 3</span>
      </div>
      <Subs show={sub} ids={["28b"]} texts={CD.texts} clock={CD} />
    </AbsoluteFill>
  );
};
