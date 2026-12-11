// Graph lab (ay overnight 3 Dec 2026): rebuilds of draft 9 graphs, each from a saved reference image, clocked with
// voClock9 (vo_p9.json from commit 16e2423) so a clip drops into the same slot as the graph it replaces.
// Work notes, before/after strips and side-by-sides: /mnt/project-files/psych-video/graph-lab/.
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW, INTER } from "./jx";
import { Concrete, Subs, clamp } from "./lk";
import { voClock9, BoxTitle } from "./P9";
import SER8C from "../data/chovy_series.json";

const eo = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
const io = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
const back = (f: number, a: number, n: number) => interpolate(f, [a, a + n], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });
const STEEL = "#93A4B8";

/* ================================== [4n] the lane model, inputs then its test ==================================
 * Refs (frames opened while building): video-research/refs-1127/kkp_terms_0140.jpg (Stats Science 101, 2:20: every stat
 * name stacked big in two colours, condensed caps, sizes mixed so the block is justified) and
 * refs-1127/secretbase_unitgrid_1422.jpg (Secret Base 14:22: one dot per case in a full-frame grid, the ones that count
 * coloured, one label beside them).
 * Before (draft 9): a list of small sentences on black, 5 s empty under "gold at fifteen" (graph-lab/before/4n.jpg).
 * Ours: GOLD @15 is on screen from frame 0 (the line opens on it) and dims on "basic"; each input slams into a kkp word
 * block on its word; the block shrinks left and feeds one gold box, CHANCE TO WIN; hard cut on "tested" to 2,843 dots,
 * one per unseen game, and on "seventy" the right calls (73.2%, 2,081) sweep gold column by column.
 * Data: analysis/models-v3/c10_lane_wp_full.json (full_lanes: games_test 2843, accuracy 0.732). */
const C4N = voClock9(["4n"]);
export const LAB_4N_DUR = C4N.dur + 20;
// widths measured from public/fonts/Oswald.ttf at weight 700 (PIL): per 100 px GOLD 220, XP 109, CS 108, KILLS 226,
// FIRST BLOOD 532, FIRST DRAGON 600, BOTH TEAMS' ELO 701; rows centred on 1920
const WORDS: { t: string; x: number; y: number; s: number; c: string; w: [string, number] }[] = [
  // draft 9.2 (ay G14): the Worlds/MSI lane model with dragons at 15 (DRAFT92-DATA §7): gold per lane, team XP, kills, grubs, dragons, Elo
  { t: "GOLD", x: 300, y: 300, s: 220, c: JX.ink, w: ["gold", 1] },
  { t: "XP", x: 833, y: 300, s: 220, c: STEEL, w: ["xp", 1] },
  { t: "KILLS", x: 1122, y: 300, s: 220, c: JX.ink, w: ["kills", 1] },
  { t: "VOID GRUBS", x: 249, y: 570, s: 150, c: STEEL, w: ["void", 1] },
  { t: "DRAGONS", x: 1076, y: 570, s: 150, c: JX.ink, w: ["dragons", 1] },
  { t: "BOTH TEAMS' ELO", x: 434, y: 750, s: 150, c: STEEL, w: ["strong", 1] },
];
export const LaneModelLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C4N;
  const basic = wa(0, "cant"), calls = wa(0, "calls"), built = wa(0, "model"), feed = wa(0, "chance"), test = wa(0, "tested") + 12, right = wa(0, "seventy");
  // GOLD alone at first, big and centred; it moves into the block as the model is built
  const solo = 1 - io(f, built, 14);
  const dim = interpolate(f, [basic, basic + 8, built, built + 10], [1, 0.4, 0.4, 1], clamp);
  const shrink = io(f, feed, 18);
  const cut = f >= test;
  if (!cut) {
    const sc = 1 - 0.45 * shrink, ox = -70 * shrink, oy = 0;
    return (
      <AbsoluteFill>
        <Concrete />
        <div style={{ position: "absolute", inset: 0, transform: `translate(${ox}px, ${oy}px) scale(${sc})`, transformOrigin: "0 545px" }}>
          {WORDS.map((w, i) => {
            const a = i === 0 ? 0 : wa(0, w.w[0], w.w[1]);
            const o = i === 0 ? 1 : back(f, a, 10);
            const gx = i === 0 ? interpolate(solo, [0, 1], [w.x, 960 - 363]) : w.x;
            const gy = i === 0 ? interpolate(solo, [0, 1], [w.y, 300]) : w.y;
            const gs = i === 0 ? interpolate(solo, [0, 1], [w.s, 330]) : w.s;
            return (
              <div key={w.t} style={{ position: "absolute", left: gx, top: gy, fontFamily: OSW, fontWeight: 700, fontSize: gs, lineHeight: 0.9, letterSpacing: 2,
                color: w.c, opacity: (i === 0 ? dim : 1) * (i === 0 ? 1 : Math.min(1, o * 1.4)), transform: `scale(${i === 0 ? 1 : 0.7 + 0.3 * o})`, transformOrigin: "0 50%", whiteSpace: "nowrap" }}>
                {w.t}
              </div>);
          })}
          {/* "at fifteen" rides under GOLD */}
          <div style={{ position: "absolute", left: interpolate(solo, [0, 1], [162, 960 - 363]), top: interpolate(solo, [0, 1], [512, 620]), fontFamily: INTER, fontWeight: 800,
            fontSize: interpolate(solo, [0, 1], [30, 44]), letterSpacing: 4, color: JX.mute, opacity: eo(f, wa(0, "fifteen"), 8) * dim }}>AT 15 MINUTES</div>
          <div style={{ position: "absolute", left: 960 - 363, top: 690, fontFamily: INTER, fontWeight: 800, fontSize: 40, letterSpacing: 3, color: JX.ink, opacity: eo(f, calls, 8) * solo }}>ALONE: CALLS MOST GAMES</div>
          <div style={{ position: "absolute", left: 960 - 363, top: 750, fontFamily: INTER, fontWeight: 800, fontSize: 40, letterSpacing: 3, color: JX.mute, opacity: eo(f, basic, 8) * solo }}>BUT NOT WHICH LEAD MATTERED</div>
        </div>
        {/* the block feeds one output */}
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: shrink }}>
          <path d={`M 1010 545 H ${1010 + 220 * eo(f, feed + 8, 14)}`} stroke={JX.gold} strokeWidth={8} fill="none" />
          {eo(f, feed + 8, 14) > 0.95 && <path d="M 1206 525 L 1236 545 L 1206 565" stroke={JX.gold} strokeWidth={8} fill="none" strokeLinejoin="round" />}
        </svg>
        <div style={{ position: "absolute", left: 1280, top: 405, width: 500, height: 280, border: `6px solid ${JX.gold}`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center",
          opacity: back(f, feed + 18, 12), transform: `scale(${0.8 + 0.2 * back(f, feed + 18, 12)})` }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 92, color: JX.gold, lineHeight: 1 }}>CHANCE</div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 92, color: JX.gold, lineHeight: 1 }}>TO WIN</div>
        </div>
        <div style={{ position: "absolute", left: 110, top: 70, fontFamily: INTER, fontWeight: 800, fontSize: 44, letterSpacing: 4, color: JX.mute, opacity: eo(f, built, 10) }}>MY LANE MODEL LOOKS AT</div>
        <Subs show={sub} ids={["4n"]} texts={C4N.texts} clock={C4N} />
      </AbsoluteFill>
    );
  }
  // unit grid: one dot per unseen game, 62 x 46 (2,852 places, the last 9 empty)
  const N = 1031, ROWS = 23, GAP = 24, R = 9, X0 = 130, Y0 = 240;
  const RIGHT = Math.round(N * 0.774);
  const appear = eo(f, test, 14), sweep = io(f, right, 36);
  const dots: React.ReactNode[] = [];
  for (let i = 0; i < N; i++) {
    const c = Math.floor(i / ROWS), r = i % ROWS;
    const lit = i < RIGHT && i < sweep * RIGHT;
    dots.push(<circle key={i} cx={X0 + c * GAP} cy={Y0 + r * GAP} r={R * (0.4 + 0.6 * appear)} fill={lit ? JX.gold : "#3A3D42"} opacity={appear} />);
  }
  const nG = eo(f, wa(0, "thousand", 1), 10), pc = eo(f, right, 10);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="TESTED ON GAMES IT HAD NEVER SEEN" sub="ONE DOT PER GAME" o={eo(f, test, 8)} cx={660} y={36} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>{dots}</svg>
      <div style={{ position: "absolute", left: 1250, top: 230, width: 560, opacity: nG }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 120, color: JX.ink, lineHeight: 1 }}>1,031</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 32, letterSpacing: 3, color: JX.mute, marginTop: 8 }}>WORLDS AND MSI GAMES<br />IT NEVER SAW</div>
      </div>
      <div style={{ position: "absolute", left: 1250, top: 560, width: 560, opacity: pc, transform: `scale(${0.85 + 0.15 * back(f, right, 12)})`, transformOrigin: "0 50%" }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 220, color: JX.gold, lineHeight: 0.95 }}>{Math.round(77 * io(f, right, 36))}%</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 32, letterSpacing: 3, color: JX.gold, marginTop: 10 }}>CALLED RIGHT</div>
      </div>
      <Subs show={sub} ids={["4n"]} texts={C4N.texts} clock={C4N} />
    </AbsoluteFill>
  );
};

/* ================================== [D2n] what counts as a surprise pick ==================================
 * Refs (frames opened): video-research/machineloling-frames/01m08-definition-card.png (MachineLoLing: the question,
 * then the definition built one line at a time on the voice) and jxmy-graphs/videos/l38FEWdJnhg/graphs/
 * g04_big-number_1-in-millions-odds-count-up/frames/f_08m05.25s.jpg + f_08m23.75s.jpg (Jxmy: a stacked number, centred,
 * heavy condensed white caps, small "IN" between, counting up).
 * Before (draft 9): three sentences of small text on black (graph-lab/before/D2n.jpg).
 * Ours: the definition is built as objects instead of a sentence: a pick slot with "?" from frame 0, NO GAMES stamped
 * on "nobody", the six places as chips on their words (each with a red 0), a 60-day strip drawn on "two months", then a
 * hard cut on "Since" to Jxmy's stacked count-up landing on "twenty four".
 * Data: analysis/models-v3/c12_surprise_and_late_picks.json item4_surprise: 0 picks in LCK, LPL, LEC, LCS, MSI or Worlds
 * in the previous 60 days; 1,824 since March 2017. */
const CD2 = voClock9(["D2n"]);
export const LAB_D2N_DUR = CD2.dur + 20;
export const SurpriseDefLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CD2;
  const since = wa(0, "since") + 10;
  if (f >= since) {
    const n = Math.round(7902 * io(f, wa(0, "almost"), Math.max(8, wa(0, "thousand") - wa(0, "almost"))));  // 9.2: same-league rule, DRAFT92-DATA §9
    return (
      <AbsoluteFill>
        <Concrete />
        <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 300, color: JX.gold, lineHeight: 0.95, letterSpacing: -2, opacity: eo(f, wa(0, "almost") - 4, 6) }}>{n.toLocaleString("en-US")}</div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 96, color: JX.ink, lineHeight: 1.1, letterSpacing: 4, marginTop: 24, opacity: eo(f, wa(0, "almost") - 4, 6) }}>SURPRISE PICKS</div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.mute, lineHeight: 1.2, letterSpacing: 4, opacity: eo(f, since, 8) }}>SINCE 2017</div>
        </div>
        <Subs show={sub} ids={["D2n"]} texts={CD2.texts} clock={CD2} />
      </AbsoluteFill>
    );
  }
  // 9.2 (ay G17): same league only, so one chip, THAT LEAGUE; Keria's Blitzcrank tagged on "Keria"
  const champ = wa(0, "champion"), nobody = wa(0, "nobody"), months = wa(0, "two"), keria = wa(0, "keria");
  const places: { t: string; a: number }[] = [{ t: "IN THAT LEAGUE", a: wa(0, "league") }];
  const CW = 1510, GAPX = 26, X0 = (1920 - 1510) / 2;
  const days = io(f, months, 12);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="WHAT COUNTS AS A SURPRISE PICK" o={eo(f, 0, 8)} cx={960} y={36} />
      {/* the pick slot */}
      <div style={{ position: "absolute", left: 960 - 150, top: 170, width: 300, height: 300, borderRadius: 22, border: `6px ${f < champ ? "dashed" : "solid"} ${JX.gold}`,
        background: "#1B1D21", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${0.9 + 0.1 * back(f, champ, 10)})` }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 210, color: JX.gold, lineHeight: 1 }}>?</div>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 500, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 76, letterSpacing: 4, color: JX.ink, opacity: eo(f, champ, 8) }}>
        A CHAMPION <span style={{ color: JX.gold, opacity: eo(f, nobody, 8) }}>NOBODY</span> <span style={{ opacity: eo(f, nobody, 8) }}>HAD PLAYED</span>
      </div>
      {places.map((p, i) => {
        const o = back(f, p.a, 10), z = eo(f, p.a + 6, 8);
        return (
          <div key={p.t} style={{ position: "absolute", left: X0 + i * (CW + GAPX), top: 620, width: CW, height: 180, opacity: Math.min(1, o * 1.4), transform: `translateY(${(1 - o) * 20}px)`,
            background: "#22252A", border: "3px solid #3A3E45", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: p.t.length > 6 ? 80 : p.t.length > 4 ? 50 : 70, color: JX.ink, lineHeight: 1, letterSpacing: p.t.length > 4 ? 2 : 2 }}>{p.t}</div>
            <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.mute, marginTop: 10, opacity: z }}>0 GAMES</div>
          </div>);
      })}
      {/* the last 60 days, one cell a day */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, months, 6) }}>
        {Array.from({ length: 60 }, (_, d) => {
          const x = X0 + d * (1510 / 60);
          const on = d / 60 < days;
          return <rect key={d} x={x + 2} y={850} width={1510 / 60 - 5} height={70} rx={4} fill={on ? "#2E3238" : "none"} stroke={on ? "#4A4F57" : "none"} strokeWidth={2} />;
        })}
      </svg>
      <div style={{ position: "absolute", left: X0, top: 940, fontFamily: INTER, fontWeight: 800, fontSize: 36, letterSpacing: 3, color: JX.mute, opacity: eo(f, months, 10) }}>THE LAST 60 DAYS</div>
      <div style={{ position: "absolute", right: X0, top: 940, fontFamily: INTER, fontWeight: 800, fontSize: 36, letterSpacing: 3, color: JX.gold, opacity: eo(f, months + 10, 8) }}>NOT ONE GAME</div>
      <div style={{ position: "absolute", left: 960 + 190, top: 230, fontFamily: INTER, fontWeight: 800, fontSize: 34, letterSpacing: 2, color: JX.dark, background: JX.gold, padding: "10px 22px", opacity: back(f, keria, 10), transform: `scale(${0.8 + 0.2 * back(f, keria, 10)})`, transformOrigin: "0 50%" }}>KERIA'S BLITZCRANK WAS ONE</div>
      <Subs show={sub} ids={["D2n"]} texts={CD2.texts} clock={CD2} />
    </AbsoluteFill>
  );
};

/* ================================== [H1] blindable vs high spread ==================================
 * Refs (frames opened): video-research/machineloling-frames/01m48-portrait-histogram.png and 01m40-portraits-on-axis.png
 * (MachineLoLing, the video ay credits in this line: champion portraits stacked into a histogram along one axis, thin
 * axis with numbers under it, one label top right) and chart-refs-2026-11-18/02-machinelol-top-champion-blindability
 * sheet-02 (1:34-2:37, icons placed by "true spread").
 * Before (draft 9): a text card on black, then the chart came later (council 9: "blindable defined twice, text card plus
 * empty chart") (graph-lab/before/H1.jpg).
 * Ours: every bot laner with 90+ pro games as a portrait histogram by true matchup spread (sampling noise taken out),
 * stacking in during the credit; on "blindable" the left tower is named, on "high spread" the right tail; each side
 * lights on its own sentence; PICK EARLY / SAVE IT FOR LAST land on "early" and "last".
 * Data: analysis/models-v3/c14_graph_bot_champion_spread.csv (27 bot champions, true_spread). */
const CH1 = voClock9(["H1"]);
export const LAB_H1_DUR = CH1.dur + 20;
const BOT: [string, string, number][] = [
  ["Ashe", "Ashe", 0], ["Corki", "Corki", 0], ["Ezreal", "Ezreal", 0], ["Sivir", "Sivir", 0], ["Miss Fortune", "Miss_Fortune", 0], ["Lucian", "Lucian", 0],
  ["Kog'Maw", "KogMaw", 0], ["Kalista", "Kalista", 0], ["Samira", "Samira", 0], ["Vayne", "Vayne", 0], ["Twitch", "Twitch", 0], ["Ziggs", "Ziggs", 0],
  ["Zeri", "Zeri", 0], ["Swain", "Swain", 0], ["Varus", "Varus", 1.2], ["Draven", "Draven", 1.3], ["Kai'Sa", "KaiSa", 1.5], ["Senna", "Senna", 1.7],
  ["Xayah", "Xayah", 1.7], ["Aphelios", "Aphelios", 2.0], ["Tristana", "Tristana", 2.2], ["Jinx", "Jinx", 3.1], ["Yunara", "Yunara", 3.2],
  ["Caitlyn", "Caitlyn", 3.6], ["Jhin", "Jhin", 3.7], ["Smolder", "Smolder", 4.9], ["Vladimir", "Vladimir", 6.4],
];
export const BlindableLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CH1;
  const PX0 = 250, PX1 = 1690, MAXV = 7, BASE = 870, IC = 88, STEP = 94;
  const xv = (v: number) => PX0 + (v / MAXV) * (PX1 - PX0);
  const tBl = wa(0, "blindable", 1), tHs = wa(0, "spread", 1), tFine = wa(0, "fine"), tGreat = wa(0, "great"), tEarly = wa(0, "early"), tLast = wa(0, "last");
  // place icons: spread-0 champions as a 2-wide tower; others one column per 0.5% bin
  const bins: Record<string, number> = {};
  const pos = BOT.map(([, , v], i) => {
    if (v === 0) { const c = i % 2, r = Math.floor(i / 2); return { x: xv(0) + 6 + c * STEP, y: BASE - IC - r * STEP }; }
    const b = Math.floor(v / 0.5); bins[b] = (bins[b] || 0) + 1;
    return { x: xv(b * 0.5) + 8, y: BASE - IC - (bins[b] - 1) * STEP };
  });
  const drop = (i: number) => eo(f, 4 + i * 5, 10);
  const leftLit = eo(f, tFine, 8) * (1 - eo(f, tGreat, 8)), rightLit = eo(f, tGreat, 8);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="BLINDABLE OR HIGH SPREAD?" sub="EVERY BOT LANER WITH 90+ PRO GAMES" o={eo(f, 0, 8)} cx={960} y={36} />
      <div style={{ position: "absolute", right: 80, top: 200, textAlign: "right", fontFamily: INTER, fontWeight: 800, fontSize: 26, letterSpacing: 2, color: JX.mute, opacity: eo(f, 6, 10) }}>
        IDEA AND METHOD: MACHINELOLING
      </div>
      {/* zones */}
      <div style={{ position: "absolute", left: PX0 - 20, top: 190, width: 2 * STEP + 40, height: BASE - 190, background: "rgba(59,209,111,0.07)", opacity: eo(f, tBl, 10) + 0.6 * leftLit }} />
      <div style={{ position: "absolute", left: xv(3), top: 190, width: PX1 - xv(3) + 40, height: BASE - 190, background: "rgba(224,123,46,0.08)", opacity: eo(f, tHs, 10) + 0.6 * rightLit }} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={PX0 - 20} x2={PX1 + 40} y1={BASE + 4} y2={BASE + 4} stroke="#BFC3C9" strokeWidth={4} />
        {[0, 1, 2, 3, 4, 5, 6, 7].map((v) => (
          <g key={v}>
            <line x1={xv(v)} x2={xv(v)} y1={BASE + 4} y2={BASE + 18} stroke="#BFC3C9" strokeWidth={3} />
            <text x={xv(v)} y={BASE + 52} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={28} fill={JX.mute}>{v}%</text>
          </g>))}
        <text x={(PX0 + PX1) / 2} y={BASE + 96} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={28} letterSpacing={2} fill={JX.mute}>HOW MUCH ITS WIN RATE SWINGS WITH THE MATCHUP</text>
      </svg>
      {BOT.map(([n, file, v], i) => {
        const d = drop(i), p = pos[i];
        const lit = v === 0 ? leftLit : v >= 3.5 ? rightLit : 0;
        const dimmed = (leftLit > 0 || rightLit > 0) && lit === 0 ? 0.35 : 1;
        return (
          <Img key={n} src={staticFile(`champions/${file}.png`)} style={{ position: "absolute", left: p.x, top: p.y - (1 - d) * 160, width: IC, height: IC, borderRadius: 6, opacity: d * dimmed,
            outline: lit > 0.5 ? `4px solid ${v === 0 ? JX.good : JX.bad}` : "none" }} />);
      })}
      <div style={{ position: "absolute", left: xv(0) + 2 * STEP + 30, top: 230, opacity: eo(f, tBl, 10) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.good, lineHeight: 1 }}>BLINDABLE</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.good, opacity: eo(f, tFine, 8), marginTop: 8 }}>FINE INTO ALMOST ANYTHING</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 48, color: JX.ink, opacity: back(f, tEarly, 10), marginTop: 10 }}>PICK IT EARLY</div>
      </div>
      <div style={{ position: "absolute", right: 1920 - PX1 - 40, top: 260, textAlign: "right", opacity: eo(f, tHs, 10) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.bad, lineHeight: 1 }}>HIGH SPREAD</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.bad, opacity: eo(f, tGreat, 8), marginTop: 8 }}>GREAT OR TERRIBLE, BY MATCHUP</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 48, color: JX.ink, opacity: back(f, tLast, 10), marginTop: 10 }}>SAVE IT FOR LAST</div>
      </div>
      <Subs show={sub} ids={["H1"]} texts={CH1.texts} clock={CH1} />
    </AbsoluteFill>
  );
};

/* ================================== [8n] the fifteen mids ==================================
 * Refs (frames opened): jxmy-graphs/videos/Rlyp8PLqFS0/graphs/g07 (diverging bars with faces, one signed value per player
 * from a zero line) and GPH4nK5sQ-8/graphs/g02_player-lineup_only-players-33-5-5-greyout (a lineup of faces where the ones
 * being talked about stay lit and the rest grey out).
 * Before (draft 9): 16 s of title over an empty plot, then small bars (graph-lab/before/8n.jpg; QA gate "8n 16 s empty").
 * Ours, three beats that follow the sentence: (1) the ten lost series as ten red L tiles on "ten", Gen.G's five as faces
 * on "every player"; (2) hard cut on "Then" to the fifteen mids as a lineup, the five named ones lit on their names;
 * (3) on "Chovy" the faces fly into their rows and the bars grow, 1.6x on "one and a half", Xiaohu and knight on
 * "Xiaohu", HINT, NOT PROOF on "hint", Faker on his second mention.
 * Data: analysis/models-v3/c7b_graph_mids_skill_vs_own_gap_lost_as_fav.csv (gap = his drop minus his teammates' drop,
 * skill rating SDs; Chovy own −0.486, teammates −0.299 = 1.63x; 10 series). */
const C8N = voClock9(["8n"]);
export const LAB_8N_DUR = C8N.dur + 20;
const MIDS15: [string, string | null, number][] = [["Chovy", "chovy", -0.186], ["Xiaohu", "xiaohu", -0.167], ["knight", "knight-zhuo-ding", -0.162], ["ShowMaker", "showmaker", -0.153],
  ["Perkz", "perkz", -0.115], ["Caps", "caps", -0.074], ["Jensen", "jensen", -0.054], ["Faker", "faker", -0.03], ["Jojopyun", "jojopyun", -0.007], ["Humanoid", "humanoid", 0.05],
  ["Creme", "creme", 0.051], ["Rookie", "rookie", 0.054], ["Scout", "scout", 0.09], ["Bdd", "bdd", 0.163], ["Yagao", "yagao", 0.25]];
const FaceDisc: React.FC<{ x: number; y: number; d: number; src: string | null; name: string; ring?: string; o?: number; grey?: number }> = ({ x, y, d, src, name, ring = "#3A3D42", o = 1, grey = 0 }) => (
  <div style={{ position: "absolute", left: x - d / 2, top: y - d / 2, width: d, height: d, borderRadius: "50%", overflow: "hidden", background: "#2A2D33", border: `${Math.max(3, d / 22)}px solid ${ring}`,
    boxSizing: "border-box", opacity: o, filter: `grayscale(${grey}) brightness(${1 - 0.45 * grey})`, display: "flex", alignItems: "center", justifyContent: "center" }}>
    {src ? <Img src={staticFile(`players/${src}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 12%" }} />
      : <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: d * 0.42, color: "#9AA0A8" }}>{name.slice(0, 1).toUpperCase()}</div>}
  </div>
);
export const MidsGapLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8N;
  // 9.2 (ay G6): every player stays lit with a photo; the bigger pools are said and shown (6th of 73, all 21 losses)
  const tTen = 99999, tNormal = wa(0, "normal"), tSkill = wa(0, "skill"), tThen = wa(0, "mid"), tFifteen = wa(0, "eight", 1);
  const tChovy = wa(0, "chovy"), tHalf = 99999, tBig = wa(0, "furthest"), tXk = 99999, tHint = wa(0, "hint"), tFaker2 = 99999;
  const tSixth = wa(0, "sixth"), tAll21 = wa(0, "twenty");
  const named: Record<string, number> = {};
  if (f < tThen) {
    const TW = 120, GX = (1920 - (10 * TW + 9 * 16)) / 2;
    return (
      <AbsoluteFill>
        <Concrete />
        <BoxTitle t="CHOVY'S TEAM, LOST AS THE FAVOURITE" sub="BEST OF FIVES" o={eo(f, 0, 8)} cx={960} y={36} />
        <FaceDisc x={960} y={280} d={170} src="chovy" name="Chovy" ring={JX.gold} o={eo(f, 0, 10)} />
        {Array.from({ length: 10 }, (_, i) => {
          const o = back(f, tTen + i * 2, 8);
          return (
            <div key={i} style={{ position: "absolute", left: GX + i * (TW + 16), top: 390, width: TW, height: 150, background: "#24272C", border: `4px solid #6A7078`, borderRadius: 10,
              display: "flex", alignItems: "center", justifyContent: "center", opacity: Math.min(1, o * 1.3), transform: `scale(${0.6 + 0.4 * o})` }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 96, color: JX.ink, lineHeight: 1 }}>L</div>
            </div>);
        })}
        <div style={{ position: "absolute", left: 0, width: 1920, top: 560, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 56, letterSpacing: 3, color: JX.ink, opacity: eo(f, tTen + 20, 8) }}>10 SERIES</div>
        <FaceDisc x={810} y={790} d={150} src="chovy" name="Chovy" ring={JX.gold} o={eo(f, tNormal - 10, 8)} />
        <div style={{ position: "absolute", left: 1040, top: 715, width: 150, height: 150, borderRadius: "50%", border: "5px solid #555A62", boxSizing: "border-box", background: "#2A2D33",
          display: "flex", alignItems: "center", justifyContent: "center", fontFamily: OSW, fontWeight: 700, fontSize: 30, color: "#B8BDC4", textAlign: "center", lineHeight: 1.05, opacity: eo(f, tNormal - 6, 8) }}>HIS<br />TEAM-<br />MATES</div>
        <div style={{ position: "absolute", left: 905, top: 760, fontFamily: OSW, fontWeight: 700, fontSize: 50, color: JX.mute, opacity: eo(f, tNormal - 8, 8) }}>VS</div>
        <div style={{ position: "absolute", left: 0, width: 1920, top: 900, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 32, letterSpacing: 3, color: JX.mute, opacity: eo(f, tNormal, 8) }}>
          EACH ONE AGAINST HIS OWN NORMAL <span style={{ color: JX.ink, opacity: eo(f, tSkill, 8) }}>· SKILL RATING</span>
        </div>
        <Subs show={sub} ids={["8n"]} texts={C8N.texts} clock={C8N} />
      </AbsoluteFill>
    );
  }
  // lineup (5 x 3), then the faces fly to their rows
  const fly = io(f, tChovy, 20), grow = eo(f, tChovy + 14, 22);
  const Z = 1120, S = 2900, TOP = 222, RH = 52, NX = 250;
  const lineX = (i: number) => 960 + ((i % 5) - 2) * 300, lineY = (i: number) => 330 + Math.floor(i / 5) * 250;
  const lit = (n: string) => 1 + (n === "Chovy" ? 1 : 0) + (n in named ? eo(f, named[n], 8) * (1 - fly) : 0) + ((n === "Xiaohu" || n === "knight") ? eo(f, tXk, 8) : 0) + (n === "Faker" ? eo(f, tFaker2, 8) : 0);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t={fly < 0.5 ? "EVERY MID WITH 8+ OF THOSE LOSSES" : "HOW MUCH FURTHER HE DROPPED THAN HIS TEAMMATES"} sub={fly < 0.5 ? undefined : "SKILL RATING, BELOW HIS OWN NORMAL"} o={1} cx={960} y={30} />
      <div style={{ position: "absolute", right: 120, top: 190, fontFamily: OSW, fontWeight: 700, fontSize: 120, color: JX.ink, opacity: eo(f, tFifteen, 8) * (1 - fly), lineHeight: 1 }}>15</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: fly }}>
        {[-0.2, -0.1, 0, 0.1, 0.2].map((v) => (<g key={v}>
          <line x1={Z + v * S} x2={Z + v * S} y1={TOP - 20} y2={TOP + 15 * RH} stroke={v === 0 ? "rgba(255,255,255,0.6)" : "rgba(255,255,255,0.08)"} strokeWidth={v === 0 ? 4 : 2} />
          <text x={Z + v * S} y={TOP + 15 * RH + 36} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={26} fill={JX.mute}>{v === 0 ? "0" : `${v > 0 ? "+" : "−"}${Math.abs(v).toFixed(1)}`}</text></g>))}
        <text x={Z - 30} y={TOP - 34} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={26} fill={JX.ink}>◀ DROPPED MORE THAN HIS TEAMMATES</text>
        <text x={Z + 30} y={TOP - 34} fontFamily={INTER} fontWeight={800} fontSize={26} fill={JX.mute}>LESS ▶</text>
      </svg>
      {MIDS15.map(([n, src, v], i) => {
        const L = Math.min(1, lit(n));
        const rowY = TOP + i * RH + RH / 2;
        const x = interpolate(fly, [0, 1], [lineX(i), NX]), y = interpolate(fly, [0, 1], [lineY(i), rowY]), d = interpolate(fly, [0, 1], [170, 44]);
        const w = Math.abs(v) * S * grow;
        const col = n === "Chovy" ? JX.gold : L > 0.5 ? "#D9DCE0" : "#5E636B";
        const appear = eo(f, tThen + i * 2, 8);
        return (
          <React.Fragment key={n}>
            {fly > 0 && <div style={{ position: "absolute", left: v < 0 ? Z - w : Z, top: rowY - 17, width: w, height: 34, borderRadius: 6, background: col, opacity: fly }} />}
            <FaceDisc x={x} y={y} d={d} src={src} name={n} ring={n === "Chovy" ? JX.gold : L > 0.5 ? "#E8E8E8" : "#4A4E55"} o={appear} grey={fly > 0.5 ? (L > 0.5 ? 0 : 0.8) : (n === "Chovy" || L > 0.5 ? 0 : 0.6)} />
            <div style={{ position: "absolute", left: x + d / 2 + 14 * fly - (1 - fly) * 150, width: fly > 0.5 ? 300 : 300, top: y + (1 - fly) * (d / 2 + 10) - 17 * fly, textAlign: fly > 0.5 ? "left" : "center",
              fontFamily: OSW, fontWeight: 700, fontSize: interpolate(fly, [0, 1], [36, 28]), color: L > 0.5 || n === "Chovy" ? JX.ink : JX.mute, opacity: appear, whiteSpace: "nowrap" }}>{n.toUpperCase()}</div>
          </React.Fragment>);
      })}
      <div style={{ position: "absolute", left: Z - 0.186 * S - 260, top: TOP - 6, width: 240, textAlign: "right", opacity: eo(f, tHalf, 8) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.gold, lineHeight: 1 }}>1.6x</div>
      </div>
      <div style={{ position: "absolute", left: Z + 40, top: TOP + 4, fontFamily: INTER, fontWeight: 800, fontSize: 28, color: JX.gold, opacity: eo(f, tBig, 8) }}>◀ DROPPED THE FURTHEST</div>
      <div style={{ position: "absolute", left: Z + 60, top: TOP + 3 * RH, width: 720, padding: "10px 20px", background: "#1B1D21", border: "3px solid #9AA0A8", fontFamily: INTER, fontWeight: 800, fontSize: 28, letterSpacing: 1, color: JX.ink, opacity: eo(f, tSixth, 8) }}>EVERY ROLE, 8+ LOSSES: CHOVY 6TH OF 73</div>
      <div style={{ position: "absolute", left: Z + 60, top: TOP + 5 * RH, width: 720, padding: "10px 20px", background: "#1B1D21", border: "3px solid #9AA0A8", fontFamily: INTER, fontWeight: 800, fontSize: 28, letterSpacing: 1, color: JX.ink, opacity: eo(f, tAll21, 8) }}>ALL 21 BO5 LOSSES: HE DROPS <span style={{ color: JX.good }}>LESS</span> THAN HIS TEAMMATES</div>
      <div style={{ position: "absolute", left: Z + 60, top: TOP + 7 * RH, padding: "10px 20px", background: "#1B1D21", border: "3px solid #9AA0A8", fontFamily: INTER, fontWeight: 800, fontSize: 28, letterSpacing: 2, color: JX.ink, opacity: eo(f, tHint, 8) }}>10 SERIES: A HINT, NOT PROOF</div>
      <Subs show={sub} ids={["8n"]} texts={C8N.texts} clock={C8N} />
    </AbsoluteFill>
  );
};

/* ============================== [H2] late picks: raw vs same player ==============================
 * Ref (frames opened): jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g13_head-to-head_ceiling-vs-floor-raising-bad-to-great
 * (f_11m12.00s): two thin vertical ladders side by side in the middle, one tick per unit, a marker per value with its
 * number and a small word under it ("+10.6 WITH"), a thin arrow joining two markers, and a big stacked word block on each
 * side ("BAD TO GREAT"). Build-up: the ladders first, then one marker, then the arrow climbs to the second.
 * Before (draft 9): dot plot with error bars on a green to red gradient, 10 s with no data (graph-lab/before/H2.jpg).
 * Ours: left ladder = raw numbers (the late pick sits at -2.1%, comfort wins), right ladder = the same player in the same
 * month (it climbs to +2.9%, then to +7.8% since fearless). Zero = his own comfort picks. No error bars (ay draft 5 note 35).
 * Data: models thread c19 grid (big games raw -2.1, fair +2.9; fearless 2025-26 +7.8), same numbers as P9 LatePicks. */
const CH2L = voClock9(["H2"]);
export const LAB_H2_DUR = CH2L.dur + 20;
export const LatePicksLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CH2L;
  const lo = -4, hi = 10, YB = 900, YT = 230, LX = 850, RX = 1070;
  const y = (v: number) => YB - ((v - lo) / (hi - lo)) * (YB - YT);
  const tTen = wa(0, "ten"), tFive = wa(0, "five"), tRaw = wa(0, "raw"), tCw = wa(0, "comfort", 2), tBet = wa(0, "better"),
    tCmp = wa(0, "compared", 2), tThree = wa(0, "three"), tEight = wa(0, "bigger"), tFl = wa(0, "fearless"), tC1 = wa(0, "comfort"), tLate2 = wa(0, "late", 2);
  const ladder = eo(f, 0, 14);
  const qIn = back(f, tFive, 10);
  const drop = io(f, tRaw, 16);
  const leftV = -2.1 * drop;
  const tWon = wa(0, "won"), rIn = eo(f, tCmp, 8), climb = io(f, tWon, Math.max(8, tThree + 6 - tWon)), rightV = -2.1 + (2.9 + 2.1) * climb;
  const fl = io(f, tFl, Math.max(12, tEight - tFl + 4)), flV = 2.9 + (7.8 - 2.9) * fl;
  const leftDim = 1 - 0.6 * eo(f, tCmp, 10);
  const pct = (v: number) => `${v > 0.05 ? "+" : v < -0.05 ? "−" : ""}${Math.abs(v).toFixed(1)}%`;
  const Marker: React.FC<{ x: number; v: number; col: string; o: number; side: 1 | -1; num: string; word: string; wo?: number }> = ({ x, v, col, o, side, num, word, wo = 1 }) => (
    <div style={{ position: "absolute", inset: 0, opacity: o }}>
      <div style={{ position: "absolute", left: x - 17, top: y(v) - 17, width: 34, height: 34, borderRadius: 17, background: col, border: "5px solid #15171A" }} />
      <div style={{ position: "absolute", top: y(v) - 34, [side < 0 ? "right" : "left"]: side < 0 ? 1920 - x + 34 : x + 34, textAlign: side < 0 ? "right" : "left", whiteSpace: "nowrap" } as React.CSSProperties}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 54, lineHeight: 1, color: col }}>{num}</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 24, color: col, opacity: wo, marginTop: 2 }}>{word}</div>
      </div>
    </div>);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="LATE PICKS: COMFORT OR NEW?" sub="WIN CHANCE COMPARED WITH HIS OWN COMFORT PICKS · BIG GAMES" o={eo(f, 0, 8)} cx={960} y={36} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[LX, RX].map((X, k) => (
          <g key={k} opacity={ladder * (k === 0 ? leftDim : 1)}>
            <line x1={X} x2={X} y1={YB} y2={YB - (YB - YT) * ladder} stroke="#8A9099" strokeWidth={4} />
            {Array.from({ length: hi - lo + 1 }, (_, i) => lo + i).map((v) => (
              <line key={v} x1={X - (v === 0 ? 26 : 10)} x2={X + (v === 0 ? 26 : 10)} y1={y(v)} y2={y(v)} stroke={v === 0 ? "#E6E8EA" : "#8A9099"} strokeWidth={v === 0 ? 4 : 3} opacity={eo(f, 2 + (v - lo) * 1.2, 6)} />))}
          </g>))}
        {[-4, -2, 0, 2, 4, 6, 8, 10].map((v) => (
          <text key={v} x={(LX + RX) / 2} y={y(v) + 9} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={24} fill={JX.mute} opacity={eo(f, 4 + (v - lo), 8)}>{v > 0 ? `+${v}%` : v < 0 ? `−${-v}%` : "0"}</text>))}
        {/* climb arrows */}
        {rIn > 0 && <line x1={RX} x2={RX} y1={y(-2.1)} y2={y(rightV) + 20} stroke={JX.gold} strokeWidth={3} opacity={climb} />}
        {fl > 0 && <g opacity={fl}><line x1={RX} x2={RX} y1={y(2.9) - 20} y2={y(flV) + 24} stroke={JX.gold} strokeWidth={3} />
          <path d={`M ${RX - 9} ${y(flV) + 34} L ${RX} ${y(flV) + 20} L ${RX + 9} ${y(flV) + 34}`} fill="none" stroke={JX.gold} strokeWidth={3} /></g>}
      </svg>
      {/* zero line meaning */}
      <div style={{ position: "absolute", left: RX + 40, top: y(0) - 16, fontFamily: INTER, fontWeight: 800, fontSize: 24, color: JX.ink, opacity: eo(f, tTen, 8) * (1 - eo(f, tCmp, 8)), whiteSpace: "nowrap" }}>
        0 = HIS COMFORT PICKS
      </div>
      {/* column heads */}
      <div style={{ position: "absolute", left: LX - 150, width: 300, top: YB + 26, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 1, color: JX.mute, opacity: eo(f, tRaw, 8) * leftDim }}>RAW NUMBERS</div>
      <div style={{ position: "absolute", left: RX - 150, width: 300, top: YB + 26, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 24, letterSpacing: 1, color: JX.gold, opacity: rIn }}>SAME PLAYER,<br />SAME MONTH</div>
      {/* left marker: the late pick, ? until raw */}
      <Marker x={LX} v={leftV} col={drop > 0.5 ? STEEL : JX.ink} o={qIn * leftDim} side={-1} num={drop < 0.05 ? "?" : pct(leftV)} word="LATE NEW PICK" wo={eo(f, tRaw, 8)} />
      {/* right markers */}
      <Marker x={RX} v={rightV} col={JX.gold} o={rIn} side={1} num={pct(rightV)} word="LOW-PLAYED HIGH SPREAD" wo={eo(f, wa(0, "spread"), 8)} />
      <Marker x={RX} v={flV} col={JX.gold} o={fl > 0 ? eo(f, tEight - 4, 8) : 0} side={1} num={pct(flV)} word="SINCE FEARLESS (2025-26)" />
      {/* big words, built up like GREAT / TO / GREATEST: the pick type on its word, the verdict word added later */}
      <div style={{ position: "absolute", right: 1300, top: 240, textAlign: "right", opacity: eo(f, tC1, 8) * leftDim }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 0.95, color: STEEL }}>COMFORT</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 0.95, color: STEEL, opacity: back(f, tCw, 10), transform: `translateY(${(1 - eo(f, tCw, 10)) * 30}px)` }}>WINS?</div>
        <div style={{ position: "relative", height: 80, marginTop: 14 }}>
          <div style={{ position: "absolute", right: 0, fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.ink, opacity: eo(f, tTen, 8) * (1 - eo(f, tBet, 6)) }}>PLAYED 10+ TIMES<br />ON STAGE</div>
          <div style={{ position: "absolute", right: 0, fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.ink, opacity: eo(f, tBet, 8), whiteSpace: "nowrap" }}>BETTER PLAYERS HAVE<br />MORE COMFORT PICKS</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 1530, top: 240, opacity: back(f, tLate2, 10) * (tLate2 <= f && f < tThree ? 1 - 0.6 * eo(f, tRaw, 8) : 1) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 0.95, color: f >= tThree ? JX.gold : JX.ink }}>NEW</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 0.95, color: JX.gold, opacity: back(f, tThree, 10), transform: `translateY(${(1 - eo(f, tThree, 10)) * 30}px)` }}>WINS</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.ink, marginTop: 14, opacity: eo(f, tFive, 8) }}>PLAYED UNDER<br />5 TIMES</div>
      </div>
      <Subs show={sub} ids={["H2"]} texts={CH2L.texts} clock={CH2L} />
    </AbsoluteFill>
  );
};

/* ============================== [M2] Gen.G in Chovy's most team-first games ==============================
 * Ref (frames opened): jxmy-graphs/videos/4lbvnNVGd-I/graphs/g06_record-counter_as-scaled-to-82-games (strip_p01,
 * 5:11-5:20): dark teal-grey ground; team logo left with the NAME and year small beside it; the record types in one
 * character at a time ("50 - 112", WINS / LOSSES tiny under), then WIN PERCENTAGE and "30.9%" type in to its right;
 * then the whole block slides up and a second line ("SCALED TO AN 82 GAME SEASON") types in under it with a second record.
 * Before (draft 9.1): pill bars (P9 TeamFirst), the 8th pill graph in the video.
 * Ours: the clip starts at "In the games" (the first half of M2 stays on Chovy footage, as in draft 9). Row 1 = what
 * Gen.G did, row 2 = what Elo expected in the same games. 207 games: won 81.2% (168-39), Elo expected 71.0% (147-60).
 * Data: analysis/models-v3/PLAN9-DATA.md line 135 (help-first third, 207, 81.2%, 71.0%). W-L derived from those two. */
const CM2L = voClock9(["M2"]);
const M2_S0 = (() => { try { return CM2L.wa(0, "games") - 14; } catch { return 0; } })();  // 9.2: M2 line rewritten, this lab clip is retired
export const LAB_M2_DUR = CM2L.dur + 20 - M2_S0;
export const LAB_M2_START = M2_S0;
export const TeamFirstLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame() + M2_S0;
  const { wa } = CM2L;
  const ITL: React.CSSProperties = { fontFamily: INTER, fontStyle: "italic", fontWeight: 800 };
  const tGames = wa(0, "games"), tHelp = wa(0, "helped"), tWon = wa(0, "won"), tEighty = wa(0, "eighty"), tElo = wa(0, "elo"), tSev = wa(0, "seventy");
  const type = (s: string, a: number, cpf = 0.6) => (f < a ? "" : s.slice(0, Math.floor((f - a) * cpf) + 1));
  const up = io(f, tElo - 4, 16);
  const r1y = 430 - 190 * up;
  const Row: React.FC<{ y: number; lab: string; labA: number; rec: string; recA: number; pct: string; pctA: number; col: string; o?: number }> = ({ y, lab, labA, rec, recA, pct, pctA, col, o = 1 }) => {
    const r = type(rec, recA), p = type(pct, pctA);
    return (
      <div style={{ position: "absolute", left: 560, top: y, opacity: o }}>
        <div style={{ ...ITL, fontSize: 26, color: JX.mute, letterSpacing: 1, opacity: eo(f, labA, 8) }}>{lab}</div>
        <div style={{ display: "flex", alignItems: "flex-start", gap: 90, marginTop: 6 }}>
          <div>
            <div style={{ ...ITL, fontSize: 150, lineHeight: 1, color: JX.ink, minWidth: 560 }}>{r}</div>
            <div style={{ display: "flex", gap: 150, ...ITL, fontSize: 24, color: JX.mute, marginTop: 6, marginLeft: 40, opacity: eo(f, recA + 8, 8) }}><span>WINS</span><span>LOSSES</span></div>
          </div>
          <div>
            <div style={{ ...ITL, fontSize: 24, color: JX.mute, opacity: eo(f, pctA - 6, 6) }}>WIN PERCENTAGE</div>
            <div style={{ ...ITL, fontSize: 150, lineHeight: 1, color: col }}>{p}</div>
          </div>
        </div>
      </div>);
  };
  return (
    <AbsoluteFill style={{ background: "#101614" }}>
      <div style={{ position: "absolute", left: 230, top: r1y + 40, opacity: eo(f, M2_S0, 8) }}>
        <Img src={staticFile("logos/GenG.png")} style={{ width: 230, height: 230, objectFit: "contain" }} />
      </div>
      <div style={{ position: "absolute", left: 560, top: 70, opacity: eo(f, M2_S0, 8) }}>
        <div style={{ ...ITL, fontSize: 56, color: JX.ink }}>GEN.G, 2022-26</div>
        <div style={{ ...ITL, fontSize: 30, color: JX.mute, marginTop: 4, opacity: eo(f, tHelp, 8) }}>THE THIRD OF GAMES WHERE CHOVY HELPED HIS TEAM MOST · 207 GAMES</div>
      </div>
      <FaceDisc x={1800} y={118} d={150} src="chovy" name="Chovy" ring={JX.gold} o={back(f, wa(0, "chovy"), 10)} />
      <Row y={r1y} lab="WHAT THEY DID" labA={tWon - 4} rec="168 - 39" recA={tWon} pct="81.2%" pctA={tEighty} col={JX.gold} />
      <div style={{ position: "absolute", left: 560, top: 900, opacity: eo(f, wa(0, "part"), 8) }}>
        <div style={{ ...ITL, fontSize: 32, color: JX.mute }}>PART OF IT: HE HELPS MORE WHEN GEN.G ARE ALREADY WINNING</div>
        <div style={{ ...ITL, fontSize: 56, color: JX.ink, marginTop: 6, opacity: eo(f, wa(0, "lean"), 8) }}>A LEAN, NOT PROOF</div>
      </div>
      <Row y={r1y + 330} lab="WHAT ELO EXPECTED, SAME GAMES" labA={tElo} rec="147 - 60" recA={tElo + 6} pct="71.0%" pctA={tSev} col={JX.ink} o={eo(f, tElo, 6)} />
      <Sequence from={-M2_S0}><Subs show={sub} ids={["M2"]} texts={CM2L.texts} clock={CM2L} /></Sequence>
    </AbsoluteFill>
  );
};

/* ============================== [U2] underdogs from behind: 1 in 5 ==============================
 * Ref (frames opened): jxmy-graphs/videos/l38FEWdJnhg/graphs/g04_big-number_1-in-millions-odds-count-up (strip_p01,
 * 8:03-8:15): "1 / IN / N" stacked in the centre (small 1, tiny IN, huge N) over a wall of tiles, one tile per chance,
 * the wall multiplying as the number grows.
 * Before (draft 9): pill bars, 13 s of title over an empty plot, a source line on screen (QA T4, S1).
 * Ours: (A) the underdogs at 15 minutes as one bar split AHEAD / BEHIND by games (behind is the bigger part, lit on
 * "behind"); (B) cut on "big": 1 IN 5 stacked on the left, five game tiles, one gold WON; (C) the same row for normal games.
 * Data: analysis/models-v3/c4b_ahead_underdog.json: underdog ahead at 15 = 7,254 games, behind = 10,333; behind won
 * 21.7% of big games and 19.5% of normal ones (+0.5 after adjusting for the gap, −1.3 to +2.4). 1 in 5 as said. */
const CU2L = voClock9(["U2"]);
export const LAB_U2_DUR = CU2L.dur + 20;
export const UnderdogBehindLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CU2L;
  const tAhead = wa(0, "ahead"), tBehind = wa(0, "behind"), tBig = wa(0, "big"), tComes = wa(0, "comes"), tOne = wa(0, "one"), tFive = wa(0, "five"),
    tSame = wa(0, "same"), tNormal = wa(0, "normal");
  const AH = 7254, BH = 10333, W = 1500, X = 210, aw = (W * AH) / (AH + BH);
  if (f < tBig) {
    const grow = eo(f, 0, 16), aL = eo(f, tAhead, 8), bL = eo(f, tBehind, 8);
    return (
      <AbsoluteFill>
        <Concrete />
        <BoxTitle t="UNDERDOGS AT 15 MINUTES" sub="EVERY GAME WHERE THE UNDERDOG HAD A GOLD LEAD OR WAS BEHIND" o={eo(f, 0, 8)} cx={960} y={36} />
        <div style={{ position: "absolute", left: X, top: 420, width: W * grow, height: 200, display: "flex", overflow: "hidden" }}>
          <div style={{ width: aw - 6, height: "100%", background: interpolate(aL, [0, 1], [0.25, 0.55]) > 0 ? `rgba(147,164,184,${0.25 + 0.3 * aL * (1 - bL)})` : "", marginRight: 12 }} />
          <div style={{ flex: 1, height: "100%", background: bL > 0 ? `rgba(226,174,58,${0.25 + 0.75 * bL})` : "rgba(147,164,184,0.25)" }} />
        </div>
        <div style={{ position: "absolute", left: X, top: 650, width: aw, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 72, color: STEEL, opacity: aL * (1 - 0.5 * bL) }}>AHEAD</div>
        <div style={{ position: "absolute", left: X + aw + 12, top: 650, width: W - aw - 12, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 96, color: JX.gold, opacity: bL, transform: `scale(${0.9 + 0.1 * back(f, tBehind, 10)})` }}>BEHIND</div>
        <div style={{ position: "absolute", left: X, top: 380 - 40, width: W, display: "flex", justifyContent: "space-between", fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.mute, opacity: eo(f, 10, 8) }}>
          <span>{AH.toLocaleString("en-US")} GAMES</span><span>{BH.toLocaleString("en-US")} GAMES</span>
        </div>
        <Subs show={sub} ids={["U2"]} texts={CU2L.texts} clock={CU2L} />
      </AbsoluteFill>);
  }
  const Tiles: React.FC<{ y: number; a: number; lab: string; labA: number; lit: number; resA: number }> = ({ y, a, lab, labA, lit, resA }) => (
    <>
      <div style={{ position: "absolute", left: 760, top: y - 52, fontFamily: INTER, fontWeight: 800, fontSize: 30, letterSpacing: 2, color: JX.ink, opacity: eo(f, labA, 8) }}>{lab}</div>
      {[0, 1, 2, 3, 4].map((i) => {
        const o = back(f, a + i * 3, 10), won = i === 2 ? eo(f, lit, 8) : 0;
        return (
          <div key={i} style={{ position: "absolute", left: 760 + i * 210, top: y, width: 186, height: 250, opacity: Math.min(1, o * 1.3), transform: `translateY(${(1 - o) * 30}px)`,
            background: won > 0.5 ? "#3A2F14" : "#22252A", border: `4px solid ${won > 0.5 ? JX.gold : "#3A3E45"}`, borderRadius: 10, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "flex-end", paddingBottom: 20, boxSizing: "border-box" }}>
            <svg width={150} height={130} viewBox="0 0 120 110" style={{ marginBottom: 10 }}>
              {/* gold behind at 15: the line starts low */}
              <line x1={8} x2={112} y1={55} y2={55} stroke="#4A4F57" strokeWidth={2} strokeDasharray="6 6" />
              <polyline points={won > 0.5 ? "8,80 40,86 70,60 112,20" : "8,80 40,86 70,95 112,104"} fill="none" stroke={won > 0.5 ? JX.gold : "#7A8089"} strokeWidth={6} strokeLinejoin="round" />
            </svg>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 48, lineHeight: 1, color: won > 0.5 ? JX.gold : "#7A8089", opacity: won > 0.5 ? 1 : eo(f, resA, 8) }}>{won > 0.5 ? "WON" : "LOST"}</div>
          </div>);
      })}
    </>);
  const nIn = back(f, tOne, 8), n5 = back(f, tFive, 10);
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="UNDERDOG BEHIND IN GOLD AT 15" sub="HOW OFTEN IT STILL WON" o={eo(f, tBig, 8)} cx={960} y={36} />
      <div style={{ position: "absolute", left: 120, width: 560, top: 250, textAlign: "center", lineHeight: 0.9 }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 200, color: JX.ink, opacity: nIn }}>1</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 80, color: JX.mute, opacity: nIn }}>IN</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 360, color: JX.gold, opacity: Math.min(1, n5 * 1.3), transform: `scale(${0.85 + 0.15 * n5})` }}>5</div>
      </div>
      <Tiles y={240} a={tBig + 4} lab="BIG GAMES" labA={tBig} lit={tFive} resA={tComes} />
      <Tiles y={640} a={tSame} lab="NORMAL GAMES" labA={tNormal} lit={tNormal + 6} resA={tNormal} />
      <div style={{ position: "absolute", left: 760, top: 920, fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.ink, opacity: eo(f, tSame, 8) }}>BASICALLY THE SAME</div>
      <Subs show={sub} ids={["U2"]} texts={CU2L.texts} clock={CU2L} />
    </AbsoluteFill>
  );
};

/* ============================== [C6b] 369: months off, then he outplays Bin ==============================
 * Refs (frames opened): jxmy-graphs/videos/4lbvnNVGd-I/graphs/g07_calendar-grid_pistons-win-calendar-years (month
 * grids under a year heading, the few wins marked in their day cells, empty months left as bare grids) and
 * GPH4nK5sQ-8/graphs/g01_head-to-head_box-score-stats-two-player-board (two portraits at the sides, the stats in a centre
 * column, the stat name between the two values, a check beside the better one).
 * Before (draft 9): the C6 Worlds swarm held for 10 s under a line about something else (QA T4).
 * Ours: (A) 2026 as ten month grids; March gets LAST PRO GAME, April to September NO PRO GAMES, October WORLDS;
 * (B) cut on "Swiss" to 369 vs Bin: series chance, result, kills, deaths, assists, a gold check on the better side.
 * Data: analysis/models-v3/PLAN9-DATA.md section 15: last game before Worlds in March 2026 (LPL Split 1 only); Swiss round
 * 4 best of three vs BLG, TES 25% for the series by Elo, won 2-1; 369 8/4/14 vs Bin 3/5/10 across the three games.
 * Flag: the voice says BLG "went on to win it all"; section 15 says BLG reached the final. */
const CC6L = voClock9(["C6b"]);
export const LAB_C6B_DUR = CC6L.dur + 20;
export const ThreeSixNineLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CC6L;
  const tSince = wa(0, "since"), tMarch = wa(0, "march"), tBetter = wa(0, "improved"), tSwiss = wa(0, "swiss"), tTwenty = wa(0, "twenty"),
    tWon = wa(0, "won"), tOut = wa(0, "outplayed");
  if (f < tSwiss) {
    const M = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER"];
    const CW = 34, GW = 7 * CW, GH = 5 * 26;
    return (
      <AbsoluteFill style={{ background: "#101614" }}>
        <div style={{ position: "absolute", left: 0, width: 1920, top: 40, textAlign: "center", opacity: eo(f, 0, 8) }}>
          <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 800, fontSize: 60, color: JX.ink }}>369, 2026</div>
          <div style={{ fontFamily: INTER, fontStyle: "italic", fontWeight: 600, fontSize: 30, color: JX.mute }}>TOP ESPORTS, TOP LANE</div>
        </div>
        {M.map((m, i) => {
          const col = i % 5, row = Math.floor(i / 5), x = 150 + col * 340, y = 250 + row * 330;
          const gap = i >= 3 && i <= 8, wrl = i === 9, mar = i === 2;
          const o = eo(f, 2 + i * 1.5, 8);
          const gapO = gap ? eo(f, tSince + (i - 3) * 2, 8) : 0;
          return (
            <div key={m} style={{ position: "absolute", left: x, top: y, opacity: o }}>
              <div style={{ width: GW, textAlign: "center", fontFamily: INTER, fontStyle: "italic", fontWeight: 800, fontSize: 28, color: wrl ? JX.gold : JX.ink, marginBottom: 10 }}>{m}</div>
              <svg width={GW} height={GH} style={{ opacity: gap ? 1 - 0.55 * gapO : 1 }}>
                {Array.from({ length: 6 }, (_, r) => <line key={"h" + r} x1={0} x2={GW} y1={r * 26} y2={r * 26} stroke="#C9CDD2" strokeWidth={2} opacity={0.7} />)}
                {Array.from({ length: 8 }, (_, c) => <line key={"v" + c} x1={c * CW} x2={c * CW} y1={0} y2={GH} stroke="#C9CDD2" strokeWidth={2} opacity={0.7} />)}
              </svg>
              {mar && <div style={{ position: "absolute", left: 0, width: GW, top: 44 + GH / 2 - 26, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 34, lineHeight: 1.05, color: JX.gold, background: "rgba(16,22,20,0.85)", opacity: back(f, tMarch, 10) }}>LAST PRO<br />GAME</div>}
              {wrl && <div style={{ position: "absolute", left: 0, width: GW, top: 44 + GH / 2 - 22, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.gold, background: "rgba(16,22,20,0.85)", opacity: eo(f, tBetter, 8) }}>WORLDS</div>}
            </div>);
        })}
        {/* the gap: April to September */}
        <div style={{ position: "absolute", left: 150 + 3 * 340 - 20, top: 228, width: 2 * 340 - 60 + 20, height: 2, opacity: 0 }} />
        <div style={{ position: "absolute", left: 0, width: 1920, top: 575, textAlign: "center", opacity: eo(f, tSince + 6, 8) }}>
          <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink, background: "#101614", padding: "0 30px" }}>NO PRO GAMES, APRIL TO SEPTEMBER</span>
        </div>
        <div style={{ position: "absolute", left: 0, width: 1920, top: 960, textAlign: "center", fontFamily: INTER, fontStyle: "italic", fontWeight: 800, fontSize: 40, color: JX.gold, opacity: eo(f, tBetter, 8) }}>AT WORLDS: 2ND MOST IMPROVED TOP LANER VS HIS OWN NORMAL</div>
        <Subs show={sub} ids={["C6b"]} texts={CC6L.texts} clock={CC6L} />
      </AbsoluteFill>);
  }
  const rows: { k: string; a: string; b: string; win: 0 | 1 | -1; t: number }[] = [
    { k: "SERIES CHANCE", a: "25%", b: "75%", win: -1, t: tTwenty },
    { k: "SERIES", a: "WON 2-1", b: "LOST 1-2", win: 0, t: tWon },  // ay G22
    { k: "KILLS", a: "8", b: "3", win: 0, t: tOut },
    { k: "DEATHS", a: "4", b: "5", win: 0, t: tOut + 5 },
    { k: "ASSISTS", a: "14", b: "10", win: 0, t: tOut + 10 },
  ];
  const Check: React.FC<{ o: number }> = ({ o }) => (
    <svg width={44} height={44} style={{ opacity: o, transform: `scale(${0.6 + 0.4 * o})` }}><circle cx={22} cy={22} r={20} fill={JX.gold} /><path d="M12 22 L19 29 L32 15" fill="none" stroke="#101614" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" /></svg>);
  const panel = eo(f, tSwiss, 10);
  return (
    <AbsoluteFill style={{ background: "#121416" }}>
      {/* portraits */}
      <div style={{ position: "absolute", left: 0, top: 0, width: 520, height: 1080, background: "#1B1E22", opacity: panel }}>
        <div style={{ position: "absolute", left: 0, top: 40, width: 520, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.gold }}>369</div>
        <Img src={staticFile("players/369.png")} style={{ position: "absolute", left: 10, top: 260, width: 500, height: 500, objectFit: "cover", objectPosition: "50% 10%" }} />
        <Img src={staticFile("logos/Top_Esports.png")} style={{ position: "absolute", left: 200, top: 800, width: 120, height: 120, objectFit: "contain" }} />
      </div>
      <div style={{ position: "absolute", right: 0, top: 0, width: 520, height: 1080, background: "#1B1E22", opacity: panel }}>
        <div style={{ position: "absolute", left: 0, top: 40, width: 520, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.ink }}>BIN</div>
        <Img src={staticFile("players/bin.png")} style={{ position: "absolute", left: 10, top: 260, width: 500, height: 500, objectFit: "cover", objectPosition: "50% 10%" }} />
        <Img src={staticFile("logos/Bilibili_Gaming.png")} style={{ position: "absolute", left: 200, top: 800, width: 120, height: 120, objectFit: "contain" }} />
      </div>
      <div style={{ position: "absolute", left: 520, width: 880, top: 50, textAlign: "center", opacity: panel }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink, letterSpacing: 2 }}>SWISS STAGE, DO OR DIE</div>
        <div style={{ fontFamily: INTER, fontWeight: 700, fontSize: 28, color: JX.mute }}>WORLDS 2026 · BEST OF THREE · ALL THREE GAMES</div>
        <div style={{ margin: "18px auto 0", width: 520, height: 3, background: "#3A3E45" }} />
      </div>
      {rows.map((r, i) => {
        const o = eo(f, r.t, 8), y = 250 + i * 150;
        return (
          <div key={r.k} style={{ position: "absolute", left: 520, width: 880, top: y, height: 120, display: "flex", alignItems: "center", opacity: o, transform: `translateY(${(1 - o) * 16}px)` }}>
            <div style={{ width: 70, display: "flex", justifyContent: "center" }}>{r.win === 0 && <Check o={eo(f, r.t + 8, 8)} />}</div>
            <div style={{ width: 250, textAlign: "right", fontFamily: OSW, fontWeight: 700, fontSize: r.a.length > 4 ? 64 : 84, color: JX.gold }}>{r.a}</div>
            <div style={{ width: 240, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 26, letterSpacing: 1, color: JX.mute }}>{r.k}</div>
            <div style={{ width: 250, whiteSpace: "nowrap", textAlign: "left", fontFamily: OSW, fontWeight: 700, fontSize: 84, color: JX.ink }}>{r.b}</div>
            <div style={{ width: 70 }} />
          </div>);
      })}
      <Subs show={sub} ids={["C6b"]} texts={CC6L.texts} clock={CC6L} />
    </AbsoluteFill>
  );
};

/* ============================== [38] the lane model's maths, in three beats ==============================
 * Refs (frames opened): video-research/machineloling-frames/01m08-definition-card.png (the named method big, its parts
 * appearing as said) for beats A and B; jxmy-graphs/videos/E-F0qcmdWRA g05 line chart (one line on real axes, dots
 * riding it) for beat C.
 * Before (draft 9): 10 s of title over nothing, then small chips, bars and a small S-curve all on one screen (QA T4 9.8 s).
 * Ours: (A) Los Ratones' ten games behind feed the lane model, LOGISTIC REGRESSION types on its words; (B) cut on "Every":
 * the inputs as big chips that add up to POINTS, then three weight bars (dragon in gold); (C) cut on "squeezes": the
 * S-curve full frame, the ten games ride it, about 2 expected, 1 in 30 for five, five won.
 * Data: as P9 ModelMaths: c10_lane_wp_full.json coefficients per 1,000 gold (bot 0.511, mid 0.334, first dragon 0.565);
 * c17_los_ratones_games_at_15.csv chances at 15 and results; expected 2.1 wins, P(5+) = 0.034. */
const C38L = voClock9(["38"]);
export const LAB_38_DUR = C38L.dur + 20;
// 9.2: in game order (DRAFT92-DATA §8, d92_8_graph_lec_win_chance_at_15_dots.csv), with the opponent's logo
const LR10L: [number, number][] = [[39.7, 0], [7.3, 0], [10.2, 0], [9.3, 0], [20.9, 1], [24.8, 1], [15.9, 1], [25.2, 1], [23.2, 0], [33.5, 1]];
const LR10OPP = ["Fnatic", "Karmine_Corp_Blue", "Karmine_Corp", "GIANTX", "Team_Heretics", "Shifters", "Movistar_KOI", "G2_Esports", "Natus_Vincere", "SK_Gaming"];
export const ModelMathsLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C38L;
  const tModel = wa(0, "model"), tLog = wa(0, "logistic"), tEvery = wa(0, "every"), tPoints = wa(0, "points"), tSome = wa(0, "some"),
    tSq = wa(0, "squeezes"), tTen = wa(0, "ten"), tTwo = wa(0, "two"), tThirty = wa(0, "thirty"), tWon = wa(0, "won");
  const ITL: React.CSSProperties = { fontFamily: INTER, fontStyle: "italic", fontWeight: 800 };
  if (f < tEvery + 12) {
    const typed = "LOGISTIC REGRESSION", tCalled = wa(0, "called");
    return (
      <AbsoluteFill>
        <Concrete />
        <div style={{ position: "absolute", left: 140, top: 180, opacity: eo(f, 0, 8) }}>
          <Img src={staticFile("logos/Los_Ratones.png")} style={{ width: 200, height: 200, objectFit: "contain" }} />
          <div style={{ ...ITL, fontSize: 40, color: JX.ink, marginTop: 20 }}>LOS RATONES</div>
          <div style={{ ...ITL, fontSize: 30, color: JX.mute }}>10 GAMES BEHIND AT 15</div>
        </div>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          {LR10L.map((_, i) => {
            const o = eo(f, 4 + i * 2, 8), into = io(f, tModel - 6 + i * 2, 16);
            const x0 = 160 + (i % 5) * 70, y0 = 620 + Math.floor(i / 5) * 70, x1 = 820, y1 = 470;
            return <circle key={i} cx={x0 + (x1 - x0) * into} cy={y0 + (y1 - y0) * into} r={24 * (1 - 0.6 * into)} fill={STEEL} opacity={o * (1 - into)} />;
          })}
          <path d="M 640 470 H 800" stroke={JX.mute} strokeWidth={6} opacity={eo(f, tModel, 8)} />
          <path d="M 784 456 L 806 470 L 784 484" stroke={JX.mute} strokeWidth={6} fill="none" opacity={eo(f, tModel, 8)} />
        </svg>
        <div style={{ position: "absolute", left: 840, top: 330, width: 960, height: 290, border: `6px solid ${JX.ink}`, display: "flex", flexDirection: "column", justifyContent: "center", paddingLeft: 50, opacity: back(f, tModel, 10) }}>
          <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 34, letterSpacing: 3, color: JX.mute }}>THE LANE MODEL</div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 104, color: JX.gold, lineHeight: 1.05, minHeight: 110, opacity: back(f, Math.min(tCalled, tLog - 6), 10), transform: `translateX(${(1 - eo(f, Math.min(tCalled, tLog - 6), 10)) * -30}px)` }}>{typed}</div>
        </div>
        <Subs show={sub} ids={["38"]} texts={C38L.texts} clock={C38L} />
      </AbsoluteFill>);
  }
  if (f < tSq) {
    const inputs: [string, number][] = [["GOLD", wa(0, "gold")], ["XP", wa(0, "xp")], ["CS", wa(0, "cs")], ["KILLS", wa(0, "kills")], ["FIRST DRAGON", wa(0, "dragon")], ["BOTH TEAMS' ELO", wa(0, "elo")]];
    // 9.2 (ay G14): bot vs mid gold dropped (it does not hold once dragons at 15 are counted); a dragon vs 1,000 gold, Worlds/MSI, DRAFT92-DATA §7 (win-chance points /10)
    const weights: [string, number, number, string][] = [["1,000 GOLD IN A LANE", 0.5, wa(0, "worth"), STEEL], ["ONE DRAGON AT 15  =  ABOUT 700-800 GOLD", 0.35, wa(0, "dragon", 3), JX.gold]];
    return (
      <AbsoluteFill>
        <Concrete />
        <div style={{ position: "absolute", left: 120, top: 70, fontFamily: INTER, fontWeight: 800, fontSize: 40, letterSpacing: 3, color: JX.mute, opacity: eo(f, tEvery, 8) }}>EVERY LEAD AT 15 MINUTES</div>
        <div style={{ position: "absolute", left: 120, top: 140, width: 1300, display: "flex", flexWrap: "wrap", gap: 18, alignItems: "center" }}>
          {inputs.map(([t, at]) => (
            <div key={t} style={{ opacity: 0.4 + 0.6 * eo(f, at, 8), transform: `scale(${0.9 + 0.1 * back(f, at, 10)})`, background: "#24272C", border: `3px solid ${f >= at ? "#8A9099" : "#3A3E45"}`, borderRadius: 10, padding: "6px 22px", fontFamily: OSW, fontWeight: 700, fontSize: 64, color: f >= at ? JX.ink : "#5A5F66" }}>{t}</div>))}
        </div>
        <div style={{ position: "absolute", left: 1460, top: 150, fontFamily: OSW, fontWeight: 700, fontSize: 110, color: JX.ink, lineHeight: 1, opacity: back(f, tPoints, 10) }}>→ POINTS</div>
        <div style={{ position: "absolute", left: 120, top: 470, fontFamily: INTER, fontWeight: 800, fontSize: 36, letterSpacing: 3, color: JX.mute, opacity: eo(f, tSome, 8) }}>SOME LEADS COUNT FOR MORE</div>
        {weights.map(([t, v, at, col], i) => (
          <div key={t} style={{ position: "absolute", left: 120, top: 550 + i * 150, opacity: eo(f, at, 8) }}>
            <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 34, color: col }}>{t}</div>
            <div style={{ marginTop: 10, height: 64, width: 2600 * v * io(f, at, 20), background: col, borderRadius: 6 }} />
          </div>))}
        <Subs show={sub} ids={["38"]} texts={C38L.texts} clock={C38L} />
      </AbsoluteFill>);
  }
  if (f >= tTen) {
    // 9.2 (ay G15): each game's win chance as a dot, then expected wins vs actual
    const GX0 = 260, GW = 120, BY = 820, PY = 9.5; // px per %
    const exp = LR10L.reduce((a, [p]) => a + p, 0) / 100;
    return (
      <AbsoluteFill>
        <Concrete />
        <BoxTitle t="LOS RATONES, 10 GAMES BEHIND AT 15" sub="THE MODEL'S CHANCE TO WIN, EACH GAME" o={1} cx={760} y={36} />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          {[0, 25, 50].map((v) => (<g key={v}><line x1={GX0 - 30} x2={GX0 + 10 * GW} y1={BY - v * PY} y2={BY - v * PY} stroke={v === 0 ? "#BFC3C9" : "rgba(255,255,255,0.12)"} strokeWidth={v === 0 ? 3 : 2} />
            <text x={GX0 - 44} y={BY - v * PY + 9} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={26} fill={JX.mute}>{v}%</text></g>))}
          {LR10L.map(([p, w], i) => {
            const o = back(f, tTen + i * 3, 10), lit = w ? eo(f, tWon + i * 2, 8) : 0, x = GX0 + i * GW + GW / 2;
            return (<g key={i} opacity={Math.min(1, o * 1.3)}>
              <line x1={x} x2={x} y1={BY} y2={BY - p * PY * Math.min(1, o)} stroke="rgba(255,255,255,0.25)" strokeWidth={3} />
              <circle cx={x} cy={BY - p * PY * Math.min(1, o)} r={22} fill={lit > 0.5 ? JX.gold : STEEL} stroke="#15171A" strokeWidth={4} />
              <text x={x} y={BY - p * PY - 36} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.ink}>{Math.round(p)}%</text>
              <image href={staticFile(`logos/${LR10OPP[i]}.png`)} x={x - 32} y={BY + 14} width={64} height={64} />
              <text x={x} y={BY + 110} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={26} fill={lit > 0.5 ? JX.gold : JX.mute}>{lit > 0.5 ? "WON" : "LOST"}</text>
            </g>);
          })}
        </svg>
        <div style={{ position: "absolute", left: 1530, top: 300, width: 330 }}>
          <div style={{ opacity: eo(f, tTwo, 8) }}>
            <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 28, color: JX.mute }}>EXPECTED WINS</div>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, color: JX.ink, lineHeight: 1 }}>{exp.toFixed(1)}</div>
          </div>
          <div style={{ opacity: eo(f, tThirty, 8), marginTop: 20, fontFamily: INTER, fontWeight: 800, fontSize: 28, color: JX.mute }}>5+ WINS: 1 IN 30</div>
          <div style={{ opacity: eo(f, tWon, 8), marginTop: 30 }}>
            <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 28, color: JX.gold }}>ACTUAL WINS</div>
            <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, color: JX.gold, lineHeight: 1 }}>5</div>
          </div>
        </div>
        <Subs show={sub} ids={["38"]} texts={C38L.texts} clock={C38L} />
      </AbsoluteFill>);
  }
  const X0 = 300, X1 = 1600, Y0 = 900, Y1 = 230, LO = -4, HI = 4;
  const px = (z: number) => X0 + ((z - LO) / (HI - LO)) * (X1 - X0), py = (p: number) => Y0 - p * (Y0 - Y1);
  const sig = (z: number) => 1 / (1 + Math.exp(-z));
  const draw = io(f, tSq, 30);
  const pts: string[] = []; for (let i = 0; i <= 100 * draw; i++) { const z = LO + (i / 100) * (HI - LO); pts.push(`${px(z)},${py(sig(z))}`); }
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: X0, top: 60, fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink }}>POINTS → CHANCE TO WIN</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[0, 0.5, 1].map((p) => (<g key={p}><line x1={X0} x2={X1} y1={py(p)} y2={py(p)} stroke={p === 0 ? "#BFC3C9" : "rgba(255,255,255,0.12)"} strokeWidth={p === 0 ? 4 : 2} />
          <text x={X0 - 18} y={py(p) + 9} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={28} fill={JX.mute}>{Math.round(p * 100)}%</text></g>))}
        <text x={(X0 + X1) / 2} y={Y0 + 56} textAnchor="middle" fontFamily={INTER} fontWeight={800} fontSize={28} letterSpacing={2} fill={JX.mute}>TOTAL POINTS →</text>
        <polyline points={pts.join(" ")} fill="none" stroke={JX.ink} strokeWidth={7} strokeLinecap="round" />
        {LR10L.map(([p, w], i) => {
          const z = Math.log(p / (100 - p)), o = back(f, tTen + i * 3, 10), lit = w ? eo(f, tWon + i * 2, 8) : 0;
          return <circle key={i} cx={px(z)} cy={py(p / 100)} r={20 * Math.min(1, o)} fill={lit > 0.5 ? JX.gold : STEEL} stroke="#15171A" strokeWidth={4} opacity={Math.min(1, o * 1.3)} />;
        })}
      </svg>
      <div style={{ position: "absolute", left: X0 + 20, top: 260, fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.mute, opacity: eo(f, tTen, 8) }}>LOS RATONES, 10 GAMES BEHIND AT 15</div>
      <div style={{ position: "absolute", left: 1180, top: 560, opacity: 1 }}>
        <div style={{ opacity: eo(f, tTwo, 8) }}><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 84, color: JX.ink }}>≈ 2</span><span style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.mute }}>  WINS EXPECTED</span></div>
        <div style={{ opacity: eo(f, tThirty, 8) }}><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 84, color: JX.ink }}>1 IN 30</span><span style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.mute }}>  TO WIN 5+</span></div>
        <div style={{ opacity: eo(f, tWon, 8) }}><span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 84, color: JX.gold }}>5</span><span style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.gold }}>  WON</span></div>
      </div>
      <Subs show={sub} ids={["38"]} texts={C38L.texts} clock={C38L} />
    </AbsoluteFill>
  );
};

/* ============================== [O3] is any of it real? a wall of games ==============================
 * Ref (frames opened): jxmy-graphs/videos/l38FEWdJnhg/graphs/g04_big-number_1-in-millions-odds-count-up (8:05-8:15):
 * the big number counts up while the picture behind it splits into a wall of small tiles, one per case, filling the frame.
 * Before (draft 9): 7.2 s of plain ground, then a counter in a box (clocked to the old voice; QA T4).
 * Ours: CLUTCH? and CHOKER? (the two labels from the line before) on "real", then on "went" a wall of 24,455 small tiles
 * fills row by row behind the count, and on "stakes" the question it is for.
 * Data: the 24,455 games of the L03 counter (major leagues, Worlds and MSI, Oracle's Elixir). */
const CO3L = voClock9(["O3"]);
export const LAB_O3_DUR = CO3L.dur + 20;
export const GamesWallLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CO3L;
  const tReal = wa(0, "real"), tWent = wa(0, "went"), tThou = wa(0, "thousands"), tStakes = wa(0, "stakes");
  const N = 24455, CELL = 9, COLS = 213, rowsAll = Math.ceil(N / COLS);
  const t = interpolate(f, [tWent, Math.max(tThou + 18, tStakes - 6)], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const n = Math.round(N * t), rows = (n / COLS);
  const qOut = 1 - eo(f, tWent, 8);
  return (
    <AbsoluteFill style={{ background: "#0E1013" }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <pattern id="o3cell" width={CELL} height={CELL} patternUnits="userSpaceOnUse"><rect x={0} y={0} width={CELL - 2} height={CELL - 2} fill="#535A64" /></pattern>
          <clipPath id="o3clip">
            <rect x={0} y={(1080 - rowsAll * CELL) / 2} width={1920} height={Math.floor(rows) * CELL} />
            <rect x={(1920 - COLS * CELL) / 2} y={(1080 - rowsAll * CELL) / 2 + Math.floor(rows) * CELL} width={(rows % 1) * COLS * CELL} height={CELL} />
          </clipPath>
        </defs>
        <rect x={(1920 - COLS * CELL) / 2} y={(1080 - rowsAll * CELL) / 2} width={COLS * CELL} height={rowsAll * CELL} fill="url(#o3cell)" clipPath="url(#o3clip)" opacity={1 - 0.45 * eo(f, tStakes, 10)} />
      </svg>
      {/* the two labels, questioned */}
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", gap: 120, opacity: qOut }}>
        {["CLUTCH", "CHOKER"].map((w, i) => (
          <div key={w} style={{ fontFamily: OSW, fontWeight: 700, fontSize: 190, color: i === 0 ? JX.ink : STEEL, opacity: back(f, i * 8, 10), transform: `rotate(${i ? 3 : -3}deg)` }}>
            {w}<span style={{ color: JX.gold, opacity: eo(f, tReal - 4, 6) }}>?</span>
          </div>))}
      </div>
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", opacity: eo(f, tWent, 6) }}>
        <div style={{ background: "#0E1013", padding: "10px 60px 18px", textAlign: "center", boxShadow: "0 0 0 2px #2A2E35" }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 220, lineHeight: 1, color: JX.ink, fontVariantNumeric: "tabular-nums" }}>{n.toLocaleString("en-GB")}</div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, letterSpacing: 4, color: JX.gold, lineHeight: 1.1 }}>PRO GAMES</div>
          <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 34, color: JX.ink, marginTop: 12, opacity: eo(f, tStakes, 8) }}>WHAT CHANGES WHEN THE STAKES GO UP?</div>
        </div>
      </div>
      <Subs show={sub} ids={["O3"]} texts={CO3L.texts} clock={CO3L} />
    </AbsoluteFill>
  );
};

/* ============================== [29] the penalty shootout, then the paper ==============================
 * Refs (frames opened): jxmy-graphs/style-sheets/court-diagram_p1.jpg (WyYOm44eQyI g08: the playing area drawn in thin
 * white lines on black, one object placed on it) for beat A; the paper card keeps the draft's own reference
 * (E-F0qcmdWRA x02: a citation page, then a push in on the key line while a marker sweeps it).
 * Before (draft 9): the paper sat 6 s before the researcher was named, and the push in cut its title off (QA T4, S1).
 * Ours: (A) a goal drawn from the penalty spot on "penalty shootout"; (B) on "Norwegian" the paper slides up over it, and
 * on "split" a gentler push that keeps the title on screen while the key line is marked. Ends on "When" (the L30 goal
 * graph takes the numbers). Paper: Jordet and Hartman 2008, Journal of Sport & Exercise Psychology. */
const C29L = voClock9(["29"]);
const L29_END = C29L.wa(0, "when");
export const LAB_29_DUR = L29_END + 6;
export const PenaltyCiteLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C29L;
  const tPen = wa(0, "penalty"), tLose = wa(0, "losing"), tNor = wa(0, "norwegian"), tSplit = wa(0, "split");
  const draw = io(f, 0, 30);
  const GX = 560, GY = 300, GW = 800, GH = 270;
  const up = io(f, tNor, 16);
  const push = io(f, tSplit - 6, 24), s = 1 + 0.14 * push, cy = 540 + 20 * push;
  const sweep = interpolate(f, [tSplit + 6, tSplit + 30], [0, 100], clamp);
  const SERIF = "Liberation Serif, Georgia, Times New Roman, serif", SANS = "Liberation Sans, Arial, Helvetica, sans-serif";
  return (
    <AbsoluteFill style={{ background: "#0E1013" }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: 1 - 0.7 * up }}>
        {/* goal, net lines, six-yard box, spot */}
        <path d={`M ${GX} ${GY + GH} V ${GY} H ${GX + GW} V ${GY + GH}`} fill="none" stroke="#E6E8EA" strokeWidth={10} strokeDasharray={2 * GH + GW} strokeDashoffset={(2 * GH + GW) * (1 - draw)} />
        {Array.from({ length: 13 }, (_, i) => <line key={"n" + i} x1={GX + (i + 1) * (GW / 14)} x2={GX + (i + 1) * (GW / 14)} y1={GY} y2={GY + GH} stroke="#4A4F57" strokeWidth={2} opacity={eo(f, 14, 12)} />)}
        {Array.from({ length: 4 }, (_, i) => <line key={"h" + i} x1={GX} x2={GX + GW} y1={GY + (i + 1) * (GH / 5)} y2={GY + (i + 1) * (GH / 5)} stroke="#4A4F57" strokeWidth={2} opacity={eo(f, 14, 12)} />)}
        <line x1={120} x2={1800} y1={GY + GH} y2={GY + GH} stroke="#8A9099" strokeWidth={4} opacity={draw} />
        <path d={`M ${GX - 260} ${GY + GH} L ${GX - 380} ${GY + GH + 200} H ${GX + GW + 380} L ${GX + GW + 260} ${GY + GH}`} fill="none" stroke="#8A9099" strokeWidth={4} opacity={eo(f, 10, 12)} />
        <ellipse cx={960} cy={GY + GH + 330} rx={16} ry={8} fill="#E6E8EA" opacity={eo(f, 16, 8)} />
        <circle cx={960} cy={GY + GH + 312} r={22} fill="#FFFFFF" stroke="#0E1013" strokeWidth={3} opacity={back(f, tPen, 10)} />
      </svg>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 90, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 110, color: JX.ink, opacity: back(f, tPen, 10) * (1 - up) }}>THE PENALTY SHOOTOUT</div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 960, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 40, color: JX.mute, opacity: eo(f, tLose, 8) * (1 - up) }}>WHAT THINKING ABOUT LOSING DOES TO YOU</div>
      {/* the paper */}
      <AbsoluteFill style={{ opacity: up, transform: `translateY(${(1 - up) * 300}px)` }}>
        <div style={{ position: "absolute", inset: 0, transformOrigin: "0 0", transform: `translate(${960 - 960 * s}px, ${540 - cy * s}px) scale(${s})` }}>
          <div style={{ position: "absolute", left: 360, top: 60, width: 1200, height: 1100, background: "#FFFFFF" }}>
            <div style={{ position: "absolute", left: 90, right: 90, top: 80, fontFamily: SANS, fontSize: 26, color: "#6B6B66" }}>Journal of Sport &amp; Exercise Psychology, 2008</div>
            <div style={{ position: "absolute", left: 90, right: 90, top: 140, fontFamily: SERIF, fontWeight: 700, fontSize: 54, lineHeight: 1.18, color: "#151515" }}>Avoidance motivation and choking under pressure in soccer penalty shootouts</div>
            <div style={{ position: "absolute", left: 90, right: 90, top: 330, fontFamily: SERIF, fontStyle: "italic", fontSize: 34, color: "#33332F" }}>Geir Jordet, Esther Hartman</div>
            <div style={{ position: "absolute", left: 90, right: 90, top: 400, height: 2, background: "#D5D5D0" }} />
            <div style={{ position: "absolute", left: 90, right: 90, top: 440, fontFamily: SERIF, fontSize: 44, lineHeight: 1.45, color: "#1E1E1C" }}>
              <span style={{ backgroundImage: `linear-gradient(90deg, ${JX.gold} ${sweep}%, transparent ${sweep}%)`, padding: "2px 4px" }}>“36 penalty shootouts and 359 kicks from 291 players”</span>
            </div>
          </div>
        </div>
      </AbsoluteFill>
      <Subs show={sub} ids={["29"]} texts={C29L.texts} clock={C29L} />
    </AbsoluteFill>
  );
};

/* ============================== [21n] has Chovy changed? home vs abroad ==============================
 * Refs (frames opened): jxmy-graphs/videos/WyYOm44eQyI/graphs/g06_line-chart_pace-by-year (a line by year on real axes,
 * the narrated stretch thick and in the accent, the last point labelled with its year and value) for the by-year line;
 * Rlyp8PLqFS0 g07 diverging bars with faces for the four mids.
 * Before (draft 9.1): no graph, a stand-in (GRAPH-DATA-AUDIT-9 F6).
 * Ours: (A) Chovy, knight's claim on "changed"; (B) on "Korea" two columns, IN THE LCK (still the best laner) and AT WORLDS
 * AND MSI (−1.8% on "two"); (C) on "Faker" the four mids' gold at 15 abroad minus home, Chovy the only one below, and the
 * by-year line of his lane abroad minus home, 2023 to 2026 thick on "worse".
 * Data: c8_graph_k2b_chovy_lane_abroad_vs_home_by_year.csv (lane_wpa abroad minus home: 2022 −1.5, 2023 +1.2, 2024 −1.8,
 * 2025 −2.9, 2026 −5.4; 14-32 games abroad a year); c8_graph_k2b_mids_lane_abroad_vs_home.csv (gold at 15, abroad minus
 * home: Faker +183, ShowMaker +171, Bdd +199, Chovy −192); overall −1.8 (−3.4 to 0.0) from GRAPH-DATA-AUDIT-9. */
const C21L = voClock9(["21n"]);
export const LAB_21N_DUR = C21L.dur + 20;
export const ChangedLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C21L;
  const tKnight = wa(0, "knight"), tChanged = wa(0, "changed"), tKorea = wa(0, "korea"), tBest = wa(0, "best"), tIntl = wa(0, "internationals"),
    tSkill = wa(0, "skill"), t23 = wa(0, "2023"), tSlip = wa(0, "slipped"), tWorse = wa(0, "worse"), tSecond = wa(0, "second"), tFaker = wa(0, "faker"), tShow = wa(0, "showmaker");
  // 9.2 (ay G1/G2): Skill rating, not gold at 15 (DRAFT92-DATA §1)
  if (f < tKorea) {
    return (
      <AbsoluteFill>
        <Concrete />
        <FaceDisc x={1150} y={500} d={420} src="chovy" name="Chovy" ring={JX.gold} o={eo(f, 0, 10)} />
        <FaceDisc x={520} y={500} d={240} src="knight-zhuo-ding" name="knight" o={back(f, tKnight, 10)} />
        <div style={{ position: "absolute", left: 420, width: 200, top: 650, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 48, color: JX.ink, opacity: eo(f, tKnight, 8) }}>KNIGHT</div>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: eo(f, tChanged - 4, 8) }}>
          <path d="M 660 500 H 900" stroke={JX.ink} strokeWidth={6} /><path d="M 880 484 L 906 500 L 880 516" stroke={JX.ink} strokeWidth={6} fill="none" />
        </svg>
        <div style={{ position: "absolute", left: 0, width: 1920, top: 800, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 110, color: JX.ink, opacity: back(f, tChanged, 10) }}>"CHANGED TOO MUCH"?</div>
        <Subs show={sub} ids={["21n"]} texts={C21L.texts} clock={C21L} />
      </AbsoluteFill>);
  }
  if (f < tSkill) {
    const R = eo(f, tIntl, 8);
    return (
      <AbsoluteFill>
        <Concrete />
        <BoxTitle t="HAS CHOVY CHANGED?" sub="AT HOME AND ABROAD" o={1} cx={960} y={36} />
        <div style={{ position: "absolute", left: 960, top: 230, width: 4, height: 720, background: "#3A3E45" }} />
        <div style={{ position: "absolute", left: 120, width: 760, top: 240, textAlign: "center" }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 80, color: JX.ink }}>IN THE LCK</div>
          <div style={{ display: "flex", justifyContent: "center", marginTop: 30 }}><Img src={staticFile("players/chovy.png")} style={{ width: 300, height: 300, borderRadius: "50%", objectFit: "cover", objectPosition: "50% 12%", border: `6px solid ${JX.gold}` }} /></div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.gold, marginTop: 30, opacity: back(f, tBest, 10) }}>STILL THE BEST LANER</div>
        </div>
        <div style={{ position: "absolute", left: 1040, width: 760, top: 240, textAlign: "center", opacity: R }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 80, color: JX.ink }}>AT WORLDS AND MSI</div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 200, color: JX.ink, lineHeight: 1.1, marginTop: 60 }}>?</div>
        </div>
        <Subs show={sub} ids={["21n"]} texts={C21L.texts} clock={C21L} />
      </AbsoluteFill>);
  }
  const Y: [number, number][] = [[2023, 0.15], [2024, -0.05], [2025, -0.16], [2026, -0.30]];
  const LX0 = 1060, LX1 = 1780, LY0 = 300, LY1 = 820, lo = -0.4, hi = 0.2;
  const lx = (yr: number) => LX0 + ((yr - 2023) / 3) * (LX1 - LX0), ly = (v: number) => LY0 + ((hi - v) / (hi - lo)) * (LY1 - LY0);
  const lineO = eo(f, tSkill, 8), draw = io(f, t23, 30), thick = io(f, tSlip, 24);
  const pts = Y.map(([yr, v]) => `${lx(yr)},${ly(v)}`).join(" ");
  const len = Y.slice(1).reduce((acc, [yr, v], i) => acc + Math.hypot(lx(yr) - lx(Y[i][0]), ly(v) - ly(Y[i][1])), 0);
  const fm = (v: number) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(2)}`;
  const RK: [string, string, number, boolean][] = [["KNIGHT", "knight-zhuo-ding", 0.83, false], ["CHOVY", "chovy", 0.68, true]];
  const GAPS: [string, string, number, number][] = [["SHOWMAKER", "showmaker", 0.46, tShow], ["FAKER", "faker", 0.28, tFaker], ["CHOVY", "chovy", -0.11, tFaker]];
  const ZX = 470, SC = 600;
  return (
    <AbsoluteFill>
      <Concrete />
      {/* left: rank abroad, then the others' gaps */}
      <div style={{ position: "absolute", left: 100, top: 70, opacity: eo(f, tSecond, 8), fontFamily: OSW, fontWeight: 700, fontSize: 48, color: JX.ink }}>{f < tFaker ? "BEST MIDS AT INTERNATIONALS" : "ABROAD MINUS HOME"}</div>
      <div style={{ position: "absolute", left: 100, top: 130, opacity: eo(f, tSecond, 8), fontFamily: INTER, fontWeight: 700, fontSize: 26, color: JX.mute }}>{f < tFaker ? "SKILL RATING, 2022-26, 16 MIDS" : "SKILL RATING, 2022-26"}</div>
      {f < tFaker ? RK.map(([n, src, v, isC], i) => {
        const o = eo(f, tSecond + i * 6, 8), y = 280 + i * 190;
        return (
          <div key={n} style={{ opacity: o }}>
            <div style={{ position: "absolute", left: 100, top: y + 20, fontFamily: OSW, fontWeight: 700, fontSize: 64, color: isC ? JX.gold : JX.mute }}>{i + 1}</div>
            <FaceDisc x={230} y={y + 60} d={110} src={src} name={n} ring={isC ? JX.gold : "#3A3D42"} />
            <div style={{ position: "absolute", left: 300, top: y + 30, width: v * 600 * o, height: 60, background: isC ? JX.gold : "#5A6068" }} />
            <div style={{ position: "absolute", left: 300, top: y - 12, fontFamily: INTER, fontWeight: 800, fontSize: 26, color: isC ? JX.gold : JX.ink }}>{n} · {v.toFixed(2)}</div>
          </div>);
      }) : GAPS.map(([n, src, v, t], i) => {
        const o = eo(f, t, 8), g = io(f, t, 16), y = 260 + i * 170, w = Math.abs(v) * SC * g, isC = n === "CHOVY";
        return (
          <div key={n} style={{ opacity: o }}>
            <div style={{ position: "absolute", left: v >= 0 ? ZX : ZX - w, top: y + 20, width: w, height: 70, background: isC ? JX.gold : "#BFC3C9" }} />
            <div style={{ position: "absolute", left: v >= 0 ? ZX + w + 14 : ZX - w - 150, top: y + 30, width: 136, textAlign: v >= 0 ? "left" : "right", fontFamily: OSW, fontWeight: 700, fontSize: 44, color: isC ? JX.gold : JX.ink }}>{fm(v)}</div>
            <FaceDisc x={v >= 0 ? ZX - 70 : ZX + 70} y={y + 55} d={100} src={src} name={n} ring={isC ? JX.gold : "#3A3D42"} />
            <div style={{ position: "absolute", left: v >= 0 ? ZX - 330 : ZX + 140, top: y + 36, width: 180, textAlign: v >= 0 ? "right" : "left", fontFamily: INTER, fontWeight: 800, fontSize: 26, color: isC ? JX.gold : JX.ink }}>{n}</div>
          </div>);
      })}
      {f >= tFaker && <div style={{ position: "absolute", left: ZX - 2, top: 250, width: 4, height: 520, background: "#8A9099" }} />}
      {/* right: by-year line */}
      <div style={{ position: "absolute", left: LX0, top: 70, opacity: lineO, fontFamily: OSW, fontWeight: 700, fontSize: 48, color: JX.ink }}>CHOVY ABROAD MINUS LCK</div>
      <div style={{ position: "absolute", left: LX0, top: 130, opacity: lineO, fontFamily: INTER, fontWeight: 700, fontSize: 26, color: JX.mute }}>SKILL RATING, BY YEAR</div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: lineO }}>
        {[0.2, 0, -0.2, -0.4].map((v) => (<g key={v}><line x1={LX0} x2={LX1} y1={ly(v)} y2={ly(v)} stroke={v === 0 ? "#BFC3C9" : "rgba(255,255,255,0.1)"} strokeWidth={v === 0 ? 3 : 2} />
          <text x={LX0 - 14} y={ly(v) + 9} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={26} fill={JX.mute}>{v === 0 ? "0" : fm(v).replace(/0$/, "")}</text></g>))}
        <text x={LX1} y={ly(0) - 14} textAnchor="end" fontFamily={INTER} fontWeight={800} fontSize={24} fill={JX.mute}>BETTER ABROAD ▲</text>
        {Y.map(([yr]) => <text key={yr} x={lx(yr)} y={LY1 + 50} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={26} fill={JX.mute}>{yr}</text>)}
        <polyline points={pts} fill="none" stroke={thick > 0.5 ? JX.gold : "#E6E8EA"} strokeWidth={5 + 6 * thick} strokeDasharray={len + 200} strokeDashoffset={(len + 200) * (1 - draw)} strokeLinejoin="round" strokeLinecap="round" />
        {Y.map(([yr, v], i) => <circle key={yr} cx={lx(yr)} cy={ly(v)} r={11} fill={thick > 0.5 ? JX.gold : "#E6E8EA"} opacity={eo(f, t23 + i * 9, 6)} />)}
      </svg>
      <div style={{ position: "absolute", left: lx(2023) + 14, top: ly(0.15) - 66, width: 140, textAlign: "left", opacity: eo(f, t23, 8), fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.ink }}>+0.15</div>
      <div style={{ position: "absolute", left: lx(2026) - 120, top: ly(-0.3) + 24, width: 240, textAlign: "center", opacity: eo(f, tWorse, 8), fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.gold }}>−0.30</div>
      <Subs show={sub} ids={["21n"]} texts={C21L.texts} clock={C21L} />
    </AbsoluteFill>
  );
};

/* ============================== [53w] stayed vs switched: the regret study ==============================
 * Ref (frames opened): jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g13_head-to-head_ceiling-vs-floor-raising-bad-to-great
 * (two sides of the frame, each a big stacked word block, the verdict word added to one side when it is said).
 * Before (draft 9.1): no graphic for this line (missing).
 * Ours: KAHNEMAN AND TVERSKY on their names; two investors, STAYED and SWITCHED, the same loss under each on "same";
 * on "worse" SWITCHED gets FEELS WORSE in gold. On "comfort" the two sides become COMFORT PICK (JUST A LOSS) and NEW PICK
 * (YOUR FAULT), and the closing line lands on "regret" and "wins".
 * Source: Kahneman and Tversky, "The Psychology of Preferences", Scientific American, January 1982 (the two investors
 * question; nearly all people answered the one who switched). No number is shown because none is said. */
const C53L = voClock9(["53w"]);
export const LAB_53W_DUR = C53L.dur + 20;
export const RegretLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C53L;
  const tKah = wa(0, "kahneman"), tTwo = wa(0, "two", 2), tSame = wa(0, "same"), tStuck = wa(0, "stuck"), tSwitched = wa(0, "switched"), tWorse = wa(0, "worse"),
    tComfort = wa(0, "comfort", 2), tNew = wa(0, "new"), tFault = wa(0, "fault"), tRegret = wa(0, "regret"), tWins = wa(0, "wins");
  const lg = eo(f, tComfort, 10); // league mapping
  const Side: React.FC<{ x: number; a: string; ph: string; b: string; aT: number; cap: string; capT: number; capCol: string; verdict?: string; vT?: number; lit: number }> = ({ x, a, ph, b, aT, cap, capT, capCol, verdict, vT = 0, lit }) => (
    <div style={{ position: "absolute", left: x, width: 760, top: 250, textAlign: "center" }}>
      <div style={{ position: "relative", height: 150 }}>
        <div style={{ position: "absolute", inset: 0, fontFamily: OSW, fontWeight: 700, fontSize: 110, lineHeight: 1.2, color: JX.mute, opacity: eo(f, tTwo, 8) * (1 - eo(f, aT, 6)) }}>{ph}</div>
        <div style={{ position: "absolute", inset: 0, fontFamily: OSW, fontWeight: 700, fontSize: 140, lineHeight: 1, color: lit > 0.5 ? JX.gold : JX.ink, opacity: back(f, aT, 10) * (1 - lg) }}>{a}</div>
        <div style={{ position: "absolute", inset: 0, fontFamily: OSW, fontWeight: 700, fontSize: 120, lineHeight: 1.1, color: lit > 0.5 ? JX.gold : JX.ink, opacity: lg }}>{b}</div>
      </div>
      <div style={{ margin: "40px auto 0", width: 460, height: 60, background: "#5A6068", opacity: eo(f, tSame, 8) * (1 - lg), transform: `scaleX(${io(f, tSame, 16)})` }} />
      <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 32, color: JX.mute, marginTop: 14, opacity: eo(f, tSame, 8) * (1 - lg) }}>SAME LOSS</div>
      {verdict && <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 96, color: JX.gold, marginTop: 20, opacity: back(f, vT, 10) * (1 - lg) }}>{verdict}</div>}
      <div style={{ position: "absolute", left: 0, right: 0, top: 210, fontFamily: OSW, fontWeight: 700, fontSize: 150, color: capCol, opacity: back(f, capT, 10) * lg }}>{cap}</div>
    </div>);
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 60, textAlign: "center", opacity: eo(f, tKah, 8) * (1 - lg) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 72, color: JX.ink, letterSpacing: 2 }}>KAHNEMAN AND TVERSKY</div>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 32, color: JX.mute, opacity: eo(f, tTwo, 8) }}>TWO INVESTORS, THE SAME LOSS: WHO FEELS WORSE?</div>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 400, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 160, color: JX.ink, opacity: back(f, 0, 10) * (1 - eo(f, tKah - 4, 8)) }}>WHY GO COMFORT?</div>
      <div style={{ position: "absolute", left: 958, top: 250, width: 4, height: 600, background: "#3A3E45", opacity: eo(f, tTwo, 8) }} />
      <Side x={140} ph="INVESTOR 1" a="STAYED" b="COMFORT PICK" aT={tStuck} cap="JUST A LOSS" capT={tComfort + 6} capCol={JX.ink} lit={0} />
      <Side x={1020} ph="INVESTOR 2" a="SWITCHED" b="NEW PICK" aT={tSwitched} cap="YOUR FAULT" capT={tFault} capCol={JX.gold} verdict="FEELS WORSE" vT={tWorse} lit={eo(f, tWorse, 8) * (1 - lg) + eo(f, tNew, 8) * lg} />
      <div style={{ position: "absolute", left: 0, width: 1920, top: 880, textAlign: "center" }}>
        <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink, opacity: eo(f, tRegret, 8) }}>COMFORT TO AVOID REGRET, </span>
        <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.mute, opacity: eo(f, tWins, 8) }}>NOT BECAUSE IT WINS MORE</span>
      </div>
      <Subs show={sub} ids={["53w"]} texts={C53L.texts} clock={C53L} />
    </AbsoluteFill>
  );
};

/* ======================================= batch 4: the empty openings =======================================
 * QA-REPORT T4 (draft 9) flagged these clips for a title over an empty graph for 3.5-5.5 s while ay talks. Each lab
 * version puts something said on screen from the first word. */

/* [F2] the deciders myth. Refs (frames opened): jxmy-graphs/videos/NKrTSqZXOI8/graphs/g02_text-explainer_how-to-win-a-game-
 * options (a heading with a colon, the answer written under it, the options in a row below) and
 * Rlyp8PLqFS0/graphs/g08_unit-chart_silhouettes-filter-to-two-way-players (a row of white silhouettes, some filtered out).
 * Before (draft 9): a four-row table, title and two headers alone for 3.5 s, then one row for 20 s (graph-lab/before/F2.jpg).
 * Ours: THE MYTH heading, the three claims written on their words, the third ticked TRUE SINCE FEARLESS; then ten
 * players per game as silhouettes, three lit in game 5 and 1.8 in game 1; then three bar pairs, game 1 vs game 5.
 * Data: analysis/models-v3/c18_deciders.json, a_game1_vs_decider_same_series, "best of five, fearless 2025-26" (85 series):
 *  players on a champion they'd played 0-4 times 1.847 -> 3.0; minutes 32.9 -> 33.0; kills a minute 0.839 -> 0.822;
 *  gold gap at 15 (size) 1,396 -> 1,889. */
const CF2L = voClock9(["F2"]);
export const LAB_F2_DUR = CF2L.dur + 20;
const Person: React.FC<{ x: number; y: number; h: number; fill: number; col: string; o?: number }> = ({ x, y, h, fill, col, o = 1 }) => {
  const id = `p${Math.round(x)}_${Math.round(y)}`;
  const s = h / 150;
  return (
    <svg width={90 * s} height={h} viewBox="0 0 90 150" style={{ position: "absolute", left: x, top: y, opacity: o, overflow: "visible" }}>
      <defs><clipPath id={id}><rect x={0} y={0} width={90 * fill} height={150} /></clipPath></defs>
      <g fill="#3C4148"><circle cx={45} cy={26} r={22} /><path d="M8 150 L8 92 Q8 56 45 56 Q82 56 82 92 L82 150 Z" /></g>
      <g fill={col} clipPath={`url(#${id})`}><circle cx={45} cy={26} r={22} /><path d="M8 150 L8 92 Q8 56 45 56 Q82 56 82 92 L82 150 Z" /></g>
    </svg>);
};
export const DecidersLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CF2L;
  const tDec = wa(0, "deciding"), tThree = wa(0, "three"), tFive = wa(0, "five"), tSafer = wa(0, "safer"), tLonger = wa(0, "longer"),
    tChamp = wa(0, "champions"), tTrue = wa(0, "true"), tIn = wa(0, "in", 1), tThree2 = wa(0, "three", 2), tFour = wa(0, "four"), tTwo = wa(0, "two"),
    tComp = wa(0, "compared"), tOne = wa(0, "one", 2), tSame = wa(0, "same"), tNoLonger = wa(0, "longer", 2), tKills = wa(0, "kills"), tGold = wa(0, "gold"), tBig = wa(0, "bigger");
  if (f < tIn) {
    const Claim: React.FC<{ t: string; at: number; x: number; y: number; size?: number }> = ({ t, at, x, y, size = 130 }) => (
      <div style={{ position: "absolute", left: x, top: y, fontFamily: OSW, fontWeight: 700, fontSize: size, lineHeight: 1, color: JX.ink, opacity: eo(f, at, 6), transform: `translateX(${(1 - eo(f, at, 8)) * -24}px)` }}>{t}</div>);
    return (
      <AbsoluteFill>
        <Concrete />
        <div style={{ position: "absolute", left: 160, top: 70, fontFamily: OSW, fontWeight: 700, fontSize: 90, letterSpacing: 2, color: JX.mute, opacity: back(f, 0, 10) }}>THE MYTH ABOUT</div>
        <div style={{ position: "absolute", left: 160, top: 170, fontFamily: OSW, fontWeight: 700, fontSize: 150, lineHeight: 1, color: JX.ink, opacity: back(f, tDec, 10) }}>DECIDING GAMES</div>
        <div style={{ position: "absolute", left: 160, top: 345, display: "flex", gap: 20 }}>
          {[["GAME 3 OF 3", tThree], ["GAME 5 OF 5", tFive]].map(([t, a]) => (
            <div key={t as string} style={{ opacity: eo(f, a as number, 6), border: "3px solid #6A7078", padding: "6px 24px", fontFamily: OSW, fontWeight: 600, fontSize: 46, color: JX.ink }}>{t}</div>))}
        </div>
        <Claim t="SAFER" at={tSafer} x={160} y={480} />
        <Claim t="LONGER" at={tLonger} x={620} y={480} />
        <Claim t="PLAYERS ON CHAMPIONS THEY BARELY KNOW" at={tChamp} x={160} y={660} size={86} />
        <div style={{ position: "absolute", left: 160, top: 800, display: "flex", alignItems: "center", gap: 20, opacity: back(f, tTrue, 10) }}>
          <svg width={70} height={70}><circle cx={35} cy={35} r={33} fill={JX.gold} /><path d="M19 36 L31 48 L53 23" fill="none" stroke={JX.dark} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" /></svg>
          <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 70, color: JX.gold }}>TRUE SINCE FEARLESS</span></div>
        <Subs show={sub} ids={["F2"]} texts={CF2L.texts} clock={CF2L} />
      </AbsoluteFill>);
  }
  if (f < tComp) {
    const row = (y: number, label: string, at: number, lit: number, litAt: number, col: string, val: string) => (
      <>
        <div style={{ position: "absolute", left: 100, top: y + 60, width: 260, fontFamily: OSW, fontWeight: 700, fontSize: 64, color: col === JX.gold ? JX.gold : JX.ink, opacity: eo(f, at, 6) }}>{label}</div>
        {Array.from({ length: 10 }, (_, i) => {
          const x = 380 + i * 116 + (i >= 5 ? 50 : 0);
          const fill = Math.max(0, Math.min(1, lit - i)) * io(f, litAt + i * 4, 10);
          return <Person key={i} x={x} y={y} h={200} fill={fill} col={col} o={eo(f, at + i, 6)} />;
        })}
        <div style={{ position: "absolute", left: 1610, top: y + 30, fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 1, color: col, opacity: back(f, litAt + 10, 10) }}>{val}</div>
      </>);
    return (
      <AbsoluteFill>
        <Concrete />
        <BoxTitle t="ON A CHAMPION THEY'VE PLAYED 4 TIMES OR FEWER" o={eo(f, tFour - 4, 8)} cx={960} y={36} />
        {row(230, "GAME 5", tIn, 3.0, tThree2, JX.gold, "3.0")}
        {row(620, "GAME 1", tTwo - 8, 1.85, tTwo, "#D8DCE0", "1.8")}
        <div style={{ position: "absolute", left: 380, top: 470, width: 1210, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 36, color: JX.mute, opacity: eo(f, tThree2 + 12, 8) }}>OF THE TEN PLAYERS IN THE GAME</div>
        <Subs show={sub} ids={["F2"]} texts={CF2L.texts} clock={CF2L} />
      </AbsoluteFill>);
  }
  const ROWS: { s: string; a: number; b: number; la: string; lb: string; at: number; hot: boolean }[] = [
    { s: "MINUTES", a: 32.9, b: 33.0, la: "32.9", lb: "33.0", at: tNoLonger, hot: false },
    { s: "KILLS A MINUTE", a: 0.839, b: 0.822, la: "0.84", lb: "0.82", at: tKills, hot: false },
    { s: "GOLD GAP AT 15", a: 1396, b: 1889, la: "1,396", lb: "1,889", at: tGold, hot: true },
  ];
  const X0 = 560, W = 900;
  return (
    <AbsoluteFill>
      <Concrete />
      <BoxTitle t="GAME 1 VS GAME 5, SAME SERIES" o={eo(f, tComp, 8)} cx={960} y={36} />
      <div style={{ position: "absolute", left: X0, top: 190, display: "flex", gap: 40, opacity: eo(f, tSame, 8), fontFamily: INTER, fontWeight: 800, fontSize: 30 }}>
        <span style={{ color: "#8A9099" }}>■ GAME 1</span><span style={{ color: "#E6E8EA" }}>■ GAME 5</span></div>
      {ROWS.map((r, i) => {
        const y = 290 + i * 240, m = Math.max(r.a, r.b), t1 = tOne + 8 + i * 6, g1 = io(f, t1, 16), g = io(f, r.at, 16), hot = r.hot ? eo(f, tBig, 8) : 0;
        return (
          <div key={r.s} style={{ opacity: eo(f, t1, 6) }}>
            <div style={{ position: "absolute", left: 100, top: y + 30, width: 430, textAlign: "right", fontFamily: OSW, fontWeight: 700, fontSize: 52, lineHeight: 1.05, color: JX.ink }}>{r.s}</div>
            <div style={{ position: "absolute", left: X0, top: y, width: (r.a / m) * W * g1, height: 70, background: "#5A6068" }} />
            <div style={{ position: "absolute", left: X0 + (r.a / m) * W * g1 + 16, top: y + 6, opacity: g1, fontFamily: OSW, fontWeight: 700, fontSize: 50, color: JX.ink }}>{r.la}</div>
            <div style={{ position: "absolute", left: X0, top: y + 84, width: (r.b / m) * W * g, height: 70, background: hot > 0.5 ? JX.gold : "#E6E8EA" }} />
            <div style={{ position: "absolute", left: X0 + (r.b / m) * W * g + 16, top: y + 90, opacity: g, fontFamily: OSW, fontWeight: 700, fontSize: 50, color: hot > 0.5 ? JX.gold : JX.ink }}>{r.lb}</div>
          </div>);
      })}
      <Subs show={sub} ids={["F2"]} texts={CF2L.texts} clock={CF2L} />
    </AbsoluteFill>
  );
};

/* [8c] every best of five Chovy has played. Ref (frames opened): jxmy-graphs/videos/E-F0qcmdWRA/graphs/g08_unit-chart_7-
 * footers-faces-grid-greyout-to-icons (10:55 the whole grid is on screen at once under a one-line title; 11:05 the units
 * that fail the test grey out, the rest stay lit).
 * Before (draft 9): title over an empty frame for 5.2 s, then green and red squares with a score in each (84 text blocks,
 * four labels under 28 px; graph-lab/before/8c.jpg).
 * Ours: A CHOKER? beside his face on "choker"; on "every" all 75 cells pop in; on "Elo" each fills to its Elo chance; on
 * "won" the wins turn solid and the losses grey out (the ref's greyout); EXPECTED 50.7 and WON 50 (gold) on their words.
 * Data: src/data/chovy_series.json (75 series, 50 won, Elo chances sum to 50.66). */
const S8C = SER8C as { w: number; p: number }[];
const C8CL = voClock9(["8c"]);
export const LAB_8C_DUR = C8CL.dur + 20;
export const ChovyUnitLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C8CL;
  const tCh = wa(0, "choker"), tEvery = wa(0, "every"), tSev = wa(0, "seventy"), tElo = wa(0, "elo"), tLikely = wa(0, "likely"), tExp = wa(0, "expected"), tWon = wa(0, "won"), tFifty = wa(0, "fifty", 2);
  const mv = io(f, tEvery - 6, 16); // face moves from centre to the panel
  const fx = interpolate(mv, [0, 1], [760, 1620]), fy = interpolate(mv, [0, 1], [470, 300]), fd = interpolate(mv, [0, 1], [320, 190]);
  const COLS = 15, CELL = 66, GAPX = 12, GX = 110, GY = 260, RP = 104;
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 980, top: 390, fontFamily: OSW, fontWeight: 700, fontSize: 150, color: JX.ink, opacity: back(f, tCh, 10) * (1 - mv) }}>A CHOKER?</div>
      <BoxTitle t="EVERY BEST OF FIVE CHOVY HAS PLAYED ON STAGE" o={eo(f, tEvery, 8)} cx={960} y={36} />
      {S8C.map((s, i) => {
        const c = i % COLS, r = Math.floor(i / COLS);
        const pop = back(f, tEvery + i * 0.5, 8), fillT = io(f, tElo + i * 0.5, 12), res = io(f, tWon + c * 1.2, 8);
        const lvl = interpolate(fillT, [0, 1], [io(f, tEvery + 10 + i * 0.4, 10), s.p]);
        const x = GX + c * (CELL + GAPX), y = GY + r * RP;
        return (
          <div key={i} style={{ position: "absolute", left: x, top: y, width: CELL, height: CELL, transform: `scale(${pop})`, borderRadius: 8, overflow: "hidden",
            border: `3px solid ${s.w || res < 0.5 ? "#6A7078" : "#3A3E45"}`, boxSizing: "border-box", background: "#1E2024" }}>
            <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: `${100 * (lvl + (s.w ? 1 - lvl : -lvl) * res)}%`, background: s.w ? (res > 0.5 ? "#E6E8EA" : "#7C8590") : "#7C8590" }} />
          </div>);
      })}
      <div style={{ position: "absolute", left: GX, top: GY + 5 * RP + 10, display: "flex", gap: 40, fontFamily: INTER, fontWeight: 800, fontSize: 30 }}>
        <span style={{ color: JX.ink, opacity: eo(f, tLikely, 8) * (1 - eo(f, tWon, 6)) }}>FILL = HOW LIKELY HIS TEAM WAS TO WIN, BY ELO</span>
      </div>
      <div style={{ position: "absolute", left: GX, top: GY + 5 * RP + 10, display: "flex", gap: 40, fontFamily: INTER, fontWeight: 800, fontSize: 30, opacity: eo(f, tWon, 8) }}>
        <span style={{ color: "#E6E8EA" }}>■ WON</span><span style={{ color: "#6A7078" }}>□ LOST</span></div>
      <FaceDisc x={fx} y={fy} d={fd} src="chovy" name="Chovy" ring={JX.gold} />
      <div style={{ position: "absolute", left: 1420, width: 400, top: 410, textAlign: "center", opacity: eo(f, tSev, 8) }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.ink }}>75 SERIES</div></div>
      <div style={{ position: "absolute", left: 1420, width: 400, top: 530, textAlign: "center", opacity: eo(f, tExp, 8) }}>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.mute }}>ELO EXPECTED</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 120, lineHeight: 1.05, color: JX.ink }}>50.7</div></div>
      <div style={{ position: "absolute", left: 1420, width: 400, top: 740, textAlign: "center", opacity: eo(f, tFifty, 8) }}>
        <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.mute }}>HE WON</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 120, lineHeight: 1.05, color: JX.gold }}>50</div></div>
      <Subs show={sub} ids={["8c"]} texts={C8CL.texts} clock={C8CL} />
    </AbsoluteFill>
  );
};

/* [U1] underdogs with nothing to lose. Ref (frames opened): jxmy-graphs/videos/eatF7QHwga4/graphs/g09_dot-plot_teams-with-
 * without-star-build (8:53.75 every dot sits on one flat line under the title; 8:56-8:58 the dots slide to their values).
 * Before (draft 9): the title alone for 5 s, then three rows of typed numbers (graph-lab/before/U1.jpg).
 * Ours: the question in big type from "underdogs"; then one 30-50% scale, a row per situation: the underdog dot starts on
 * the flat line at the left and slides to its value on the number, Elo's ring lands on "Elo says". Rings sit on the dots.
 * Data: analysis/models-v3/c4_underdogs.json: finals won 40.5%, Elo 40.2%; Worlds and MSI knockouts 38.1 vs 38.1; game
 * fives 43.2 vs 43.2 (labels as spoken: 40, 38, 43). */
const CU1L = voClock9(["U1"]);
export const LAB_U1_DUR = CU1L.dur + 20;
export const UnderdogDotLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CU1L;
  const tNoth = wa(0, "nothing"), tIn = wa(0, "in", 1);
  const q = io(f, tIn - 4, 14);
  const X0 = 700, X1 = 1760, vx = (v: number) => X0 + ((v - 30) / 20) * (X1 - X0);
  const R = [
    { n: "FINALS", won: 40.5, elo: 40.2, lw: "40.5%", le: "40%", tn: wa(0, "finals"), tw: wa(0, "forty"), te: wa(0, "says") },
    { n: "WORLDS AND MSI KNOCKOUTS", won: 38.1, elo: 38.1, lw: "38%", le: "38%", tn: wa(0, "knockouts"), tw: wa(0, "thirty"), te: wa(0, "exactly") },
    { n: "GAME FIVES", won: 43.2, elo: 43.2, lw: "43%", le: "43%", tn: wa(0, "fives"), tw: wa(0, "forty", 3), te: wa(0, "exactly", 2) },
  ];
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, width: 1920, top: interpolate(q, [0, 1], [300, 40]), textAlign: "center", transform: `scale(${1 - 0.55 * q})`, transformOrigin: "50% 0" }}>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 1.05, color: JX.ink, opacity: back(f, wa(0, "checked"), 10) }}>DO UNDERDOGS PLAY BETTER</div>
        <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 130, lineHeight: 1.05, color: JX.gold, opacity: back(f, tNoth, 10) }}>WITH NOTHING TO LOSE?</div>
      </div>
      <div style={{ position: "absolute", left: X0, top: 240, display: "flex", gap: 44, opacity: q, fontFamily: INTER, fontWeight: 800, fontSize: 30, alignItems: "center" }}>
        <span style={{ display: "flex", alignItems: "center", gap: 12, color: JX.ink }}><span style={{ width: 30, height: 30, borderRadius: "50%", background: JX.gold, display: "inline-block" }} />UNDERDOGS WON</span>
        <span style={{ display: "flex", alignItems: "center", gap: 12, color: JX.ink }}><span style={{ width: 38, height: 38, borderRadius: "50%", border: "5px solid #E6E8EA", boxSizing: "border-box", display: "inline-block" }} />ELO SAID</span>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: q }}>
        {[30, 35, 40, 45, 50].map((v) => (<g key={v}><line x1={vx(v)} x2={vx(v)} y1={320} y2={930} stroke="rgba(255,255,255,0.12)" strokeWidth={2} />
          <text x={vx(v)} y={980} textAnchor="middle" fontFamily={INTER} fontWeight={700} fontSize={30} fill={JX.mute}>{v}%</text></g>))}
      </svg>
      {R.map((r, i) => {
        const y = 400 + i * 220, slide = io(f, r.tw, 18), x = interpolate(slide, [0, 1], [X0, vx(r.won)]), ring = back(f, r.te, 10);
        return (
          <div key={r.n} style={{ opacity: q }}>
            <div style={{ position: "absolute", left: X0, top: y - 2, width: X1 - X0, height: 4, background: "rgba(255,255,255,0.25)" }} />
            <div style={{ position: "absolute", left: 60, top: y - 38, width: 600, textAlign: "right", fontFamily: OSW, fontWeight: 700, fontSize: 52, lineHeight: 1.05, color: JX.ink, opacity: eo(f, r.tn, 8) }}>{r.n}</div>
            <div style={{ position: "absolute", left: x - 26, top: y - 26, width: 52, height: 52, borderRadius: "50%", background: JX.gold, opacity: eo(f, r.tn, 8) }} />
            <div style={{ position: "absolute", left: x - 100, width: 200, top: y - 118, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 52, color: JX.gold, opacity: eo(f, r.tw + 12, 8) }}>{r.lw}</div>
            <div style={{ position: "absolute", left: vx(r.elo) - 42, top: y - 42, width: 84, height: 84, borderRadius: "50%", border: "7px solid #E6E8EA", boxSizing: "border-box", transform: `scale(${ring})` }} />
            <div style={{ position: "absolute", left: vx(r.elo) - 160, width: 320, top: y + 50, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 32, color: JX.ink, opacity: eo(f, r.te, 8) }}>ELO SAID {r.le}</div>
          </div>);
      })}
      <Subs show={sub} ids={["U1"]} texts={CU1L.texts} clock={CU1L} />
    </AbsoluteFill>
  );
};

/* [R6a] rank going into Worlds, then where they placed. Ref: same as draft 9 (jxmy-graphs/videos/eatF7QHwga4 g14 bump chart,
 * a row per period, logos at their rank); the flip to the placings is ay's liked idea (draft 6 note 25).
 * Before (draft 9, clocked to the draft 6 voice): the empty rank grid for 5.5 s (graph-lab/before/R6a.jpg).
 * Ours: on voClock9. "they" (T1 and Gen.G, from R6) are on screen big at frame 0; on "ranked" they shrink away as the
 * five Worlds rows sweep in; Gen.G lands on "Gen.G", T1 on "fifth"; on "still" every logo slides to where the team
 * placed and T1's three titles light gold. No subtitle line (ay 1 Dec: no method lines).
 * Data: analysis/draft6/favourite.json (Elo rank on the day each Worlds started) + Leaguepedia final standings. */
const CR6L = voClock9(["R6a"]);
export const LAB_R6A_DUR = CR6L.dur + 20;
const WR9 = [{ y: 2022, g: 1, t: 6, gp: 3.5, tp: 2, won: false }, { y: 2023, g: 2, t: 8, gp: 6.5, tp: 1, won: true }, { y: 2024, g: 1, t: 10, gp: 3.5, tp: 1, won: true },
  { y: 2025, g: 1, t: 5, gp: 3.5, tp: 1, won: true }, { y: 2026, g: 1, t: 6, gp: 2, tp: 3.5, won: false }];
export const WorldsRankLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CR6L;
  const tRank = wa(0, "ranked"), tG = wa(0, "gen.g"), tT = wa(0, "fifth"), tStill = wa(0, "still"), tWon = wa(0, "three");
  const big = io(f, tRank - 2, 14);
  const flip = eo(f, tStill, 12);
  const RX = (r: number) => 420 + (r - 1) * 140, Y0 = 250, RH = 140;
  const L = (src: string, x: number, y: number, s: number, o: number) => (
    <Img src={staticFile(`logos/${src}`)} style={{ position: "absolute", left: x - s / 2, top: y - s / 2, width: s, height: s, objectFit: "contain", opacity: o }} />);
  return (
    <AbsoluteFill>
      <Concrete />
      {L("T1.png", interpolate(big, [0, 1], [640, 300]), interpolate(big, [0, 1], [500, 900]), 300 * (1 - 0.7 * big), (1 - big) * eo(f, 0, 6))}
      {L("GenG.png", interpolate(big, [0, 1], [1280, 300]), interpolate(big, [0, 1], [500, 900]), 300 * (1 - 0.7 * big), (1 - big) * eo(f, 0, 6))}
      <BoxTitle t="RANK GOING INTO WORLDS" o={eo(f, tRank, 8) * (1 - flip)} cx={960} y={36} />
      <BoxTitle t="WHERE THEY PLACED AT WORLDS" o={flip} cx={960} y={36} />
      {Array.from({ length: 10 }, (_, i) => (
        <div key={i} style={{ position: "absolute", left: RX(i + 1) - 60, width: 120, top: 170, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.mute, opacity: eo(f, tRank + 4, 8) * (1 - flip) }}>#{i + 1}</div>))}
      {[{ p: 1, t: "1ST" }, { p: 2, t: "2ND" }, { p: 3.5, t: "3RD-4TH" }, { p: 6.5, t: "5TH-8TH" }].map((c) => (
        <div key={c.t} style={{ position: "absolute", left: RX(c.p) - 100, width: 200, top: 170, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 40, color: JX.mute, opacity: flip }}>{c.t}</div>))}
      {WR9.map((r, i) => {
        const y = Y0 + i * RH, sw = io(f, tRank + 2 + i * 3, 12), m = io(f, tStill + 6 + i * 5, 22), lit = r.won ? eo(f, tWon + i * 3, 8) : 0;
        return (
          <React.Fragment key={r.y}>
            <div style={{ position: "absolute", left: 120, top: y, width: 1700 * sw, height: RH - 20, borderRadius: 14, background: "rgba(255,255,255,0.05)", border: `3px solid rgba(226,174,58,${lit})`, boxSizing: "border-box" }} />
            <div style={{ position: "absolute", left: 150, top: y + 22, fontFamily: OSW, fontWeight: 700, fontSize: 60, color: JX.ink, opacity: sw }}>{r.y}</div>
            {L("GenG.png", RX(r.g + (r.gp - r.g) * m), y + (RH - 20) / 2, 88, back(f, tG + i * 3, 8))}
            {L("T1.png", RX(r.t + (r.tp - r.t) * m), y + (RH - 20) / 2, 96, back(f, tT + i * 3, 8))}
          </React.Fragment>);
      })}
      <Subs show={sub} ids={["R6a"]} texts={CR6L.texts} clock={CR6L} />
    </AbsoluteFill>
  );
};

/* [18n3] and [19n] the Worlds final head to head. Ref (frames opened): jxmy-graphs/videos/GPH4nK5sQ-8/graphs/g01_head-to-
 * head_box-score-stats-two-player-board (strip_p01, f_02m29.25s: team strip at each edge, a player per side, "value STAT
 * value" rows in the middle, a check on the better side).
 * Before (draft 9): both boards held the portraits and the title alone for 4.5 s (graph-lab/before/18n3.jpg, 19n.jpg).
 * Ours: the same boards plus a row of the four games under the title (who won each): 18n3 lights GAME 4 on "four", 19n
 * lights all four on "whole final"; 18n3's first row label lands on "fifteen", its values on "eleven".
 * Data: c18_final_chovy_knight_by_game.csv (game 1 Gen.G, games 2-4 BLG) + the rows as in P9 (PLAN9-DATA section 1). */
type H2HRow = { l: string; s: string; r: string; ts: number; tl: number; tr: number; nl?: string; nr?: string; tnl?: number; tnr?: number };
const H2HBoard: React.FC<{ f: number; title: string; lName: string; rName: string; rows: H2HRow[]; chipLit: (g: number) => number }> = ({ f, title, lName, rName, rows, chipLit }) => {
  const head = eo(f, 0, 6);
  const Side: React.FC<{ left: boolean }> = ({ left }) => (
    <div style={{ position: "absolute", left: left ? 0 : 1440, top: 0, width: 480, height: 1080, overflow: "hidden", opacity: head }}>
      <div style={{ position: "absolute", [left ? "left" : "right"]: 0, top: 0, width: 150, height: 1080, background: left ? "#C9962B" : "#1E5FA8" } as React.CSSProperties} />
      <div style={{ position: "absolute", left: left ? 60 : 20, top: 200, width: 400, height: 880, overflow: "hidden" }}>
        <Img src={staticFile(`players/${left ? "chovy" : "knight"}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 10%" }} />
      </div>
      <div style={{ position: "absolute", left: 0, width: 480, top: 40, textAlign: "center", fontFamily: INTER, fontWeight: 700, fontSize: 30, letterSpacing: 1, color: JX.ink }}>{left ? lName : rName}</div>
      <div style={{ position: "absolute", left: 0, width: 480, top: 84, textAlign: "center", fontFamily: INTER, fontWeight: 600, fontSize: 26, color: JX.mute }}>{left ? "GEN.G" : "BILIBILI GAMING"}</div>
    </div>);
  const WIN = ["GEN.G", "BLG", "BLG", "BLG"];
  return (
    <AbsoluteFill style={{ background: "#121314" }}>
      <Side left /><Side left={false} />
      <div style={{ position: "absolute", left: 480, width: 960, top: 0, height: 1080, background: "#0D0E0F" }} />
      <div style={{ position: "absolute", left: 480, width: 960, top: 40, textAlign: "center", fontFamily: OSW, fontWeight: 400, fontSize: 70, color: JX.ink, opacity: head }}>{title}</div>
      <div style={{ position: "absolute", left: 560, width: 800, top: 150, display: "flex", justifyContent: "center", gap: 18 }}>
        {WIN.map((w, g) => {
          const lt = chipLit(g + 1);
          return (
            <div key={g} style={{ width: 180, height: 84, boxSizing: "border-box", border: `4px solid ${lt > 0.5 ? JX.gold : "#3A3E45"}`, background: lt > 0.5 ? "#2A2620" : "#17181A", textAlign: "center", opacity: head * (0.5 + 0.5 * lt), transform: `scale(${1 + 0.06 * Math.sin(Math.PI * lt)})` }}>
              <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 30, color: lt > 0.5 ? JX.gold : JX.mute, lineHeight: 1.2, marginTop: 4 }}>GAME {g + 1}</div>
              <div style={{ fontFamily: INTER, fontWeight: 800, fontSize: 26, color: JX.ink }}>{w} WON</div>
            </div>);
        })}
      </div>
      {rows.map((r, i) => {
        const ol = eo(f, r.tl, 8), or = eo(f, r.tr, 8), os = eo(f, r.ts, 8), y = 290 + i * (rows.length > 3 ? 175 : 220);
        const Check = <div style={{ width: 54, height: 54, borderRadius: "50%", background: "#3BB54A", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${0.6 + 0.4 * or})` }}>
          <svg width={30} height={30}><path d="M5 16 L12 23 L25 8" fill="none" stroke="#fff" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" /></svg></div>;
        return (
          <div key={i} style={{ position: "absolute", left: 480, width: 960, top: y, height: 170 }}>
            <div style={{ position: "absolute", left: 0, width: 320, top: 6, textAlign: "right", fontFamily: INTER, fontWeight: 900, fontSize: 72, color: JX.ink, opacity: ol }}>{r.l}</div>
            {r.nl && <div style={{ position: "absolute", left: 0, width: 320, top: 96, textAlign: "right", fontFamily: INTER, fontWeight: 700, fontSize: 28, color: JX.mute, opacity: eo(f, r.tnl!, 8) }}>{r.nl}</div>}
            <div style={{ position: "absolute", left: 340, width: 280, top: 20, textAlign: "center", fontFamily: OSW, fontWeight: 500, fontSize: 34, lineHeight: 1.1, color: JX.ink, opacity: os }}>{r.s}</div>
            <div style={{ position: "absolute", left: 640, width: 320, top: 0, display: "flex", alignItems: "center", gap: 18, opacity: or }}>
              <span style={{ fontFamily: INTER, fontWeight: 900, fontSize: 72, color: JX.ink }}>{r.r}</span>{Check}</div>
            {r.nr && <div style={{ position: "absolute", left: 640, width: 320, top: 96, fontFamily: INTER, fontWeight: 700, fontSize: 28, color: JX.mute, opacity: eo(f, r.tnr!, 8) }}>{r.nr}</div>}
          </div>);
      })}
    </AbsoluteFill>
  );
};
const C183L = voClock9(["18n3"]);
export const LAB_18N3_DUR = C183L.dur + 20;
export const Game4Lab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C183L;
  const t15 = wa(0, "fifteen"), t11 = wa(0, "eleven"), tSingle = wa(0, "single"), tKnight = wa(0, "knight"), t91 = wa(0, "ninety"), tHalf = wa(0, "half");
  const rows: H2HRow[] = [
    { l: "−10.7", s: "LANE WIN CHANCE AT 15", r: "+10.7", ts: t15, tl: t11, tr: t11 },
    { l: "−1,209", s: "GOLD VS EACH OTHER AT 15", r: "+1,209", ts: t11 + 16, tl: t11 + 20, tr: t11 + 20 },
    { l: "0", s: "KILLS + ASSISTS AT 15", r: "1", ts: tSingle - 6, tl: tSingle, tr: tSingle + 6 },
    { l: "54.5%", s: "KILL PARTICIPATION", r: "90.5%", ts: tKnight, tl: tHalf, tr: t91 },
  ];
  return (
    <>
      <H2HBoard f={f} title="WORLDS FINAL · GAME 4" lName="CHOVY · AKALI" rName="KNIGHT · TWISTED FATE" rows={rows} chipLit={(g) => (g === 4 ? eo(f, wa(0, "four"), 8) : 0)} />
      <Subs show={sub} ids={["18n3"]} texts={C183L.texts} clock={C183L} />
    </>);
};
const C19L = voClock9(["19n"]);
export const LAB_19N_DUR = C19L.dur + 20;
export const SeriesLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C19L;
  const tWhole = wa(0, "whole");
  const rows: H2HRow[] = [
    { l: "17", s: "DEATHS", r: "6", ts: wa(0, "died"), tl: wa(0, "seventeen"), tr: wa(0, "six") },
    { l: "3 OF 4", s: "GAMES THE MID LANE COST HIS TEAM", r: "1 OF 4", ts: wa(0, "cost"),  // 9.2 (ay G2): lane model, not gold at 15
      tl: wa(0, "three"), tr: wa(0, "three") + 12 },
    { l: "67%", s: "KILL PARTICIPATION", r: "84%", ts: wa(0, "two") - 4, tl: wa(0, "two"), tr: wa(0, "eighty"), nl: "NORMAL 66%", nr: "NORMAL 70%", tnl: wa(0, "normal"), tnr: wa(0, "normal", 2) },
  ];
  return (
    <>
      <H2HBoard f={f} title="WORLDS FINAL · ALL 4 GAMES" lName="CHOVY" rName="KNIGHT" rows={rows} chipLit={(g) => Math.max(g === 4 ? eo(f, wa(0, "four"), 8) : 0, eo(f, tWhole + (g - 1) * 4, 8))} />
      <Subs show={sub} ids={["19n"]} texts={C19L.texts} clock={C19L} />
    </>);
};

/* [F3] scaling in deciders. Refs (frames opened): jxmy-graphs/videos/eatF7QHwga4/graphs/g07_line-chart_expectation-vs-
 * performance (two values joined by a line, the drop read along it) and Rlyp8PLqFS0/graphs/g06_callout-cards_with-without-
 * photo-cards (a player photo card with the stat lines stacked beside it).
 * Before (draft 9): pill bars, the empty axes for 4 s, and a source line on screen (QA S1; graph-lab/before/F3.jpg).
 * Ours: SCALING CHAMPIONS over a late-rising power curve; then two points joined by a line, OTHER GAMES +1.6 down to
 * DECIDERS −3.5, the 5 point drop bracketed in gold; then the Mundo card: Zeus, LAST PICK, GAME 5 · MSI FINAL 2026,
 * HANWHA WON AS THE UNDERDOG.
 * Data: c18_deciders.json b_scaling_in_deciders "fearless 2025-26": +1.6 points per 1 SD more scaling in other games, −5.1
 * extra in deciders (so −3.5); c18_examples_late_scaler_won_decider.csv 2026-07-12 MSI final game 5, Zeus Dr. Mundo, pick
 * slot 10, Hanwha Life expected 0.43, won. */
const CF3L = voClock9(["F3"]);
export const LAB_F3_DUR = CF3L.dur + 20;
export const ScalingLab: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CF3L;
  const tDec = wa(0, "decider"), tFives = wa(0, "fives"), tOut = wa(0, "out-scaling"), tFive = wa(0, "five", 2), tLess = wa(0, "less"), tOther = wa(0, "other"),
    tMore = wa(0, "more"), tZeus = wa(0, "zeus"), tLast = wa(0, "last"), tFinal = wa(0, "final"), tWon = wa(0, "won"), tUnder = wa(0, "underdog");
  if (f < tFives) {
    const d = io(f, 2, 40);
    const pts = Array.from({ length: 41 }, (_, i) => { const x = i / 40; return [260 + x * 1400, 820 - 520 * (x * x * x * 0.85 + x * 0.1)]; });
    const path = pts.map(([x, y], i) => `${i ? "L" : "M"}${x},${y}`).join(" ");
    return (
      <AbsoluteFill>
        <Concrete />
        <div style={{ position: "absolute", left: 160, top: 90, fontFamily: OSW, fontWeight: 700, fontSize: 110, color: JX.ink, opacity: back(f, 0, 10) }}>SCALING CHAMPIONS</div>
        <div style={{ position: "absolute", left: 160, top: 220, fontFamily: OSW, fontWeight: 700, fontSize: 80, color: JX.gold, opacity: back(f, tDec, 10) }}>IN A DECIDER?</div>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <line x1={260} x2={1680} y1={840} y2={840} stroke="#8A9099" strokeWidth={3} />
          <path d={path} fill="none" stroke="#E6E8EA" strokeWidth={10} strokeLinecap="round" strokeDasharray={2200} strokeDashoffset={2200 * (1 - d)} />
        </svg>
        <div style={{ position: "absolute", left: 260, top: 860, fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.mute }}>EARLY</div>
        <div style={{ position: "absolute", left: 1480, width: 200, top: 860, textAlign: "right", fontFamily: INTER, fontWeight: 800, fontSize: 30, color: JX.mute }}>LATE</div>
        <Subs show={sub} ids={["F3"]} texts={CF3L.texts} clock={CF3L} />
      </AbsoluteFill>);
  }
  const card = eo(f, tZeus - 4, 10);
  const XL = 520, XR = 1180, vy = (v: number) => 600 - v * 64;
  const dl = io(f, tOut, 14), dr = io(f, tFive - 6, 16);
  const ry = interpolate(dr, [0, 1], [vy(1.6), vy(-3.5)]), rx = interpolate(dr, [0, 1], [XL, XR]);
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", inset: 0, opacity: 1 - 0.75 * card, transform: `translateX(${-260 * card}px)` }}>
        <BoxTitle t="WHAT OUT-SCALING THE ENEMY IS WORTH" sub="POINTS OF WIN CHANCE · FEARLESS" o={eo(f, tOut, 8)} cx={960} y={36} />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          {[2, 0, -2, -4].map((v) => (<g key={v}><line x1={360} x2={1400} y1={vy(v)} y2={vy(v)} stroke={v === 0 ? "#BFC3C9" : "rgba(255,255,255,0.1)"} strokeWidth={v === 0 ? 3 : 2} />
            <text x={340} y={vy(v) + 10} textAnchor="end" fontFamily={INTER} fontWeight={700} fontSize={30} fill={JX.mute}>{v > 0 ? `+${v}` : v < 0 ? `−${-v}` : "0"}</text></g>))}
          <line x1={XL} y1={vy(1.6)} x2={rx} y2={ry} stroke="#E6E8EA" strokeWidth={8} opacity={dr > 0 ? 1 : 0} />
          <circle cx={XL} cy={vy(1.6)} r={22} fill="#E6E8EA" opacity={dl} />
          <circle cx={rx} cy={ry} r={22} fill={JX.gold} opacity={dr > 0 ? 1 : 0} />
          <g opacity={eo(f, tLess, 8)}>
            <line x1={XR + 80} x2={XR + 80} y1={vy(1.6)} y2={vy(-3.5)} stroke={JX.gold} strokeWidth={6} />
            <line x1={XR + 60} x2={XR + 100} y1={vy(1.6)} y2={vy(1.6)} stroke={JX.gold} strokeWidth={6} strokeDasharray="0" />
            <line x1={XR + 60} x2={XR + 100} y1={vy(-3.5)} y2={vy(-3.5)} stroke={JX.gold} strokeWidth={6} />
            <line x1={XL} x2={XR + 100} y1={vy(1.6)} y2={vy(1.6)} stroke="#BFC3C9" strokeWidth={2} strokeDasharray="10 10" />
          </g>
        </svg>
        <div style={{ position: "absolute", left: XR + 120, top: vy(-1) - 50, fontFamily: OSW, fontWeight: 700, fontSize: 90, color: JX.gold, opacity: back(f, tLess, 10) * (1 - card) }}>−5</div>
        <div style={{ position: "absolute", left: XR - 160, width: 320, top: 230, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 48, color: JX.gold, opacity: eo(f, tFives - 2, 8) }}>DECIDERS</div>
        <div style={{ position: "absolute", left: XR - 160, width: 320, top: 290, textAlign: "center", fontFamily: INTER, fontWeight: 800, fontSize: 28, color: JX.mute, opacity: eo(f, tFives + 4, 8) }}>GAME 5 · GAME 3 OF 3</div>
        <div style={{ position: "absolute", left: XL - 180, width: 360, top: 230, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 48, color: JX.ink, opacity: eo(f, tOther, 8) }}>OTHER GAMES</div>
        <div style={{ position: "absolute", left: XL - 120, width: 240, top: vy(1.6) - 90, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.ink, opacity: eo(f, tOther + 4, 8) }}>+1.6</div>
        <div style={{ position: "absolute", left: XR - 120, width: 240, top: vy(-3.5) + 34, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.gold, opacity: eo(f, tLess, 8) }}>−3.5</div>
        <div style={{ position: "absolute", left: XR + 120, top: vy(-1) + 74, fontFamily: OSW, fontWeight: 700, fontSize: 52, color: JX.ink, opacity: back(f, tMore, 10) * (1 - card) }}>LESS, NOT MORE</div>
      </div>
      {/* the Mundo card (g06 photo card) */}
      <div style={{ position: "absolute", left: 1000, top: 170, width: 820, height: 760, opacity: card, transform: `translateX(${(1 - card) * 80}px)` }}>
        <div style={{ position: "absolute", left: 40, top: 40, width: 300, height: 380, overflow: "hidden", background: "#2A2D33", borderRadius: 28 }}>
          <Img src={staticFile("players/zeus.png")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 10%" }} />
        </div>
        <div style={{ position: "absolute", left: 370, top: 50, width: 420 }}>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 80, color: JX.ink, lineHeight: 1 }}>ZEUS</div>
          <div style={{ fontFamily: OSW, fontWeight: 700, fontSize: 64, color: JX.gold, lineHeight: 1.1, marginTop: 20, opacity: back(f, tLast, 10) }}>LAST PICK<br />DR. MUNDO</div>
        </div>
        <div style={{ position: "absolute", left: 40, top: 460, width: 740, fontFamily: OSW, fontWeight: 700, fontSize: 56, color: JX.ink, opacity: eo(f, tFinal - 6, 8) }}>GAME 5 · MSI FINAL 2026</div>
        <div style={{ position: "absolute", left: 40, top: 560, width: 740, display: "flex", alignItems: "center", gap: 22, opacity: back(f, tWon, 10) }}>
          <Img src={staticFile("logos/Hanwha_Life_Esports.png")} style={{ width: 90, height: 90, objectFit: "contain" }} />
          <span style={{ fontFamily: OSW, fontWeight: 700, fontSize: 60, color: JX.gold }}>HANWHA WON</span></div>
        <div style={{ position: "absolute", left: 40, top: 670, width: 740, fontFamily: INTER, fontWeight: 800, fontSize: 36, color: JX.ink, opacity: eo(f, tUnder, 8) }}>AS THE UNDERDOG</div>
      </div>
      <Subs show={sub} ids={["F3"]} texts={CF3L.texts} clock={CF3L} />
    </AbsoluteFill>
  );
};
