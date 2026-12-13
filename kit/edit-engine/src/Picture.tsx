import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { THEME, clamp, s2f } from "./theme";
import type { Seg, Sub, Timeline, Visual } from "./types";
import { Bars } from "./graphics/Bars";
import { Scatter } from "./graphics/Scatter";
import { BigNumber, Chapter, Outro, Words } from "./graphics/Cards";
import T from "./timeline.json";

// The picture of every segment. Everything here is part of every scene's cache key (scene_render.mjs --code):
// editing this file re-renders the whole video. Put a scene's own look in its visual's data, not in shared code.
// Footage is always muted here; its sound is placed by Sound.tsx (clipAudio), so the picture renders without audio.

const V: React.FC<{ v: Visual }> = ({ v }) => {
  if (v.type === "video")
    return (
      <AbsoluteFill style={{ background: "#000" }}>
        <OffthreadVideo src={staticFile(v.src)} startFrom={s2f(v.start ?? 0)} playbackRate={v.rate ?? 1} muted
          style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        {v.dim ? <AbsoluteFill style={{ background: `rgba(10,12,16,${v.dim})` }} /> : null}
      </AbsoluteFill>
    );
  if (v.type === "graphic") // a graphic rendered elsewhere into a video file
    return <AbsoluteFill style={{ background: THEME.ground }}><OffthreadVideo src={staticFile(v.src)} startFrom={s2f(v.start ?? 0)} playbackRate={v.rate ?? 1} muted style={{ width: "100%", height: "100%" }} /></AbsoluteFill>;
  if (v.type === "image")
    return <AbsoluteFill style={{ background: "#000" }}><Img src={staticFile(v.src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      {v.dim ? <AbsoluteFill style={{ background: `rgba(10,12,16,${v.dim})` }} /> : null}</AbsoluteFill>;
  if (v.type === "bars") return <Bars {...v} />;
  if (v.type === "scatter") return <Scatter {...v} />;
  if (v.type === "number") return <AbsoluteFill style={{ background: THEME.ground }}>{v.bg && <V v={{ ...v.bg, dim: 0.35 } as Visual} />}<BigNumber text={v.text} sub={v.sub} at={s2f(v.at ?? 0.2)} /></AbsoluteFill>;
  if (v.type === "chapter") return <AbsoluteFill style={{ background: THEME.ground }}>{v.bg && <V v={v.bg} />}<Chapter text={v.text} /></AbsoluteFill>;
  if (v.type === "words") return <AbsoluteFill style={{ background: THEME.ground }}>{v.bg && <V v={{ ...v.bg, dim: 0.45 } as Visual} />}<Words lines={v.lines} size={v.size} /></AbsoluteFill>;
  if (v.type === "outro") return <Outro lines={v.lines} />;
  return null;
};

/** subtitles for a talking clip: bottom centre, two lines at most */
const Subs: React.FC<{ subs: Sub[] }> = ({ subs }) => {
  const t = useCurrentFrame() / 30;
  const s = subs.find((x) => t >= x.t0 && t < x.t1);
  if (!s) return null;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 96, display: "flex", justifyContent: "center" }}>
      <div style={{ maxWidth: 1400, fontFamily: THEME.body, fontWeight: 600, fontSize: 44, lineHeight: 1.3, color: THEME.ink, textAlign: "center",
        background: "rgba(10,12,16,0.62)", padding: "10px 26px", borderRadius: 6 }}>{s.text}</div>
    </div>
  );
};

/** name tag (credit for someone else's footage): wipes in, fades out after 4 s */
const Tag: React.FC<{ name: string; detail: string; top?: number }> = ({ name, detail, top = 120 }) => {
  const f = useCurrentFrame();
  const a = interpolate(f, [6, 12], [0, 1], { ...clamp, easing: Easing.bezier(0.16, 1, 0.3, 1) });
  const o = interpolate(f, [120, 130], [1, 0], clamp);
  return (
    <div style={{ position: "absolute", left: 120, top, fontFamily: THEME.display, fontSize: 52, letterSpacing: 2, color: THEME.ink, opacity: o,
      clipPath: `inset(0 ${100 - 100 * a}% 0 0)`, whiteSpace: "nowrap" }}>
      <span style={{ color: THEME.accent }}>{name}</span><span style={{ opacity: 0.6, margin: "0 14px" }}>|</span>{detail}
    </div>
  );
};

const Fade: React.FC<{ n: number; out: number; dur: number; children: React.ReactNode }> = ({ n, out, dur, children }) => {
  const f = useCurrentFrame();
  const a = n ? interpolate(f, [0, n], [0, 1], clamp) : 1;
  const b = out ? interpolate(f, [dur - out, dur], [1, 0], clamp) : 1;
  return <AbsoluteFill style={{ opacity: Math.min(a, b) }}>{children}</AbsoluteFill>;
};

export const Picture: React.FC = () => {
  const segs = (T as unknown as Timeline).segs as Seg[];
  return (
    <AbsoluteFill>
      {segs.map((s, i) => (
        <Sequence key={i} from={s.from} durationInFrames={s.dur}>
          {s.fadeIn || s.fadeOut ? <Fade n={s.fadeIn ?? 0} out={s.fadeOut ?? 0} dur={s.dur}><V v={s.visual} /></Fade> : <V v={s.visual} />}
          {s.tag && <Tag {...s.tag} />}
          {s.subs && <Subs subs={s.subs} />}
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
