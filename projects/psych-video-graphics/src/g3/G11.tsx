/* G11 (10 Dec, ay BB1): "if you ask the comments, that makes him a choker" -> real YouTube comments pile up.
 * Reference: Jxmy WyYOm44eQyI x02 comment-bubbles (video-research/jxmy-graphics/videos/WyYOm44eQyI/graphs/x02_*, strip_p01):
 * dark ground, white rounded bubbles with a small avatar + name line, popping in every ~0.5 s at scattered spots and
 * overlapping into a pile. Our League video's CommentPile (Overlays.tsx) used the same look at ~2x text for phones.
 * Text is word for word from YouTube comments under the Worlds 2026 final videos (comments-panel/PANEL-PICKS.md);
 * the source line shows likes, not the commenter's handle. */
import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { INTER } from "./jx";
import { Concrete, clamp } from "./lk";
import { voClock9 } from "./P9";

const C = voClock9(["O4"]);
export const G11_CM_DUR = C.dur + 15;
const safe = (i: number, t: string, n = 1) => { try { return C.wa(i, t, n); } catch { return 99999; } };
const CM = [
  { t: "Chovy is not beating the choking allegations.", likes: 91, x: 150, y: 120, w: 980 },
  { t: "Insane that Faker actually did better against Knight than Chovy. Choky was invisible the whole series.", likes: 141, x: 860, y: 300, w: 960 },
  { t: "Chokey reclaiming his title once more!", likes: 31, x: 110, y: 470, w: 860 },
  { t: "The annual return of chokey is a law of nature", likes: 21, x: 760, y: 640, w: 1000 },
  { t: "chovy choker!", likes: 2, x: 260, y: 820, w: 600 },
];
export const ChovyComments: React.FC<{ sub?: boolean }> = () => {
  const f = useCurrentFrame();
  const t0 = safe(0, "comments"), tEnd = Math.min(safe(0, "fair"), t0 + 150);
  const step = Math.max(8, Math.min(16, (Math.min(safe(0, "choker"), tEnd) - t0 + 10) / CM.length));
  const push = interpolate(f, [t0, tEnd + 20], [1, 1.04], clamp);
  return (
    <AbsoluteFill>
      <Concrete />
      <AbsoluteFill style={{ transform: `scale(${push})` }}>
        {CM.map((c, i) => {
          const a = t0 + i * step, o = interpolate(f, [a, a + 6], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          const s = interpolate(f, [a, a + 6], [0.86, 1], { ...clamp, easing: Easing.out(Easing.back(1.6)) });
          return (
            <div key={i} style={{ position: "absolute", left: c.x, top: c.y, maxWidth: c.w, opacity: o, transform: `scale(${s})`, transformOrigin: "10% 50%",
              background: "#F4F4F2", borderRadius: 28, padding: "22px 34px 26px 30px", display: "flex", gap: 22, alignItems: "flex-start" }}>
              <div style={{ width: 58, height: 58, borderRadius: "50%", background: "#9AA0A8", flex: "0 0 auto", marginTop: 4 }} />
              <div>
                <div style={{ fontFamily: INTER, fontWeight: 700, fontSize: 24, letterSpacing: 1.5, color: "#6B7380", marginBottom: 6 }}>YOUTUBE COMMENT · {c.likes} LIKES</div>
                <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: 46, lineHeight: 1.18, color: "#1B1E25" }}>{c.t}</div>
              </div>
            </div>);
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
