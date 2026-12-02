// ay's draft 6 notes (2 Dec 2026, 04:53): sources and quotes on screen, copied from real Jxmy frames.
// Page highlight: Jxmy "NBA Myths We All Believed Were True" (E-F0qcmdWRA) x02 article-highlight-zoom, 0:44-0:49
// (video-research/jxmy-graphics/videos/E-F0qcmdWRA/graphs/x02_article-page_article-highlight-zoom/): the real page fills the
// frame with a dark vignette round the edges, it scrolls down to the paragraph, pushes in, and a green marker sweeps across
// the sentence being read, line by line, text staying dark on top of it. Pages (public/pages, never pushed): inkl copy of
// Dot Esports "Chovy explains what went wrong for Gen.G at Worlds 2025" (draft6-extras/pages, two screen shots stitched; the
// quote rows are darkened because the paywall fades them) and Inven Global "'Chovy' on the 'Modern Mid-Laner'" (frames of
// draft6-extras/pages/inven-chovy-cs.mp4).
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Subs, clamp, easeOut, voClock } from "./lk";

const MARK = "#5FE07E";
type Cam = { f: number; cx: number; cy: number; s: number };
type Mark = { x: number; y: number; w: number; h: number; from: number; to: number };
type Sheet = { src: string; w: number; h: number; y: number };

const camAt = (f: number, cams: Cam[]) => {
  if (f <= cams[0].f) return cams[0];
  for (let i = 1; i < cams.length; i++) {
    if (f <= cams[i].f) {
      const a = cams[i - 1], b = cams[i];
      const t = interpolate(f, [a.f, b.f], [0, 1], { ...clamp, easing: easeOut });
      return { f, cx: a.cx + (b.cx - a.cx) * t, cy: a.cy + (b.cy - a.cy) * t, s: a.s + (b.s - a.s) * t };
    }
  }
  return cams[cams.length - 1];
};

export const PageHighlight: React.FC<{ sheets: Sheet[]; cams: Cam[]; marks: Mark[]; bg: string; pageW: number }> = ({ sheets, cams, marks, bg, pageW }) => {
  const f = useCurrentFrame();
  const c = camAt(f, cams);
  return (
    <AbsoluteFill style={{ background: bg, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: pageW, transformOrigin: "0 0", transform: `translate(${960 - c.cx * c.s}px, ${540 - c.cy * c.s}px) scale(${c.s})` }}>
        {sheets.map((p) => <Img key={p.src + p.y} src={staticFile(p.src)} style={{ position: "absolute", left: 0, top: p.y, width: p.w, height: p.h }} />)}
        {marks.map((m, i) => {
          const t = interpolate(f, [m.from, m.to], [0, 1], clamp);
          return t <= 0 ? null : <div key={i} style={{ position: "absolute", left: m.x - 3, top: m.y - 2, width: (m.w + 6) * t, height: m.h + 4, background: MARK, mixBlendMode: "multiply", borderRadius: 2 }} />;
        })}
      </div>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
    </AbsoluteFill>
  );
};

/* ---------------------------------------- [8m] Chovy's anxiety quote (inkl / Dot Esports) ---------------------------------------- */
const C8m = voClock(["8m"]);
export const L8M_DUR7 = C8m.dur + 24;
export const PageAnxiety: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const { wa } = C8m;
  const sAt = wa(0, "after"), qAt = wa(0, "said", 2), t1 = wa(0, "tend"), g = wa(0, "gets"), m = wa(0, "misplays");
  const cams: Cam[] = [
    { f: 0, cx: 500, cy: 470, s: 1.5 },
    { f: sAt, cx: 500, cy: 470, s: 1.5 },
    { f: qAt, cx: 500, cy: 1120, s: 1.5 },
    { f: t1 - 2, cx: 480, cy: 1150, s: 1.95 },
  ];
  const marks: Mark[] = [
    { x: 56, y: 1125, w: 850, h: 22, from: t1, to: g - 2 },
    { x: 56, y: 1153, w: 390, h: 22, from: g, to: m + 10 },
  ];
  return (
    <AbsoluteFill>
      <PageHighlight sheets={[{ src: "pages/inkl_chovy_tall.png", w: 1000, h: 1980, y: 0 }]} cams={cams} marks={marks} bg="#FFFFFF" pageW={1000} />
      <Subs show={sub} ids={["8m"]} texts={C8m.texts} clock={C8m} />
    </AbsoluteFill>
  );
};

/* ---------------------------------------- [10] Chovy on leaving CS (Inven Global) ---------------------------------------- */
const C10 = voClock(["10"]);
export const L10_DUR7 = C10.dur + 24;
export const PageCs: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const { wa } = C10;
  const sAt = wa(0, "actually"), qAt = wa(0, "said"), fine = wa(0, "fine"), cs = wa(0, "cs"), use = wa(0, "use");
  const cams: Cam[] = [
    { f: 0, cx: 800, cy: 380, s: 1.25 },
    { f: sAt, cx: 800, cy: 380, s: 1.25 },
    { f: qAt + 4, cx: 800, cy: 1080 + 740, s: 1.25 },
    { f: fine - 2, cx: 800, cy: 1080 + 745, s: 2.0 },
  ];
  const marks: Mark[] = [
    { x: 958, y: 1080 + 727, w: 240, h: 21, from: fine, to: cs - 1 },
    { x: 408, y: 1080 + 754, w: 467, h: 21, from: cs, to: use + 12 },
  ];
  return (
    <AbsoluteFill>
      <PageHighlight sheets={[{ src: "pages/inven_cs_top.png", w: 1920, h: 1080, y: 0 }, { src: "pages/inven_cs_quote.png", w: 1920, h: 1080, y: 1080 }]} cams={cams} marks={marks} bg="#E9EAEC" pageW={1920} />
      <Subs show={sub} ids={["10"]} texts={C10.texts} clock={C10} />
    </AbsoluteFill>
  );
};

/* ---------------------------------------- [V1]-[V3b] the ranking (ay draft 6 note 38: no bars) ----------------------------------------
 * Ref: Jxmy "We Are Witnessing The Worst Pro Sports Team Of All-Time" (4lbvnNVGd-I) g11 ranked-list-spotlight, 10:41-10:53
 * (video-research/jxmy-graphs/videos/4lbvnNVGd-I/graphs/g11_ranked-list-spotlight_point-diff-top5-reveal/, frame
 * f_10m46.25s): plain near-black ground; a one-line title, heavy upright caps beside light italic caps; a light italic line
 * under it; then a short centred list that rises in from below one row at a time: light italic "1.", the name in heavy
 * caps, the value in light italic grey; the row being talked about in gold italic. Order: models-v2/effect_ladder.csv. */
const CV = voClock(["V1", "V2", "V3", "V3b"]);
export const LV_DUR8 = CV.dur + 24;
const SANS = "Liberation Sans, Arial, Helvetica, sans-serif";
const GOLD = "#E2AE3A";
export const RankingJx: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const { wa } = CV;
  const R = [
    { t: "EXPECTED TO LOSE ANYWAY", at: wa(0, "biggest"), v: "FAVOURITE LOSES 4 IN 10", vAt: wa(0, "four") },
    { t: "PEAKING AT THE RIGHT TIME", at: wa(1, "second"), v: "T1 AT WORLDS", vAt: wa(1, "t1") },
    { t: "THE PICK", at: wa(2, "third"), v: "ABOUT 2%", vAt: wa(2, "two") },
    { t: "EXPECTATIONS", at: wa(2, "fourth"), v: "A FEW % AT MOST", vAt: wa(2, "few") },
    { t: "PRESSURE", at: wa(3, "pressure"), v: "HITS SINGLE PLAYERS", vAt: wa(3, "single") },
    { t: "MOMENTUM", at: wa(3, "momentum"), v: "NOT REALLY THERE", vAt: wa(3, "isn") },
  ];
  const cur = R.reduce((acc, r, i) => (f >= r.at ? i : acc), -1);
  const head = interpolate(f, [0, 10], [0, 1], clamp);
  const note = interpolate(f, [wa(0, "wasn"), wa(0, "wasn") + 8, wa(1, "second") - 6, wa(1, "second")], [0, 1, 1, 0], clamp);
  const Y0 = 340, PY = 100, XN = 300, XL = 350, XV = 1090, FS = 46;
  const light: React.CSSProperties = { fontFamily: SANS, fontStyle: "italic", fontWeight: 400, letterSpacing: 0.5 };
  const heavy: React.CSSProperties = { fontFamily: SANS, fontWeight: 700, letterSpacing: 0.5 };
  return (
    <AbsoluteFill style={{ background: "#0E1414" }}>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 160, textAlign: "center", opacity: head, color: "#F2EEE4", whiteSpace: "nowrap" }}>
        <span style={{ ...heavy, fontSize: 64 }}>WHY PROS "CHOKE"</span>
        <span style={{ ...light, fontSize: 44, marginLeft: 18 }}>THE REASONS, RANKED</span>
      </div>
      <div style={{ position: "absolute", left: 0, width: 1920, top: 244, textAlign: "center", opacity: note, color: "#B9B4AA", ...light, fontSize: 40, letterSpacing: 0 }}>
        The 2026 final wasn't one of these. Gen.G were clear favourites.
      </div>
      {R.map((r, i) => {
        const t = interpolate(f, [r.at, r.at + 12], [0, 1], { ...clamp, easing: easeOut });
        if (t <= 0) return null;
        const lit = i === cur, col = lit ? GOLD : "#F2EEE4", y = Y0 + i * PY;
        const vo = interpolate(f, [r.vAt, r.vAt + 8], [0, 1], clamp);
        return (
          <div key={i} style={{ position: "absolute", left: 0, top: y + (1 - t) * 70, width: 1920, height: 70, opacity: t }}>
            <div style={{ position: "absolute", left: XN - 120, width: 120, textAlign: "right", color: col, ...light, fontSize: FS }}>{i + 1}.</div>
            <div style={{ position: "absolute", left: XL, color: col, ...heavy, fontStyle: lit ? "italic" : "normal", fontSize: FS, whiteSpace: "nowrap" }}>{r.t}</div>
            <div style={{ position: "absolute", left: XV, color: lit ? GOLD : "#B9B4AA", ...light, fontSize: FS, whiteSpace: "nowrap", opacity: vo }}>{r.v}</div>
          </div>
        );
      })}
      <Subs show={sub} ids={["V1", "V2", "V3", "V3b"]} texts={CV.texts} clock={CV} />
    </AbsoluteFill>
  );
};

/* ---------------------------------------- quote styles (ay draft 6 note 12) ----------------------------------------
 * QuoteOverFootage. Ref: Jxmy "The NBA Needs To Fix This Problem" (3hZ6Su5PVnI) x02 quote-subtitles-over-footage, 3:01-3:11
 * (video-research/jxmy-graphics/videos/3hZ6Su5PVnI/graphs/x02_quote-subtitle_quote-subtitles-over-footage/): the player's
 * footage full frame, one short quoted phrase at a time in heavy wide white caps-and-lowercase with straight quote marks,
 * centred a little below the middle, cut on (no fade), each phrase held while it is read, then the next replaces it.
 * CommentCard. Ref: Jxmy "The Greatest MVP Race of Our Time" (GPH4nK5sQ-8) x10 tweet-quote-on-dark, 15:06-15:16: a flat
 * dark slate, a small avatar square and a blurred user name top left, the comment in plain grey lowercase sans, nothing
 * else on screen. Used for viewer or fan comments (the name stays blurred). */
export const QuoteOverFootage: React.FC<{ bg: React.ReactNode; lines: { text: string; from: number; to: number }[]; dim?: number }> = ({ bg, lines, dim = 0.25 }) => {
  const f = useCurrentFrame();
  const cur = lines.find((l) => f >= l.from && f < l.to);
  return (
    <AbsoluteFill>
      {bg}
      <AbsoluteFill style={{ background: `rgba(0,0,0,${dim})` }} />
      {cur && (
        <div style={{ position: "absolute", left: 80, right: 80, top: 560, textAlign: "center", color: "#FFFFFF", fontFamily: "Archivo Black, Arial Black, sans-serif",
          fontSize: 76, letterSpacing: 1, lineHeight: 1.1, transform: "scaleX(1.12)", textShadow: "0 2px 10px rgba(0,0,0,0.45)" }}>"{cur.text}"</div>
      )}
    </AbsoluteFill>
  );
};

export const CommentCard: React.FC<{ text: string; from: number; avatar?: string }> = ({ text, from, avatar }) => {
  const f = useCurrentFrame();
  if (f < from) return <AbsoluteFill style={{ background: "#16191C" }} />;
  return (
    <AbsoluteFill style={{ background: "#16191C" }}>
      <div style={{ position: "absolute", left: 90, top: 400, width: 44, height: 44, borderRadius: 6, overflow: "hidden", background: "#3A3F45", filter: "blur(3px)" }}>
        {avatar && <Img src={staticFile(avatar)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />}
      </div>
      <div style={{ position: "absolute", left: 152, top: 408, width: 230, height: 26, borderRadius: 4, background: "repeating-linear-gradient(90deg, #C9CDD2 0 9px, #6E747B 9px 14px, #C9CDD2 14px 22px, #2A2E33 22px 26px)", filter: "blur(2px)", opacity: 0.8 }} />
      <div style={{ position: "absolute", left: 152, top: 470, right: 90, color: "#C9CDD2", fontFamily: "Liberation Sans, Arial, sans-serif", fontSize: 40, lineHeight: 1.45 }}>{text}</div>
    </AbsoluteFill>
  );
};

/* ---------------------------------------- peaking, one graph (ay draft 6 notes 23-24, 28) ----------------------------------------
 * Ref: Jxmy "NKrTSqZXOI8" g08 line-chart offense-years-add-series, 6:41-7:27 (video-research/jxmy-graphs/videos/NKrTSqZXOI8/
 * graphs/g08_line-chart_offense-years-add-series-annotations/): black ground, bold italic title top left, thin axes with small
 * tick numbers, a thin line that draws left to right, the series name in light italic caps at the top of the plot; the
 * second series comes in coloured with "X" between the names while the first steps back to grey. Logos at the line ends
 * instead of arrows (ay n23). Data: analysis/models-v2/n3_graph_t1_geng_worlds_vs_korea_tpr.csv (Worlds performance rating
 * minus Korea performance rating, Elo points, each year's games only). TIMING IS A PLACEHOLDER until the line is scripted. */
const PKY = [2022, 2023, 2024, 2025, 2026];
const PK = { t1: [56, 350, 295, 60, 20], gen: [-90, -5, -138, -42, 55] };
export const PEAK_DUR = 300;
export const PeakingLines: React.FC<{ sub?: boolean; cues?: { t1: number; gen: number } }> = ({ cues = { t1: 20, gen: 140 } }) => {
  const f = useCurrentFrame();
  const X0 = 260, X1 = 1560, Y0 = 210, Y1 = 900, VMIN = -200, VMAX = 400;
  const xv = (i: number) => X0 + 60 + (i * (X1 - X0 - 120)) / 4, yv = (v: number) => Y1 - ((v - VMIN) / (VMAX - VMIN)) * (Y1 - Y0);
  const SANS = "Liberation Sans, Arial, Helvetica, sans-serif";
  const head = interpolate(f, [0, 10], [0, 1], clamp);
  const d1 = interpolate(f, [cues.t1, cues.t1 + 60], [0, 4], clamp), d2 = interpolate(f, [cues.gen, cues.gen + 60], [0, 4], clamp);
  const back = interpolate(f, [cues.gen, cues.gen + 12], [0, 1], clamp);
  const path = (vals: number[], d: number) => {
    const pts: string[] = [];
    for (let i = 0; i <= Math.floor(d); i++) pts.push(`${xv(i)},${yv(vals[i])}`);
    const fr = d - Math.floor(d), i = Math.floor(d);
    if (fr > 0 && i < 4) pts.push(`${xv(i) + (xv(i + 1) - xv(i)) * fr},${yv(vals[i] + (vals[i + 1] - vals[i]) * fr)}`);
    return pts.join(" ");
  };
  const T1C = "#F2EEE4", GC = "#E2AE3A";
  const t1col = back > 0.5 ? "#6B6B6B" : T1C;
  const endO = (d: number) => interpolate(d, [3.8, 4], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: "#0B0B0B" }}>
      <div style={{ position: "absolute", left: 300, top: 50, color: "#F2EEE4", fontFamily: SANS, fontWeight: 700, fontStyle: "italic", fontSize: 50, opacity: head }}>T1 AND GEN.G AT WORLDS</div>
      <div style={{ position: "absolute", left: X0, width: X1 - X0, top: 150, textAlign: "center", fontFamily: SANS, fontStyle: "italic", fontSize: 26, opacity: head }}>
        <span style={{ color: back > 0.5 ? "#9A9A9A" : T1C }}>HOW MUCH STRONGER THAN IN KOREA (ELO POINTS)</span>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: head }}>
        <line x1={X0} x2={X0} y1={Y0} y2={Y1} stroke="#DADADA" strokeWidth={2} />
        <line x1={X0} x2={X1} y1={Y1} y2={Y1} stroke="#DADADA" strokeWidth={2} />
        {[-200, -100, 0, 100, 200, 300, 400].map((v) => (
          <text key={v} x={X0 - 14} y={yv(v) + 7} textAnchor="end" fontFamily={SANS} fontSize={20} fill="#BDBDBD">{v > 0 ? `+${v}` : v}</text>))}
        <line x1={X0} x2={X1} y1={yv(0)} y2={yv(0)} stroke="#DADADA" strokeOpacity={0.5} strokeWidth={2} strokeDasharray="8 8" />
        <text x={X0 + 16} y={yv(0) - 12} textAnchor="start" fontFamily={SANS} fontStyle="italic" fontSize={22} fill="#BDBDBD">SAME AS IN KOREA</text>
        {PKY.map((y, i) => <text key={y} x={xv(i)} y={Y1 + 34} textAnchor="middle" fontFamily={SANS} fontSize={22} fill="#BDBDBD">{y}</text>)}
        <text x={(X0 + X1) / 2} y={Y1 + 76} textAnchor="middle" fontFamily={SANS} fontSize={22} fill="#DADADA">WORLDS</text>
        {d1 > 0 && <polyline points={path(PK.t1, d1)} fill="none" stroke={t1col} strokeWidth={4} strokeLinejoin="round" />}
        {d2 > 0 && <polyline points={path(PK.gen, d2)} fill="none" stroke={GC} strokeWidth={4} strokeLinejoin="round" />}
      </svg>
      <Img src={staticFile("logos/T1.png")} style={{ position: "absolute", left: xv(4) + 28, top: yv(PK.t1[4]) - 34 + 30, width: 68, height: 68, objectFit: "contain", opacity: endO(d1) }} />
      <Img src={staticFile("logos/GenG.png")} style={{ position: "absolute", left: xv(4) + 28, top: yv(PK.gen[4]) - 34 - 30, width: 68, height: 68, objectFit: "contain", opacity: endO(d2) }} />
    </AbsoluteFill>
  );
};
