// Psychology video, draft 2 (built 1 Dec 2026 from script DRAFT-3). Every shot type here is a League video
// component (draft/Overlays.tsx) or plain footage: no Ken Burns, no shake, no stills pretending to be footage
// (ay 1 Dec 19:52). Media lives in public/_local (never pushed). timeline.json is written by plan_psych.py.
import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { ArticlePage, ChapterTitle, TextReveal, TypedNumber } from "../draft/Overlays";
import T from "./timeline.json";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const BEBAS = "Bebas Neue";
const INK = "#F2F2EE";
const TEAL = "#3FD0B5";

type Sub = { t0: number; t1: number; text: string };
type Visual =
  | { type: "video"; src: string; start?: number; rate?: number; muted?: boolean; dim?: number }
  | { type: "graphic"; src: string; start?: number; rate?: number }
  | { type: "article"; title: string; kicker: string; before: string; mark: string; after: string; markAt: number }
  | { type: "reveal"; before: string; mark: string; after: string; markAt: number; scroll: string; scrollAt: number; scrollEnd: number }
  | { type: "number"; text: string; sub?: string; at?: number; bg?: Visual }
  | { type: "chapter"; text: string; bg?: Visual }
  | { type: "words"; lines: Sub[]; bg?: Visual; size?: number }
  | { type: "image"; src: string; dim?: number }
  | { type: "rows"; title: string; sub: string; cols: [string, string]; rows: { name: string; a: string; b: string; note?: string; hi?: boolean; down?: boolean }[]; step?: number }
  | { type: "outro"; lines: string[] };
type Seg = { from: number; dur: number; kind: string; id: string; vo?: string; voDur?: number; visual: Visual; subs?: Sub[]; tag?: { name: string; detail: string; top?: number }; clipAudio?: { src: string; start: number; vol: number }; fadeIn?: number; fadeOut?: number };

const s2f = (s: number) => Math.round(s * 30);

// the League video's ground (samples/Climb.tsx), copied so this entry does not pull in the League VO timing
const Concrete: React.FC = () => (
  <AbsoluteFill style={{ background: "#0F1012" }}>
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <filter id="blot"><feTurbulence type="fractalNoise" baseFrequency="0.004" numOctaves={3} seed={4} />
        <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.35 -0.08" /></filter>
      <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={9} />
        <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.09 0" /></filter>
      <rect width={1920} height={1080} filter="url(#blot)" />
      <rect width={1920} height={1080} filter="url(#grain)" />
    </svg>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.6) 100%)" }} />
  </AbsoluteFill>
);


const V: React.FC<{ v: Visual; dur: number }> = ({ v, dur }) => {
  if (v.type === "video")
    return (
      <AbsoluteFill style={{ background: "#000" }}>
        <OffthreadVideo src={staticFile(v.src)} startFrom={s2f(v.start ?? 0)} playbackRate={v.rate ?? 1} muted={v.muted ?? true}
          style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        {v.dim ? <AbsoluteFill style={{ background: `rgba(10,12,16,${v.dim})` }} /> : null}
      </AbsoluteFill>
    );
  if (v.type === "graphic")
    return <AbsoluteFill style={{ background: "#0E1116" }}><OffthreadVideo src={staticFile(v.src)} startFrom={s2f(v.start ?? 0)} playbackRate={v.rate ?? 1} muted style={{ width: "100%", height: "100%" }} /></AbsoluteFill>;
  if (v.type === "article") return <ArticlePage {...v} markAt={s2f(v.markAt)} />;
  if (v.type === "reveal") return <TextReveal {...v} markAt={s2f(v.markAt)} scrollAt={s2f(v.scrollAt)} scrollEnd={s2f(v.scrollEnd)} />;
  if (v.type === "number")
    return <AbsoluteFill>{v.bg && <V v={{ ...v.bg, dim: 0.35 } as Visual} dur={dur} />}<TypedNumber text={v.text} sub={v.sub} at={s2f(v.at ?? 0.2)} subAt={s2f((v.at ?? 0.2) + 0.6)} /></AbsoluteFill>;
  if (v.type === "chapter") return <AbsoluteFill>{v.bg && <V v={v.bg} dur={dur} />}<ChapterTitle text={v.text} at={4} size={Math.min(180, Math.round(1500 / (0.56 * v.text.length)))} /></AbsoluteFill>;
  if (v.type === "image")
    return <AbsoluteFill style={{ background: "#000" }}><Img src={staticFile(v.src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      {v.dim ? <AbsoluteFill style={{ background: `rgba(10,12,16,${v.dim})` }} /> : null}</AbsoluteFill>;
  if (v.type === "rows") return <Rows {...v} />;
  if (v.type === "outro")
    return <AbsoluteFill><Concrete /><AbsoluteFill style={{ alignItems: "center", justifyContent: "center", gap: 28 }}>
      {v.lines.map((l, i) => <div key={i} style={{ fontFamily: i ? "Inter" : BEBAS, fontSize: i ? 30 : 110, letterSpacing: i ? 0 : 3, color: i ? "#9BA3AE" : INK }}>{l}</div>)}
    </AbsoluteFill></AbsoluteFill>;
  if (v.type === "words") return <AbsoluteFill>{v.bg && <V v={{ ...v.bg, dim: 0.45 } as Visual} dur={dur} />}<Words lines={v.lines} size={v.size} /></AbsoluteFill>;
  return null;
};

/** a table that builds one row at a time (League look: Concrete ground, Bebas, one teal accent) */
const Rows: React.FC<{ title: string; sub: string; cols: [string, string]; rows: { name: string; a: string; b: string; note?: string; hi?: boolean; down?: boolean }[]; step?: number }> = ({ title, sub, cols, rows, step = 1.1 }) => {
  const f = useCurrentFrame();
  const tO = interpolate(f, [0, 8], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <Concrete />
      <div style={{ position: "absolute", left: 0, right: 0, top: 90, textAlign: "center", opacity: tO }}>
        <div style={{ display: "inline-block", background: INK, color: "#111", fontFamily: BEBAS, fontSize: 64, letterSpacing: 3, padding: "4px 26px" }}>{title}</div>
        <div style={{ fontFamily: BEBAS, fontSize: 32, letterSpacing: 2, color: "#9BA3AE", marginTop: 14 }}>{sub}</div>
      </div>
      <div style={{ position: "absolute", left: 420, right: 420, top: 300, display: "flex", fontFamily: BEBAS, fontSize: 34, letterSpacing: 2, color: "#9BA3AE", opacity: tO }}>
        <div style={{ flex: 1.3 }} /><div style={{ flex: 1, textAlign: "center" }}>{cols[0]}</div><div style={{ flex: 1, textAlign: "center" }}>{cols[1]}</div><div style={{ flex: 1.4 }} />
      </div>
      {rows.map((r, i) => {
        const at = s2f(0.4 + i * step);
        const o = interpolate(f, [at, at + 8], [0, 1], { ...clamp, easing: Easing.bezier(0.16, 1, 0.3, 1) });
        const bo = interpolate(f, [at + 12, at + 20], [0, 1], clamp);
        const col = r.hi ? TEAL : INK;
        return (
          <div key={i} style={{ position: "absolute", left: 420, right: 420, top: 360 + i * 108, height: 92, display: "flex", alignItems: "center", opacity: o,
            transform: `translateX(${(1 - o) * -40}px)`, borderBottom: "2px solid rgba(242,242,238,0.12)" }}>
            <div style={{ flex: 1.3, fontFamily: BEBAS, fontSize: 62, letterSpacing: 2, color: col }}>{r.name}</div>
            <div style={{ flex: 1, textAlign: "center", fontFamily: BEBAS, fontSize: 62, color: "#9BA3AE" }}>{r.a}</div>
            <div style={{ flex: 1, textAlign: "center", fontFamily: BEBAS, fontSize: 70, color: r.hi ? TEAL : r.down ? "#E8625A" : INK, opacity: bo }}>{r.b}</div>
            <div style={{ flex: 1.4, fontFamily: "Inter", fontWeight: 600, fontSize: 26, color: col, opacity: bo }}>{r.note ?? ""}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** quote lines in the middle of the frame, each shown only while it's being said (ay 1 Dec: no long holds) */
const Words: React.FC<{ lines: Sub[]; size?: number }> = ({ lines, size = 64 }) => {
  const f = useCurrentFrame() / 30;
  const l = lines.find((x) => f >= x.t0 && f < x.t1);
  if (!l) return null;
  const o = interpolate(f, [l.t0, l.t0 + 0.15], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", padding: "0 220px" }}>
      <div style={{ fontFamily: "Inter", fontWeight: 600, fontSize: size, lineHeight: 1.3, color: INK, textAlign: "center", opacity: o, textShadow: "0 3px 0 rgba(0,0,0,0.5)" }}>{l.text}</div>
    </AbsoluteFill>
  );
};

/** our subtitles for interview and stream clips: bottom centre, two lines max */
const Subs: React.FC<{ subs: Sub[] }> = ({ subs }) => {
  const f = useCurrentFrame() / 30;
  const s = subs.find((x) => f >= x.t0 && f < x.t1);
  if (!s) return null;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 96, display: "flex", justifyContent: "center" }}>
      <div style={{ maxWidth: 1400, fontFamily: "Inter", fontWeight: 600, fontSize: 44, lineHeight: 1.3, color: INK, textAlign: "center",
        background: "rgba(10,12,16,0.62)", padding: "10px 26px", borderRadius: 6 }}>{s.text}</div>
    </div>
  );
};

/** name tag, League style (Bebas, cut in by a wipe) */
const Tag: React.FC<{ name: string; detail: string; top?: number }> = ({ name, detail, top = 120 }) => {
  const f = useCurrentFrame();
  const a = interpolate(f, [6, 12], [0, 1], { ...clamp, easing: Easing.bezier(0.16, 1, 0.3, 1) });
  const o = interpolate(f, [120, 130], [1, 0], clamp);
  return (
    <div style={{ position: "absolute", left: 120, top, fontFamily: BEBAS, fontSize: 52, letterSpacing: 2, color: INK, opacity: o,
      textShadow: "0 2px 0 rgba(0,0,0,0.35)", clipPath: `inset(0 ${100 - 100 * a}% 0 0)`, whiteSpace: "nowrap" }}>
      <span style={{ color: TEAL }}>{name}</span><span style={{ opacity: 0.6, margin: "0 14px" }}>|</span>{detail}
    </div>
  );
};

const FadeIn: React.FC<{ n: number; out?: number; dur?: number; children: React.ReactNode }> = ({ n, out = 0, dur = 0, children }) => {
  const f = useCurrentFrame();
  const a = n ? interpolate(f, [0, n], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  const b = out ? interpolate(f, [dur - out, dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  return <AbsoluteFill style={{ opacity: Math.min(a, b) }}>{children}</AbsoluteFill>;
};

export const PSYCH_TOTAL = (T as any).total as number;
// d12.1 (11 Dec): clipAudio.aDur (frames) ends a clip's sound before its picture ends, with the same tail fade, so a
// picture tail of 0.5 s never carries the start of the caster's next word (gold card "Bin", Elder clip "Canyon")
// final cut (ay W5, 7 Dec): under a talking clip the music dips to 0.35 of its level (about -9 dB) with 0.5 s ramps
const DUCKS: [number, number][] = ((T as any).ducks ?? []) as [number, number][];
const duck = (F: number) => { let g = 1; for (const [a, d] of DUCKS) { const r = 15; const x = F < a - r || F > a + d + r ? 1 : F < a ? 1 - 0.65 * (F - (a - r)) / r : F > a + d ? 0.35 + 0.65 * (F - (a + d)) / r : 0.35; g = Math.min(g, x); } return g; };
const SWELLS: [number, number][] = ((T as any).swells ?? []) as [number, number][];
// merged hold runs (back-to-back holds are one run), lifted x1.8 (about +5 dB) with 8-frame ramps
const SW: [number, number][] = SWELLS.reduce((acc: [number, number][], [a, d]) => { const l = acc[acc.length - 1]; if (l && l[0] + l[1] === a) l[1] += d; else acc.push([a, d]); return acc; }, []);
const swell = (F: number) => { let g = 1; for (const [a, d] of SW) { const r = 8; const x = F < a || F > a + d ? 1 : F < a + r ? 1 + 0.8 * (F - a) / r : F > a + d - r ? 1 + 0.8 * (a + d - F) / r : 1.8; g = Math.max(g, x); } return g; };
export const PsychDraft: React.FC = () => {
  const segs = (T as any).segs as Seg[];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {segs.map((s, i) => (
        <Sequence key={i} from={s.from} durationInFrames={s.dur}>
          {s.fadeIn || s.fadeOut ? <FadeIn n={s.fadeIn ?? 0} out={s.fadeOut ?? 0} dur={s.dur}><V v={s.visual} dur={s.dur} /></FadeIn> : <V v={s.visual} dur={s.dur} />}
          {s.tag && <Tag {...s.tag} />}
          {s.subs && <Subs subs={s.subs} />}
          {s.clipAudio && <Audio src={staticFile(s.clipAudio.src)} startFrom={s2f(s.clipAudio.start)} volume={(fr) => s.clipAudio!.vol * (s.fadeIn ? Math.min(1, fr / s.fadeIn) : 1) * (s.fadeOut ? Math.max(0, Math.min(1, (s.dur - fr) / s.fadeOut)) : 1) * ((s.clipAudio as any).tail ? Math.max(0, Math.min(1, (s.dur - fr) / (s.clipAudio as any).tail)) : 1) * ((s.clipAudio as any).aDur ? Math.max(0, Math.min(1, ((s.clipAudio as any).aDur - fr) / ((s.clipAudio as any).tail || 4))) : 1)} />}
        </Sequence>
      ))}
      {segs.filter((s) => s.vo).map((s, i) => (
        <Sequence key={"v" + i} from={s.from} durationInFrames={s.voDur ?? s.dur}><Audio src={staticFile(s.vo!)} /></Sequence>
      ))}
      {/* 9.9 (sound transitions, ay 6 Dec 16:17): a bed can carry its own fade in/out in frames, so music comes back slowly
          after a clip instead of at full level with the voice. Audio only: the picture code is frozen in PsychDraft.picture-v99.tsx
          for the scene cache (pass it with --code) */}
      {((T as any).music as { from: number; dur: number; src: string; vol: number; start?: number; fadeIn?: number; fadeOut?: number }[]).map((m, i) => (
        <Sequence key={"m" + i} from={m.from} durationInFrames={m.dur}><Audio src={staticFile(m.src)} startFrom={s2f(m.start ?? 0)}
          volume={(fr) => m.vol * Math.min(1, fr / (m.fadeIn ?? 15), (m.dur - fr) / (m.fadeOut ?? 15)) * duck(m.from + fr) * swell(m.from + fr)} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
