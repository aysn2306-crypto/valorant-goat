// Draft 8.1, DL 8 builds (2 Dec): [23] the Azir promo game, [43] solo queue champ select.
// Ref: Skill Capped (cFMt7wVSBdo, a League explainer), frames in psych-video/draft8-extras/sheets/I08_EXPL_SKILLCAPPED_full_*
// (1 s tiles). Opened: sheet002 (1:04 thought cloud, 1:06 the team row with "YOU") and sheet012 (12:10 champion icons with
// team rings and minion dots on the map, 12:19 a white path line with an arrowhead and a red X).
// Measured [F]: navy ground with faint straight lines; a white cartoon cloud; five greyscale champion circles in a row,
// thin light rings, slightly overlapping; "YOU" in cyan caps inside a cyan ring above the middle one. On the map the icons
// are big (about 13% of the frame width), round, ally ring cyan, enemy ring red-pink, each with a thin white inner line;
// moves are drawn as a white curved line ending in an arrowhead; a small red X marks a spot.
// Ours: the map ground is our own flat drawing of mid lane (no game art), with the ref's icons, path line and X on it.
// Champion portraits: public/champions (never pushed).
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { JX, OSW } from "./jx";
import { Subs, clamp, easeOut, k, voClock8 } from "./lk";

const NAVY = "#0C1A2B";
const CYAN = "#45C6E6";
const PINK = "#E0485A";

const NavyGround: React.FC = () => (
  <AbsoluteFill style={{ background: NAVY }}>
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      {[[0, 250, 700, 250], [0, 880, 1920, 880], [560, 0, 560, 400], [1480, 300, 1920, 300], [1380, 640, 1380, 1080]].map((l, i) => (
        <line key={i} x1={l[0]} y1={l[1]} x2={l[2]} y2={l[3]} stroke="#FFFFFF" strokeOpacity={0.05} strokeWidth={3} />
      ))}
    </svg>
  </AbsoluteFill>
);

/** A round champion icon: portrait, thin white inner line, team-coloured ring (ref sheet012 12:10). */
const Champ: React.FC<{ name: string; x: number; y: number; r: number; ring: string; grey?: number; s?: number; o?: number }> = ({ name, x, y, r, ring, grey = 0, s = 1, o = 1 }) => (
  <div style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%", overflow: "hidden", opacity: o,
    transform: `scale(${s})`, border: `${Math.max(5, r * 0.09)}px solid ${ring}`, boxSizing: "border-box", background: "#111" }}>
    <div style={{ position: "absolute", inset: 0, borderRadius: "50%", border: "3px solid #FFFFFF", zIndex: 2 }} />
    <Img src={staticFile(`champions/${name}.png`)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: "scale(1.12)", filter: `grayscale(${grey}) brightness(${1 - 0.25 * grey})` }} />
  </div>
);

/** The white cartoon cloud (ref sheet002 1:04), drawn from overlapping circles. */
const Cloud: React.FC<{ x: number; y: number; w: number; h: number; s: number; tail?: { x: number; y: number }; curls?: boolean }> = ({ x, y, w, h, s, tail, curls }) => {
  const bumps = 9;
  const pts = Array.from({ length: bumps }, (_, i) => {
    const a = (i / bumps) * Math.PI * 2;
    return { cx: Math.cos(a) * w * 0.38, cy: Math.sin(a) * h * 0.34, r: Math.min(w, h) * (0.24 + 0.05 * ((i * 7) % 3)) };
  });
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      {tail && s > 0 && [0, 70].map((d, i) => {
        const L = Math.hypot(x - tail.x, y - tail.y);
        return <circle key={i} cx={tail.x + ((x - tail.x) * d) / L} cy={tail.y + ((y - tail.y) * d) / L} r={(13 + i * 10) * Math.min(1, s * 1.4)} fill="#FFFFFF" />;
      })}
      <g transform={`translate(${x} ${y}) scale(${s})`}>
        <ellipse cx={0} cy={0} rx={w * 0.42} ry={h * 0.38} fill="#FFFFFF" />
        {pts.map((p, i) => <circle key={i} cx={p.cx} cy={p.cy} r={p.r} fill="#FFFFFF" />)}
        {curls && [[-0.2, -0.12, 0.13, 200, 330], [0.16, -0.1, 0.12, 230, 380], [0.22, 0.14, 0.09, 320, 450], [-0.26, 0.1, 0.07, 160, 270]].map(([cx, cy, r, a0, a1], i) => {
          const R = r * w, A0 = (a0 * Math.PI) / 180, A1 = (a1 * Math.PI) / 180, X = cx * w, Y = cy * h;
          return <path key={i} d={`M ${X + R * Math.cos(A0)} ${Y + R * Math.sin(A0)} A ${R} ${R} 0 0 1 ${X + R * Math.cos(A1)} ${Y + R * Math.sin(A1)}`} fill="none" stroke="#1A2230" strokeWidth={6} strokeLinecap="round" />;
        })}
      </g>
    </svg>
  );
};

const YouTag: React.FC<{ x: number; y: number; o: number; r?: number }> = ({ x, y, o, r = 62 }) => (
  <div style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%", border: `${r > 80 ? 8 : 5}px solid ${CYAN}`, boxSizing: "border-box",
    background: "#0E2A3D", display: "flex", alignItems: "center", justifyContent: "center", opacity: o, transform: `scale(${0.7 + 0.3 * o})`,
    fontFamily: OSW, fontWeight: 700, fontSize: r * 0.74, letterSpacing: 2, color: CYAN }}>YOU</div>
);

const RedX: React.FC<{ x: number; y: number; size: number; o: number }> = ({ x, y, size, o }) => {
  const s = interpolate(o, [0, 1], [1.6, 1]);
  const d = size / 2;
  return o <= 0 ? null : (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <g transform={`translate(${x} ${y}) scale(${s})`} opacity={Math.min(1, o * 1.5)}>
        <path d={`M ${-d} ${-d} L ${d} ${d} M ${d} ${-d} L ${-d} ${d}`} stroke={PINK} strokeWidth={size * 0.22} strokeLinecap="round" />
      </g>
    </svg>
  );
};

/* ============================== [23] promo game: first time Azir, first blooded ==============================
 * ay draft 7 n15: lock in Azir for the first time, then a mid lane map with turrets, his icon walking down mid, first
 * blooded, the icon crossed off. Cues: the row and YOU on "decided", FIRST TIME on "first", Azir fills his slot on "Azir";
 * on "mid" the navy gives way to the lane and his icon drops to his outer turret; he walks on "before" (no minions yet);
 * the cloud on "thinking", four teammates in it on "teammates", red "?" pings on "flame"; the cloud pops on "And"; Zed comes
 * down the lane on "then" and the X lands on "blooded" (2nd), with FIRST BLOOD. */
const C23 = voClock8(["23"]);
export const L23_DUR = C23.dur + 30;
const TEAM = ["Garen", "Lee_Sin", "Azir", "Jinx", "Thresh"];
// mid lane runs from the blue base (bottom left) to the red base (top right)
const LA = { x: -140, y: 1190 }, LB = { x: 2060, y: -110 };
const lane = (t: number) => ({ x: LA.x + (LB.x - LA.x) * t, y: LA.y + (LB.y - LA.y) * t });
const LEN = Math.hypot(LB.x - LA.x, LB.y - LA.y);
const NX = -(LB.y - LA.y) / LEN, NY = (LB.x - LA.x) / LEN; // across the lane
const MidMap: React.FC<{ o: number }> = ({ o }) => {
  const band = (t0: number, t1: number, w: number) => {
    const a = lane(t0), b = lane(t1);
    return `M ${a.x + NX * w} ${a.y + NY * w} L ${b.x + NX * w} ${b.y + NY * w} L ${b.x - NX * w} ${b.y - NY * w} L ${a.x - NX * w} ${a.y - NY * w} Z`;
  };
  const c = lane(0.5);
  const turret = (t: number, col: string, key: string) => {
    const q = lane(t);
    return (
      <g key={key} transform={`translate(${q.x} ${q.y})`}>
        <circle r={54} fill="#1B1F24" stroke={col} strokeWidth={9} />
        <path d="M -18 26 L -13 -14 L -23 -14 L -23 -29 L 23 -29 L 23 -14 L 13 -14 L 18 26 Z" fill="#F2F2EE" />
      </g>
    );
  };
  return (
    <AbsoluteFill style={{ opacity: o, background: "#2C4A2B" }}>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {/* jungle walls either side of the lane */}
        {[[0.18, -1], [0.36, -1], [0.64, -1], [0.82, -1], [0.2, 1], [0.38, 1], [0.62, 1], [0.8, 1]].map(([t, side], i) => {
          const p = lane(t);
          return <ellipse key={i} cx={p.x + NX * 470 * side} cy={p.y + NY * 470 * side} rx={230} ry={150} transform={`rotate(-31 ${p.x + NX * 470 * side} ${p.y + NY * 470 * side})`} fill="#1C311C" />;
        })}
        {/* the river, across the middle */}
        <path d={`M ${c.x - NX * 1400 - 120} ${c.y - NY * 1400 + 70} L ${c.x + NX * 1400 - 120} ${c.y + NY * 1400 + 70} L ${c.x + NX * 1400 + 120} ${c.y + NY * 1400 - 70} L ${c.x - NX * 1400 + 120} ${c.y - NY * 1400 - 70} Z`} fill="#2B5A6A" />
        <path d={band(0, 1, 140)} fill="#8A7B55" />
        <path d={band(0, 1, 140)} fill="none" stroke="#6E6244" strokeWidth={6} />
        {turret(0.16, CYAN, "b2")}{turret(0.3, CYAN, "b1")}{turret(0.7, PINK, "r1")}{turret(0.84, PINK, "r2")}
      </svg>
    </AbsoluteFill>
  );
};
export const AzirPromo: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C23;
  const tTitle = k(f, wa(0, "promotion"), 8);
  const tRow = wa(0, "decided"), tFirst = wa(0, "first"), tAzir = wa(0, "azir"), tMid = wa(0, "mid");
  const tWalk = wa(0, "before"), tThink = wa(0, "thinking"), tMates = wa(0, "teammates"), tFlame = wa(0, "flame");
  const tPop = wa(0, "and", 2), tThen = wa(0, "then"), tHit = wa(0, "first", 3), tBlood = wa(0, "blooded", 2);
  const mapO = f >= tMid ? 1 : 0; // hard cut on "mid"
  const navyO = 1 - mapO;
  // Azir: slot in the row (960, 600, r 96) -> his outer turret -> walks to just short of the river
  const ROW_Y = 600, RR = 96;
  const p0 = lane(0.3), p1 = lane(0.45);
  const drop = interpolate(f, [tMid, tMid + 14], [0, 1], { ...clamp, easing: easeOut });
  const walk = interpolate(f, [tWalk, tThink + 20], [0, 1], { ...clamp, easing: (t) => t });
  const az = f < tMid ? { x: 960, y: ROW_Y } : { x: 960 + (p0.x - 960) * drop + (p1.x - p0.x) * walk, y: ROW_Y + (p0.y - ROW_Y) * drop + (p1.y - p0.y) * walk };
  const azR = f < tMid ? RR : RR + (100 - RR) * drop;
  const azS = f < tAzir ? 0 : interpolate(f, [tAzir, tAzir + 4, tAzir + 9], [0.7, 1.12, 1], clamp);
  const dead = k(f, tBlood, 5);
  // the cloud above right of Azir
  const cloudS = f < tPop ? k(f, tThink, 9) : 1 - interpolate(f, [tPop, tPop + 6], [0, 1], clamp);
  const CL = { x: 1400, y: 330, w: 1000, h: 420 };
  const mates = ["Garen", "Lee_Sin", "Jinx", "Thresh"];
  // Zed comes down the lane from the red side and meets Azir on "first" (3rd)
  const zA = lane(0.62), zB = lane(0.45 + 250 / LEN);
  const zIn = interpolate(f, [tThen, tHit], [0, 1], { ...clamp, easing: (t) => t * t });
  const zO = k(f, tThen - 2, 5);
  const zed = { x: zA.x + (zB.x - zA.x) * zIn, y: zA.y + (zB.y - zA.y) * zIn };
  // the line stops just short of the moving icon so its arrowhead shows ahead of the trail (ref 12:19)
  const trail = (from: { x: number; y: number }, to: { x: number; y: number }, q: number, stop = 0) => {
    const ang = Math.atan2(to.y - from.y, to.x - from.x);
    const cx = from.x + (to.x - from.x) * q, cy = from.y + (to.y - from.y) * q;
    if (Math.hypot(cx - from.x, cy - from.y) < stop + 30) return null;
    const ex = cx - Math.cos(ang) * stop, ey = cy - Math.sin(ang) * stop;
    const ah = 26;
    return (
      <g>
        <path d={`M ${from.x} ${from.y} L ${ex} ${ey}`} stroke="#FFFFFF" strokeWidth={6} fill="none" strokeLinecap="round" />
        {q > 0.05 && <path d={`M ${ex} ${ey} L ${ex - ah * Math.cos(ang - 0.45)} ${ey - ah * Math.sin(ang - 0.45)} L ${ex - ah * Math.cos(ang + 0.45)} ${ey - ah * Math.sin(ang + 0.45)} Z`} fill="#FFFFFF" />}
      </g>
    );
  };
  return (
    <AbsoluteFill style={{ background: NAVY }}>
      {navyO > 0 && <AbsoluteFill style={{ opacity: navyO }}><NavyGround /></AbsoluteFill>}
      {mapO > 0 && <MidMap o={mapO} />}
      {/* the row (champ select), navy part only */}
      {navyO > 0 && (
        <AbsoluteFill style={{ opacity: navyO }}>
          <div style={{ position: "absolute", left: 0, width: 1920, top: 120, textAlign: "center", fontFamily: OSW, fontWeight: 700, fontSize: 76, letterSpacing: 3, color: JX.ink, opacity: tTitle }}>PROMOTION GAME</div>
          {TEAM.map((n, i) => (
            <div key={`slot${i}`} style={{ position: "absolute", left: 960 + (i - 2) * 230 - RR, top: ROW_Y - RR, width: RR * 2, height: RR * 2, borderRadius: "50%",
              border: `5px dashed ${i === 2 ? CYAN : "#5A6B80"}`, boxSizing: "border-box", background: "#10263A", opacity: f < tAzir || i !== 2 ? 1 : 0 }} />
          ))}
          {TEAM.map((n, i) => {
            if (i === 2) return null;
            const o = k(f, tRow + i * 2, 8);
            return <Champ key={n} name={n} x={960 + (i - 2) * 230} y={ROW_Y + (1 - o) * 40} r={RR} ring="#C9CED6" o={o} />; // locked in: full colour
          })}
          <YouTag x={960} y={ROW_Y - 232} r={104} o={k(f, tRow + 4, 8)} />
          <div style={{ position: "absolute", left: 960 - 200, width: 400, top: ROW_Y + RR + 34, textAlign: "center", opacity: k(f, tFirst, 6) }}>
            <span style={{ display: "inline-block", background: CYAN, color: "#0B1A24", fontFamily: OSW, fontWeight: 700, fontSize: 46, letterSpacing: 2, padding: "4px 26px", borderRadius: 40 }}>FIRST TIME</span>
          </div>
        </AbsoluteFill>
      )}
      {/* path line behind Azir as he walks */}
      {mapO > 0 && walk > 0 && (
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>{trail(p0, p1, walk, 112)}</svg>
      )}
      {f >= tAzir && <Champ name="Azir" x={az.x} y={az.y} r={azR} ring={CYAN} s={azS} grey={dead} />}
      {/* Zed and his line */}
      {f >= tThen - 2 && (
        <>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: zO }}>{trail(zA, zB, zIn, 112)}</svg>
          <Champ name="Zed" x={zed.x} y={zed.y} r={100} ring={PINK} o={zO} />
        </>
      )}
      {cloudS > 0 && (
        <>
          <Cloud x={CL.x} y={CL.y} w={CL.w} h={CL.h} s={cloudS} tail={{ x: az.x + 100, y: az.y - 112 }} />
          {mates.map((n, i) => {
            const o = Math.min(cloudS, k(f, tMates + i * 3, 7));
            const x = CL.x - 306 + i * 204, y = CL.y + 40;
            const ping = Math.min(cloudS, k(f, tFlame + i * 2, 6));
            return (
              <React.Fragment key={n}>
                <Champ name={n} x={x} y={y} r={86} ring={CYAN} o={o} s={o * cloudS} />
                {ping > 0 && (
                  <div style={{ position: "absolute", left: x + 20, top: y - 150, width: 104, height: 104, borderRadius: "50%", background: JX.gold, border: "5px solid #FFFFFF", boxSizing: "border-box",
                    opacity: ping, transform: `scale(${0.6 + 0.4 * ping})`, display: "flex", alignItems: "center", justifyContent: "center",
                    fontFamily: OSW, fontWeight: 700, fontSize: 64, color: "#1A1408", lineHeight: 1 }}>?</div>
                )}
              </React.Fragment>
            );
          })}
        </>
      )}
      <RedX x={az.x} y={az.y} size={180} o={dead} />
      <div style={{ position: "absolute", left: az.x - 300, width: 600, top: az.y + azR + 22, textAlign: "center", opacity: dead, fontFamily: OSW, fontWeight: 700, fontSize: 64, letterSpacing: 2, color: "#FFFFFF", textShadow: "none" }}>
        <span style={{ background: JX.red, padding: "2px 22px" }}>FIRST BLOOD</span>
      </div>
      <Subs show={sub} ids={["23"]} texts={C23.texts} clock={C23} />
    </AbsoluteFill>
  );
};

/* ============================== [43] solo queue champ select: the rule in your own head ==============================
 * Ref: the same Skill Capped frames, 1:04-1:07 (the white cloud, then the team row with YOU over one slot).
 * Cues: the row on "draft" (four teammates locked in, the last slot open); YOU over the last slot on "your"; the cloud on
 * "head"; LAST PICK under the open slot on "last"; in the cloud the comfort pick (Ahri) with a green tick on "comfortable",
 * Azir greyed with a pink ring on "never" and a red cross badge on "new" (a badge, not a big X: a big X reads as a ban);
 * on "tested" a big gold "?" over the whole rule. Teammates are in colour (locked in), a departure from the ref's grey. */
const C43 = voClock8(["43"]);
export const L43_DUR = C43.dur + 24;
export const DraftHead: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = C43;
  const tRow = wa(0, "draft"), tYou = wa(0, "your"), tHead = wa(0, "head"), tLast = wa(0, "last");
  const tComf = wa(0, "comfortable"), tNever = wa(0, "never"), tNew = wa(0, "new"), tTest = wa(0, "tested");
  const ROW_Y = 820, RR = 92, GAP = 214;
  const xs = [0, 1, 2, 3, 4].map((i) => 960 + (i - 2) * GAP);
  const mates = ["Garen", "Lee_Sin", "Jinx", "Thresh"];
  const cloudS = k(f, tHead, 9);
  const drift = 1 + 0.015 * Math.sin(f / 22);
  const CL = { x: 800, y: 340, w: 900 * drift, h: 440 * drift };
  const comfO = k(f, tComf, 7), newO = k(f, tNever, 7), xO = k(f, tNew, 5), q = k(f, tTest, 7);
  const tick = (x: number, y: number, o: number) => (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: o }}>
      <circle cx={x} cy={y} r={38} fill={JX.good} />
      <path d={`M ${x - 18} ${y + 1} l 11 11 l 23 -24`} fill="none" stroke="#0F2418" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
  return (
    <AbsoluteFill>
      <NavyGround />
      {mates.map((n, i) => {
        const o = k(f, tRow + i * 2, 8);
        return <Champ key={n} name={n} x={xs[i]} y={ROW_Y + (1 - o) * 40} r={RR} ring="#C9CED6" o={o} />; // locked in: full colour, as in the client
      })}
      <div style={{ position: "absolute", left: xs[4] - RR, top: ROW_Y - RR, width: RR * 2, height: RR * 2, borderRadius: "50%", border: `5px dashed ${CYAN}`, boxSizing: "border-box",
        background: "#10263A", opacity: k(f, tRow + 8, 8) }} />
      <YouTag x={xs[4]} y={ROW_Y - 228} r={104} o={k(f, tYou, 7)} />
      <div style={{ position: "absolute", left: xs[4] - 200, width: 400, top: ROW_Y + RR + 6, textAlign: "center", opacity: k(f, tLast, 6), fontFamily: OSW, fontWeight: 700, fontSize: 60, letterSpacing: 2, color: CYAN }}>LAST PICK</div>
      {cloudS > 0 && <Cloud x={CL.x} y={CL.y} w={CL.w} h={CL.h} s={cloudS} curls={comfO === 0} tail={{ x: xs[4] - 130, y: ROW_Y - 300 }} />}
      {comfO > 0 && <Champ name="Ahri" x={CL.x - 190} y={CL.y + 10} r={110} ring={JX.good} o={comfO} s={0.8 + 0.2 * comfO} />}
      {tick(CL.x - 110, CL.y + 100, comfO)}
      {newO > 0 && <Champ name="Azir" x={CL.x + 190} y={CL.y + 10} r={110} ring={PINK} grey={0.85} o={newO} s={0.8 + 0.2 * newO} />}
      {xO > 0 && (
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: xO }}>
          <circle cx={CL.x + 270} cy={CL.y + 100} r={38 * (1.4 - 0.4 * xO)} fill={PINK} />
          <path d={`M ${CL.x + 256} ${CL.y + 86} L ${CL.x + 284} ${CL.y + 114} M ${CL.x + 284} ${CL.y + 86} L ${CL.x + 256} ${CL.y + 114}`} stroke="#FFFFFF" strokeWidth={8} strokeLinecap="round" />
        </svg>)}
      {q > 0 && (
        <div style={{ position: "absolute", left: CL.x - 85, top: CL.y - 290, width: 170, height: 170, borderRadius: "50%", background: JX.gold, opacity: q, transform: `scale(${0.6 + 0.4 * q})`,
          display: "flex", alignItems: "center", justifyContent: "center", fontFamily: OSW, fontWeight: 700, fontSize: 120, color: "#1A1408" }}>?</div>
      )}
      <Subs show={sub} ids={["43"]} texts={C43.texts} clock={C43} />
    </AbsoluteFill>
  );
};
