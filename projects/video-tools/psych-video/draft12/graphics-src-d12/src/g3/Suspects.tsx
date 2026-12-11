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
import { Concrete, Subs, TitleTag, clamp, easeOut, k, voClock, voClock7, voClock8 } from "./lk";
import { Badge, Face, INTER, JX, OSW, Tiny } from "./jx";
import TP from "../data/trait_points.json";

const PTS = TP as { n: string; a: number; b: number; ra: number; rb: number }[];

/* ------------------------------------------------ 8gh ------------------------------------------------ */
// Draft 6 (ay n13: the two side-by-side scatters weren't understood). ONE scatter at a time, filling the frame
// (Jxmy GPH4nK5sQ-8 g10 / Rlyp8PLqFS0 g04: one grid, faces on the named dots). First normal games: each dot a player,
// across = first half of his career, up = second half; Faker, Chovy and knight named; the dots sit on a line. On "big"
// the same dots move to their big-series places (one graph changing, never two on screen) and the line goes.
// Data: analysis/suspects/trait_points_merged.csv (202 players; knight's two Leaguepedia spellings merged 2 Dec).
const CG = voClock(["8gh"]);
export const L8GH_DUR = CG.dur + 24;
const SX0 = 560, SY0 = 210, SW = 800, SH = 700;
const NAMED = [{ n: "Faker", src: "faker.png", col: JX.red }, { n: "Chovy", src: "chovy.png", col: JX.gold }, { n: "Knight", src: "knight.png", col: JX.blue }];
export const TraitScatter: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CG;
  const head = k(f, 0, 10);
  const grid = k(f, wa(0, "split"), 12);
  const dotsAt = wa(0, "normal");
  const line = interpolate(f, [wa(0, "sits"), wa(0, "sits") + 20], [0, 1], { ...clamp, easing: easeOut });
  const bigAt = wa(0, "big", 2);
  const m = interpolate(f, [bigAt, bigAt + 24], [0, 1], { ...clamp, easing: easeOut });
  const faces = k(f, dotsAt + 12, 10);
  // normal: player level (vs role average), -0.4..0.7; big: series won above Elo per 10, -3..4 (a/10)
  const nx = (v: number) => (v + 0.4) / 1.1, bx = (v: number) => (v / 10 + 3) / 7;
  const PX = (u: number) => SX0 + Math.max(0, Math.min(1, u)) * SW, PY = (u: number) => SY0 + SH - Math.max(0, Math.min(1, u)) * SH;
  const pos = (p: typeof PTS[0]) => [PX(nx(p.ra) * (1 - m) + bx(p.a) * m), PY(nx(p.rb) * (1 - m) + bx(p.b) * m)];
  const lineO = line * (1 - m);
  const title = m < 0.5 ? "NORMAL GAMES" : "BIG SERIES";
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title={title} sub="EVERY PRO WITH 20+ BIG SERIES · ONE DOT EACH" o={head} x={SX0 + SW / 2 - 330} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: grid }}>
        <rect x={SX0} y={SY0} width={SW} height={SH} fill="rgba(255,255,255,0.03)" />
        {[0.25, 0.5, 0.75].map((t) => (
          <g key={t}>
            <line x1={SX0 + t * SW} x2={SX0 + t * SW} y1={SY0} y2={SY0 + SH} stroke="#fff" strokeOpacity={0.06} strokeWidth={2} />
            <line x1={SX0} x2={SX0 + SW} y1={SY0 + t * SH} y2={SY0 + t * SH} stroke="#fff" strokeOpacity={0.06} strokeWidth={2} />
          </g>))}
        <line x1={SX0} x2={SX0 + SW} y1={SY0 + SH} y2={SY0 + SH} stroke="#fff" strokeOpacity={0.5} strokeWidth={3} />
        <line x1={SX0} x2={SX0} y1={SY0} y2={SY0 + SH} stroke="#fff" strokeOpacity={0.5} strokeWidth={3} />
        {PTS.map((p, i) => {
          const t = interpolate(f, [dotsAt + i * 0.12, dotsAt + i * 0.12 + 8], [0, 1], clamp);
          const [x, y] = pos(p);
          return NAMED.some((q) => q.n === p.n) ? null : <circle key={i} cx={x} cy={y} r={9 * t} fill={m < 0.5 ? JX.blue : JX.purple} fillOpacity={0.7} stroke="#0d0e10" strokeWidth={1.5} />;
        })}
        {lineO > 0 && <line x1={PX(0.05)} y1={PY(0.05)} x2={PX(0.05 + 0.9 * line)} y2={PY(0.05 + 0.9 * line)} stroke={JX.good} strokeOpacity={lineO} strokeWidth={7} strokeLinecap="round" />}
      </svg>
      {/* axis words: plain, no numbers */}
      <div style={{ position: "absolute", left: SX0, width: SW, top: SY0 + SH + 18, textAlign: "center", opacity: grid }}>
        <Tiny col={JX.ink} size={22}>FIRST HALF OF HIS CAREER →</Tiny>
      </div>
      <div style={{ position: "absolute", left: SX0 - 60 - SH / 2, top: SY0 + SH / 2 - 14, width: SH, textAlign: "center", transform: "rotate(-90deg)", opacity: grid }}>
        <Tiny col={JX.ink} size={22}>SECOND HALF OF HIS CAREER →</Tiny>
      </div>
      <div style={{ position: "absolute", left: SX0 + SW + 30, top: SY0 + 10, opacity: grid }}><Tiny col={JX.good} size={20}>GOOD IN BOTH ↗</Tiny></div>
      <div style={{ position: "absolute", left: SX0 + SW + 30, top: SY0 + SH - 34, opacity: grid }}><Tiny col={JX.mute} size={20}>↙ BAD IN BOTH</Tiny></div>
      {NAMED.map((q, i) => {
        const p = PTS.find((x) => x.n === q.n)!;
        const [x, y] = pos(p);
        return (
          <React.Fragment key={i}>
            <Face x={x} y={y} r={34} col={q.col} src={q.src} s={faces} />
            <div style={{ position: "absolute", left: x + 42, top: y - 14, opacity: faces, background: "rgba(13,14,16,0.85)", padding: "2px 10px", borderRadius: 6 }}><Tiny size={20}>{q.n.toUpperCase()}</Tiny></div>
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["8gh"]} texts={CG.texts} clock={CG} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ 8j-8k ------------------------------------------------ */
// Draft 8 (ay 2 Dec 08:05, R1/R2): the draft 6 graph restored. [8k] is longer now; its new words ("in big games the gaps
// get bigger") get the +49 / -44 beat so the screen matches the line (R4). Nothing else changed.
// Council 8.1 fix 2: the big-game values are +55 / -52 (MODELS-3 A5, c4b). Draft 8 uses GapsD8 below for [8k].
const CJ = voClock7(["8j", "8k"]);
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
    { elo: wa(0, "fifty"), won: wa(0, "fifty") + 10 },
    { elo: wa(1, "even"), won: wa(1, "even") + 12 },
  ];
  const ci = k(f, wa(1, "couple"), 12);
  const gapIn = k(f, wa(1, "gaps"), 14), out = 1 - gapIn;
  const favT = k(f, wa(1, "favourite"), 20), dogT = k(f, wa(1, "underdog"), 20);
  return (
    <AbsoluteFill>
      <Concrete />
      <AbsoluteFill style={{ opacity: out }}>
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
      </AbsoluteFill>
      {gapIn > 0 && (
        <AbsoluteFill style={{ opacity: gapIn }}>
          <TitleTag title="IN BIG GAMES, THE GAPS GET BIGGER" sub="LANE GOLD AT 15 MINUTES, COMPARED WITH THEIR NORMAL GAMES" o={1} x={470} />
          <div style={{ position: "absolute", left: 560, width: 800, top: 600, height: 3, background: "rgba(255,255,255,0.55)" }} />
          {[{ t: "FAVOURITE'S LANERS", v: 55, x: 700, g: favT, col: JX.blue }, { t: "UNDERDOG'S LANERS", v: -52, x: 1090, g: dogT, col: JX.grey }].map((b) => {
            const h = Math.abs(b.v) * 5 * b.g, up = b.v > 0;
            return (
              <React.Fragment key={b.t}>
                <div style={{ position: "absolute", left: b.x, width: PBW, top: up ? 600 - h : 603, height: h, borderRadius: up ? `${PBW / 2}px ${PBW / 2}px 0 0` : `0 0 ${PBW / 2}px ${PBW / 2}px`,
                  background: `linear-gradient(${up ? 180 : 0}deg, ${b.col}, ${b.col}c8 40%, ${b.col}30 100%)` }} />
                <div style={{ position: "absolute", left: b.x - 60, width: PBW + 120, textAlign: "center", top: up ? 600 - h - 90 : 603 + h + 10, opacity: b.g, fontFamily: OSW, fontWeight: 700, fontSize: 72, color: JX.ink }}>{up ? "+" : "−"}{Math.abs(Math.round(b.v * b.g))}</div>
                <div style={{ position: "absolute", left: b.x - 80, width: PBW + 160, textAlign: "center", top: up ? 620 : 550, opacity: b.g, fontFamily: OSW, fontWeight: 700, fontSize: 30, color: JX.ink }}>{b.t}</div>
              </React.Fragment>
            );
          })}
        </AbsoluteFill>
      )}
      <Subs show={sub} ids={["8j", "8k"]} texts={CJ.texts} clock={CJ} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ 8k (draft 8 voice) ------------------------------------------------
 * Council 8.1 fix 2 (2 Dec): the voice says "about fifty five gold instead of twenty three", so the gap panel above now
 * shows normal then big for each side. Same design as the [8k] panel (zero line, favourite bars up, underdog bars down,
 * big white numbers); flat fills, since this is new work. Data: MODELS-3 A5 (c4b): lane gold at 15 against the lane
 * model, favourites' laners +23 in normal games and +55 in big games, underdogs' laners -22 and -52.
 * Clock: "usual" grows both NORMAL bars, "fifty" the BIG bars with +55, "twenty" puts +23 on the normal bar; the
 * underdogs' numbers (not said) come in quieter a beat later, on "three". */
const CK8 = voClock8(["8k"]);
export const L8K_D8_DUR = CK8.dur + 24;
export const GapsD8: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CK8;
  const head = k(f, 0, 8), title = k(f, wa(0, "big") - 4, 8);
  const nG = interpolate(f, [wa(0, "usual"), wa(0, "usual") + 18], [0, 1], { ...clamp, easing: easeOut });
  const bG = interpolate(f, [wa(0, "fifty"), wa(0, "fifty") + 18], [0, 1], { ...clamp, easing: easeOut });
  const n23 = k(f, wa(0, "twenty"), 8), b55 = k(f, wa(0, "fifty"), 8), dogN = k(f, wa(0, "three") + 4, 10);
  const Z = 600, PX = 5, BW = 130;
  const groups = [
    { t: "FAVOURITE'S LANERS", up: true, bars: [{ x: 560, v: 23, g: nG, col: JX.grey, n: n23, lab: "NORMAL" }, { x: 720, v: 55, g: bG, col: JX.blue, n: b55, lab: "BIG GAMES" }], lo: head },
    { t: "UNDERDOG'S LANERS", up: false, bars: [{ x: 1080, v: 22, g: nG, col: JX.grey, n: dogN, lab: "NORMAL" }, { x: 1240, v: 52, g: bG, col: "#70747C", n: dogN, lab: "BIG GAMES" }], lo: k(f, wa(0, "usual"), 10) },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <TitleTag title="IN BIG GAMES, THE GAPS GET BIGGER" sub="LANE GOLD AT 15 MINUTES, COMPARED WITH WHAT THE MATCHUP PREDICTS" o={title} x={470} />
      <div style={{ position: "absolute", left: 440, width: 1040, top: Z, height: 3, background: "rgba(255,255,255,0.55)", opacity: head }} />
      {groups.map((G) => (
        <React.Fragment key={G.t}>
          <div style={{ position: "absolute", left: G.bars[0].x - 40, width: 2 * BW + 110, textAlign: "center", top: G.up ? Z + 64 : Z - 104, opacity: G.lo, fontFamily: OSW, fontWeight: 700, fontSize: 34, color: JX.ink }}>{G.t}</div>
          {G.bars.map((b) => {
            const h = b.v * PX * b.g;
            const quiet = !G.up;
            return (
              <React.Fragment key={b.lab}>
                {h > 0 && <div style={{ position: "absolute", left: b.x, width: BW, top: G.up ? Z - h : Z + 3, height: h, borderRadius: G.up ? `${BW / 2}px ${BW / 2}px 0 0` : `0 0 ${BW / 2}px ${BW / 2}px`, background: b.col }} />}
                <div style={{ position: "absolute", left: b.x - 60, width: BW + 120, textAlign: "center", top: G.up ? Z - h - 90 : Z + 3 + h + 10, opacity: b.n, fontFamily: OSW, fontWeight: 700, fontSize: quiet ? 52 : 72, color: quiet ? JX.mute : JX.ink }}>{G.up ? "+" : "−"}{b.v}</div>
                <div style={{ position: "absolute", left: b.x - 30, width: BW + 60, textAlign: "center", top: G.up ? Z + 16 : Z - 44, opacity: b.g }}><Tiny size={24} col={b.col === JX.blue ? JX.blue : JX.mute}>{b.lab}</Tiny></div>
              </React.Fragment>
            );
          })}
        </React.Fragment>
      ))}
      <Subs show={sub} ids={["8k"]} texts={CK8.texts} clock={CK8} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------ 28b ------------------------------------------------ */
const CD = voClock(["28b"]);
export const L28B_DUR = CD.dur + 24;
export const DrxOdds: React.FC<{ sub?: boolean; quick?: boolean }> = ({ sub = true, quick = false }) => {
  const f = useCurrentFrame();
  const { wa } = CD;
  const head = k(f, 0, 10);
  // draft 12 (quick, 28r): the bars fill from the first frames (fix list A6) instead of waiting for the old 28b line's "DRX"
  const tD = quick ? 4 : wa(0, "drx");
  const fill = interpolate(f, [tD, tD + 24], [0, 1], { ...clamp, easing: easeOut });
  const tag = quick ? 0 : k(f, wa(0, "one"), 10);  // d12 quick: no "1 in 3" tag (ay A103, 2 Dec: "why did you say DRX has 1 in 3 chance?"), the 68/32 bar says it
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
      <div style={{ position: "absolute", left: X0 + 40, top: Y + 8, fontFamily: OSW, fontWeight: 700, fontSize: 84, lineHeight: 1.1, color: JX.ink, opacity: k(f, tD + 18, 8) }}>68%</div>
      <div style={{ position: "absolute", right: 1920 - X0 - W + 40, top: Y + 8, fontFamily: OSW, fontWeight: 700, fontSize: 84, lineHeight: 1.1, color: JX.ink, opacity: k(f, tD + 18, 8) }}>32%</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: Y + 150, textAlign: "center", opacity: tag, transform: `scale(${0.9 + 0.1 * tag})` }}>
        <span style={{ display: "inline-block", background: JX.gold, color: JX.dark, fontFamily: OSW, fontWeight: 700, fontSize: 52, letterSpacing: 2, padding: "6px 34px", borderRadius: 40 }}>DRX: ABOUT 1 IN 3</span>
      </div>
      <Subs show={sub} ids={["28b"]} texts={CD.texts} clock={CD} />
    </AbsoluteFill>
  );
};
