// Draft 8.1, the last three builds for the edit (2 Dec, overnight): [13] the wave and the map, [11] the cones study,
// [V1] the recap. Each component's header names its Jxmy reference, the frames opened and the measured timing.
// Footage and stills live in public/ (never pushed).
import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { INTER, JX, OSW } from "./jx";
import { Subs, clamp, easeOut, k, voClock8 } from "./lk";

/* ============================== [13] farming a wave on autopilot, then the brain is free for the map ==============================
 * Ref: Jxmy "I Added A 4 Point Line To The NBA" (XyihDTdpF8w) g07 unit-chart games-changed logo-grid zoom-out, 8:25-8:52.
 * Frames opened: g07/strip_p01.jpg (0.25 s tiles).
 * Measured [F]: 8:25.00 starts close on one detail (a box score), 8:26.50 cuts to the same thing tiled, then one long
 * steady zoom-out (no easing to speak of, about 1.6x per second at first, slowing) until the whole grid is in frame at
 * 8:31; the camera holds while the next element draws on (8:32).
 * Ours: close on Chovy last-hitting (lol-second-goat/footage/clips-2009/chovy2_lane-spacing-zoomed.mp4, 0-6.4 s) while
 * "farming a wave was autopilot"; on "your brain" a cut to the broadcast of the Worlds 2026 final game 2 (F26_3115 proxy,
 * source 3115+467.7 s, game time 2:42), shown as its minimap only: tight on Chovy's camera box, pulling out to the whole
 * minimap by "map" (the ref's one steady zoom-out); on "map" gold rings land on his teammates: top (Kiin), the jungle
 * (Canyon) and bot (Ruler and Duro, one ring for the pair).
 * The footage and freeze are the 1080p original (draft6-extras/f26_3115_1080/, 467.7-469.1 s); the four rings sit on the
 * blue-bordered icons read off its minimap at 468.5 s. */
const C13 = voClock8(["13"]);
export const L13_DUR = C13.wa(0, "but") + 16;
// Critic R1 (2 Dec): one camera move only, as in the ref: the lane shot is held 1.6x so Chovy and the wave fill it; on
// "your brain" a hard cut to the minimap alone, centred on black, tight on Chovy's camera box, pulling out steadily to
// the whole map by "map" (no broadcast, so no other player's cam or scoreboard is on screen).
const MMAP = { x0: 1633, y0: 793, w: 284, h: 284 }; // the minimap in broadcast-frame px (proxy shown at 1920x1080)
const CHOVY_MM = { x: 1752, y: 955 }; // his camera box in the minimap
export const WaveMap: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C13;
  const cut = wa(0, "your", 2) - 2, mapW = wa(0, "map");
  // the ref's steady zoom-out, slowing a little at the end: scale moves evenly in log space with a gentle ease-out
  const pull = interpolate(f, [cut, mapW], [0, 1], { ...clamp, easing: (t) => 1 - (1 - t) * (1 - t) });
  const S1 = 1000 / MMAP.h, S0 = 7;
  const s = Math.exp(Math.log(S0) + (Math.log(S1) - Math.log(S0)) * pull);
  const mc = { x: MMAP.x0 + MMAP.w / 2, y: MMAP.y0 + MMAP.h / 2 };
  const C = { x: CHOVY_MM.x + (mc.x - CHOVY_MM.x) * pull, y: CHOVY_MM.y + (mc.y - CHOVY_MM.y) * pull };
  const scr = (x: number, y: number) => ({ x: 960 + (x - C.x) * s, y: 540 + (y - C.y) * s });
  const a0 = scr(MMAP.x0, MMAP.y0), a1 = scr(MMAP.x0 + MMAP.w, MMAP.y0 + MMAP.h);
  const vidEnd = cut + 24; // the broadcast piece plays to 468.5 s, then that frame (c13_freeze.png) holds
  const rings = [ // [F] blue-bordered icons read off the 1080p frame at 468.5 s
    { x: 1693, y: 827, r: 13 }, // top: Kiin
    { x: 1784, y: 1016, r: 13 }, // bot-side jungle: Canyon
    { x: 1883, y: 1017, r: 11 }, // bot: Ruler and Duro
    { x: 1899, y: 1024, r: 11 },
  ];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {f < cut && (
        <AbsoluteFill style={{ transform: "scale(1.6)", transformOrigin: "300px 900px" }}>
          <OffthreadVideo src={staticFile("footage/c13_lane.mp4")} muted style={{ position: "absolute", inset: 0, width: 1920, height: 1080, objectFit: "cover" }} />
        </AbsoluteFill>)}
      {f >= cut && (
        <div style={{ position: "absolute", left: Math.max(0, a0.x), top: Math.max(0, a0.y), width: Math.min(1920, a1.x) - Math.max(0, a0.x),
          height: Math.min(1080, a1.y) - Math.max(0, a0.y), overflow: "hidden" }}>
          <div style={{ position: "absolute", left: -Math.max(0, a0.x), top: -Math.max(0, a0.y), width: 1920, height: 1080,
            transform: `translate(${960 - C.x * s}px, ${540 - C.y * s}px) scale(${s})`, transformOrigin: "0 0" }}>
            {f < vidEnd ? (
              <Sequence from={cut}>
                <OffthreadVideo src={staticFile("footage/c13_f26.mp4")} muted style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080 }} />
              </Sequence>
            ) : <Img src={staticFile("footage/c13_freeze.png")} style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080 }} />}
          </div>
        </div>)}
      {f >= cut && (
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          {rings.map((r, i) => {
            const o = k(f, mapW + i * 4, 8);
            const { x: cx, y: cy } = scr(r.x, r.y);
            return o > 0 ? <circle key={i} cx={cx} cy={cy} r={r.r * s * (1.25 - 0.25 * o)} fill="none" stroke={JX.gold} strokeWidth={7} opacity={o} /> : null;
          })}
        </svg>)}
      <Subs show={sub} ids={["13"]} texts={C13.texts} clock={C13} />
    </AbsoluteFill>
  );
};

/* ============================== [11] Beilock 2002: experienced footballers dribbling through cones ==============================
 * Ref: Jxmy "Are NBA Players Today Actually Better Than Players Of The Past?" (WyYOm44eQyI) g08 court-diagram
 * heliocentric passing, 9:59-10:03.25. Frames opened: g08/strip_p01.jpg (0.25 s tiles), frames/f_10m00.00s.jpg.
 * Measured [F]: 9:59.25 hard cut from footage to a near-black ground with thin light-grey court lines; one round token
 * pops in (no motion, 0.25 s), the others appear around it by 10:00.25; thin gold dotted passing lines draw on between
 * the tokens in about 0.5 s each (10:00.25-10:01.00); holds 2 s, hard cut back to footage.
 * Ours: two lanes of cones side by side (the study's two conditions), a ball token in each, a gold dotted path drawing
 * through the cones as each player dribbles. The focused ball starts on "focused"; on "worse"
 * the one focused on his foot is marked WORSE (the spoken word); the distracted ball starts on "distracted" and still
 * finishes first. The paper's title follows as its own clip (L11-beilock-cite).
 * Source: Beilock, Carr, MacMahon & Starkes (2002), J. Exp. Psych.: Applied 8(1) 6-16, experiment 2: experienced
 * soccer players dribbled a slalom more slowly when told to watch which side of the foot touched the ball than when doing
 * a second task. The diagram shows the order of finishing, not the measured times. */
const C11 = voClock8(["11"]);
export const L11_DUR = Math.max(C11.dur + 24, C11.wa(0, "distracted") + 44 + 20);
const LANE_Y0 = 900, LANE_Y1 = 300;
const cones = [800, 680, 560, 440];
const laneX = (cx: number, p: number) => {
  // a slalom: the path swings 90 px either side, passing each cone on alternate sides
  const y = LANE_Y0 - (LANE_Y0 - LANE_Y1) * p;
  const ph = ((LANE_Y0 - y - 40) / 120) * Math.PI; // a peak at each cone's height
  return { x: cx + 115 * Math.sin(ph), y };
};
export const ConesStudy: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C11;
  const yr = k(f, wa(0, "2002"), 8), exp = k(f, wa(0, "experienced"), 8), foot = k(f, wa(0, "footballers"), 8);
  const pitch = k(f, 0, 6), conesO = k(f, wa(0, "cones"), 6);
  const go = wa(0, "focused");
  const gd = wa(0, "distracted");
  const fast = interpolate(f, [gd, gd + 27], [0, 1], clamp); // starts later, still finishes first
  const slow = interpolate(f, [go, gd + 44], [0, 1], clamp);
  const slowTag = k(f, wa(0, "worse"), 8);
  const labL = k(f, wa(0, "foot", 2), 8), labR = k(f, gd, 8);
  const lanes = [
    { cx: 560, p: slow, lab: "FOCUSED ON THEIR FOOT", lo: labL, tag: true },
    { cx: 1360, p: fast, lab: "DISTRACTED", lo: labR, tag: false },
  ];
  const path = (cx: number, p: number) => {
    const n = Math.max(2, Math.round(p * 120));
    let d = "";
    for (let i = 0; i <= n; i++) {
      const q = laneX(cx, (p * i) / n);
      d += `${i ? " L" : "M"} ${q.x.toFixed(1)} ${q.y.toFixed(1)}`;
    }
    return d;
  };
  return (
    <AbsoluteFill style={{ background: "#121312" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 54, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 64, letterSpacing: 1, color: JX.ink, lineHeight: 1 }}>
        <span style={{ opacity: yr, color: JX.gold }}>2002</span><span style={{ opacity: exp }}>: EXPERIENCED</span><span style={{ opacity: foot }}> FOOTBALLERS</span>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {lanes.map((L, i) => (
          <g key={i}>
            <g opacity={pitch}>
              <rect x={L.cx - 280} y={LANE_Y1 - 50} width={560} height={LANE_Y0 - LANE_Y1 + 100} fill="none" stroke="#fff" strokeOpacity={0.3} strokeWidth={4} rx={6} />
              <line x1={L.cx - 280} x2={L.cx + 280} y1={LANE_Y1} y2={LANE_Y1} stroke="#fff" strokeOpacity={0.55} strokeWidth={4} />
              <line x1={L.cx - 280} x2={L.cx + 280} y1={LANE_Y0} y2={LANE_Y0} stroke="#fff" strokeOpacity={0.3} strokeWidth={4} strokeDasharray="12 10" />
            </g>
            {cones.map((y, j) => (
              <path key={j} d={`M ${L.cx} ${y - 44} L ${L.cx + 35} ${y + 24} L ${L.cx - 35} ${y + 24} Z`} fill="#E8762C" opacity={conesO} />
            ))}
            {L.p > 0 && <path d={path(L.cx, L.p)} fill="none" stroke={JX.gold} strokeWidth={7} strokeDasharray="2 14" strokeLinecap="round" />}
            {(() => { const q = laneX(L.cx, L.p); return (
              <g opacity={pitch}>
                <circle cx={q.x} cy={q.y} r={36} fill="#F4F1E8" stroke={L.tag && slowTag > 0 ? JX.red : "#0E0F0F"} strokeWidth={5} />
                <circle cx={q.x} cy={q.y} r={12} fill="#0E0F0F" />
              </g>); })()}
          </g>
        ))}
      </svg>
      {lanes.map((L, i) => (
        <div key={i} style={{ position: "absolute", left: L.cx - 400, width: 800, top: LANE_Y0 + 60, textAlign: "center", opacity: L.lo, fontFamily: INTER, fontWeight: 800, fontSize: 46, letterSpacing: 1, color: JX.ink }}>{L.lab}</div>
      ))}
      <div style={{ position: "absolute", left: 560 - 200, width: 400, top: 150, textAlign: "center", opacity: slowTag, transform: `translateY(${(1 - slowTag) * 10}px)`, fontFamily: OSW, fontWeight: 700, fontSize: 60, color: JX.red, lineHeight: 1 }}>WORSE</div>
      <Subs show={sub} ids={["11"]} texts={C11.texts} clock={C11} />
    </AbsoluteFill>
  );
};

/* ============================== [V1] the recap: every chapter's graph, then the myths grey out ==============================
 * Ref: Jxmy "NBA Myths We All Believed Were True" (E-F0qcmdWRA) g08 unit-chart 7-footers faces grid grey-out, 10:53-11:16.5.
 * Frames opened: g08/strip_p01.jpg (0.5 s tiles).
 * Measured [F]: 10:55 hard cut to a black ground, a gold italic caps title, a grid of round faces all lit; 11:01 the
 * busts drop out of the grid; 11:05.5 everyone but the few who made it greys out at once (grayscale, about 45%
 * brightness) in one 0.5 s step; the lit ones keep their colour; it holds to 11:16.
 * Ours: the tiles are the chapters' own graphs (last frame of each clean clip, public/recap/). Each one lands full
 * frame on the word that names it and shrinks into its place in the grid; on "But" the four myths grey out at once
 * (top row) on "But"; the three real ones (bottom row) go gold one by one on "real", "real" and (softly, MY GUESS) "too". Tile labels are the spoken words.
 * The editing thread's list had LS2 (debuts); the line doesn't say debuts, so "nothing to lose" takes LU1 instead, and
 * "pressure" takes the L08j favourites-freeze chart (the line's claim; critic R1 swapped it from L19b, the next-game
 * chart, which is the tilt finding). */
const CV1 = voClock8(["V1"]);
export const LV1R_DUR = CV1.dur + 24;
const TILES = [
  { src: "recap/L08n-own-vs-mates.jpg", lab: "CHOVY", w: ["chovy", 1], real: false },
  { src: "recap/L08j-favourites-freeze.jpg", lab: "PRESSURE", w: ["pressure", 1], real: false },
  { src: "recap/LU1-underdog-counter.jpg", lab: "NOTHING TO LOSE", w: ["nothing", 1], real: false },
  { src: "recap/Lm54-55-tilt-bars.jpg", lab: "TILT", w: ["tilt", 1], real: false },
  { src: "recap/LU2-ahead-columns.jpg", lab: "SOMETHING TO LOSE", w: ["something", 1], real: true },
  { src: "recap/LP2-3-peaking-one.jpg", lab: "PEAKING", w: ["peaking", 1], real: true },
  { src: "recap/L45-46b-first-time-flip.jpg", lab: "HABITS", w: ["habits", 1], real: true },
] as const;
export const RecapGrid: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CV1;
  const TW = 400, TH = 225, GAP = 40;
  const slot = (i: number) => (i < 4
    ? { x: (1920 - (4 * TW + 3 * GAP)) / 2 + i * (TW + GAP), y: 200 }
    : { x: (1920 - (3 * TW + 2 * GAP)) / 2 + (i - 4) * (TW + GAP), y: 600 });
  const cues = TILES.map((t) => wa(0, t.w[0], t.w[1]));
  // V1 re-voiced (council 8.1 fix 4): "...is real, peaking at the right time is real, and my guess is the habits that aren't
  // on autopilot yet are too." Myths grey on "But"; each real tile goes gold on its own "real" ("really" is the 1st match),
  // HABITS only softly on "too", with MY GUESS, because it's ay's guess, not a finding.
  const grey = k(f, wa(0, "but"), 15);
  const realAt = [wa(0, "real", 2), wa(0, "real", 3), wa(0, "too")];
  return (
    <AbsoluteFill style={{ background: "#0B0B0B" }}>
      {TILES.map((t, i) => {
        const c = cues[i];
        const realK = t.real ? k(f, realAt[i - 4], 10) : 0, soft = i === 6;
        if (f < (i === 0 ? 0 : c)) return null; // critic 8.1: open on the Chovy chart, never on black
        const next = i < TILES.length - 1 ? cues[i + 1] : c + 60;
        const hold = Math.max(c + 8, Math.min(c + 45, next - 14));
        const fly = interpolate(f, [hold, hold + 12], [0, 1], { ...clamp, easing: easeOut });
        const s0 = slot(i);
        const x = 0 + (s0.x - 0) * fly, y = 0 + (s0.y - 0) * fly;
        const w = 1920 + (TW - 1920) * fly, h = 1080 + (TH - 1080) * fly;
        const g = t.real ? 0 : grey;
        const landed = fly >= 1;
        return (
          <React.Fragment key={i}>
            <div style={{ position: "absolute", left: x, top: y, width: w, height: h, overflow: "hidden", borderRadius: 8 * fly, zIndex: landed ? 1 : 5,
              boxShadow: "none", outline: t.real && realK > 0 ? `${(soft ? 4 : 6) * realK}px ${soft ? "dashed" : "solid"} ${soft ? "rgba(226,174,58,0.5)" : JX.gold}` : `3px solid rgba(255,255,255,${0.18 * fly})`,
              filter: `grayscale(${g}) brightness(${1 - 0.55 * g})` }}>
              <Img src={staticFile(t.src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            </div>
            <div style={{ position: "absolute", left: s0.x - 40, width: TW + 80, top: s0.y + TH + 16, textAlign: "center", opacity: k(f, hold + 8, 8), fontFamily: OSW, fontWeight: 700, fontSize: 36, letterSpacing: 1.5, color: t.real ? (realK > 0 ? (soft ? "#E9CF8E" : JX.gold) : JX.ink) : interpolateColor(g), whiteSpace: "nowrap" }}>{t.lab}</div>
            {soft && <div style={{ position: "absolute", left: s0.x - 40, width: TW + 80, top: s0.y + TH + 62, textAlign: "center", opacity: realK, fontFamily: OSW, fontWeight: 700, fontSize: 28, letterSpacing: 1.5, color: "#E9CF8E", whiteSpace: "nowrap" }}>MY GUESS</div>}
          </React.Fragment>
        );
      })}
      <Subs show={sub} ids={["V1"]} texts={CV1.texts} clock={CV1} />
    </AbsoluteFill>
  );
};
const interpolateColor = (g: number) => {
  const a = [237, 232, 216], b = [110, 110, 106];
  const c = a.map((v, i) => Math.round(v + (b[i] - v) * g));
  return `rgb(${c[0]}, ${c[1]}, ${c[2]})`;
};
