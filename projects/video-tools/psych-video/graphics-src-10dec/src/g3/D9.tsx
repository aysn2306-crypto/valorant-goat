// Draft 8 builds (ay draft 7 notes, 2 Dec 2026). Change only what ay named (RULES R1/R2).
//
// [41d] Seery 2010 research page, ay draft 7 note 12 ("zoom in and highlight the part being said").
// Ref: Jxmy "NBA Myths We All Believed Were True" (E-F0qcmdWRA) x03 article-page research-abstract-highlight, 1:27.00-1:30.75
// (video-research/jxmy-graphics/videos/E-F0qcmdWRA/graphs/x03_article-page_research-abstract-highlight/), measured:
//   1:27.00  hard cut from footage to the paper's top: journal line, bold title, authors, page width filling the frame;
//   1:27.25-1:28.25  one quick scroll down (about 1 s) to the finding, pushing in a little as it goes;
//   1:28.25  the finding sits mid frame, marked with a solid magenta block, the text on it turned white;
//   1:28.50-1:30.75  slow push in while it holds; light grey vignette round the edges.
// Narration there paraphrases the finding ("they came back with the same results. It does not."), no author names.
// Ours: the real first page of Seery, Holman & Silver (2010), Journal of Personality and Social Psychology 99(6),
// rendered from the PDF at 300 dpi (public/pages/seery_p1.png, never pushed). One change from the ref, for R4 (screen
// matches the words): each highlighted row sweeps in while ay says its part, instead of all three popping at once.
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { clamp, easeOut, voClock7 } from "./lk";

const K = 300 / 72; // PDF points to sheet pixels
const PAGE_W = 2475, PAGE_H = 3300;
const MAGENTA = "#D20FD2";
type Cam = { f: number; cx: number; cy: number; s: number };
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

// rows of the abstract sentence, PDF points from pdftotext -bbox (x0, x1, yTop, yBottom)
const ROWS = [
  { x0: 260.67, x1: 465.69, y0: 210.51, y1: 217.84 }, // "people with a history of some lifetime adversity reported better"
  { x0: 129.68, x1: 465.67, y0: 220.51, y1: 227.84 }, // "mental health and well-being outcomes than not only people with a high history of adversity but also than"
  { x0: 129.68, x1: 242.54, y0: 230.51, y1: 237.84 }, // "people with no history of adversity."
];

const C41d = voClock7(["41d"]);
export const L41D_SEERY_DUR = C41d.wa(0, "when") + 6;
export const SeeryPage: React.FC<{ sub?: boolean }> = () => {
  const f = useCurrentFrame();
  const { wa } = C41d;
  const psych = wa(0, "psychologists"), ppl = wa(0, "people"), coped = wa(0, "coped"), than = wa(0, "than"), all = wa(0, "all", 1);
  const cams: Cam[] = [
    // opening matched to x03 1:27.00 after the first side-by-side: title big across the frame, authors under it
    { f: 0, cx: 298 * K, cy: 160 * K, s: 1.0 },
    { f: psych, cx: 298 * K, cy: 162 * K, s: 1.02 },
    { f: psych + 30, cx: 297.5 * K, cy: 224 * K, s: 1.22 },
    { f: L41D_SEERY_DUR, cx: 297.5 * K, cy: 224 * K, s: 1.34 },
  ];
  const c = camAt(f, cams);
  const sweeps = [[ppl, coped - 2], [coped, than - 2], [than, all + 4]];
  return (
    <AbsoluteFill style={{ background: "#FFFFFF", overflow: "hidden" }}>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <filter id="hlText" colorInterpolationFilters="sRGB">
          {/* white paper -> magenta, black ink -> white (the ref's white text on the block) */}
          <feColorMatrix type="matrix" values={`${(0xd2 - 255) / 255} 0 0 0 1  0 ${0x0f / 255 - 1} 0 0 1  0 0 ${(0xd2 - 255) / 255} 0 1  0 0 0 1 0`} />
        </filter>
      </svg>
      <div style={{ position: "absolute", left: 0, top: 0, width: PAGE_W, height: PAGE_H, transformOrigin: "0 0", transform: `translate(${960 - c.cx * c.s}px, ${540 - c.cy * c.s}px) scale(${c.s})` }}>
        <Img src={staticFile("pages/seery_p1.png")} style={{ position: "absolute", left: 0, top: 0, width: PAGE_W, height: PAGE_H }} />
        {ROWS.map((r, i) => {
          const t = interpolate(f, sweeps[i], [0, 1], clamp);
          if (t <= 0) return null;
          const x = r.x0 * K - 8, y = r.y0 * K - 7, w = (r.x1 - r.x0) * K + 16, h = (r.y1 - r.y0) * K + 14;
          return (
            <div key={i} style={{ position: "absolute", left: x, top: y, width: w * t, height: h, overflow: "hidden", background: MAGENTA }}>
              <Img src={staticFile("pages/seery_p1.png")} style={{ position: "absolute", left: -x, top: -y, width: PAGE_W, height: PAGE_H, filter: "url(#hlText)" }} />
            </div>
          );
        })}
      </div>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 72% 68% at 50% 50%, rgba(60,60,60,0) 55%, rgba(60,60,60,0.42) 100%)" }} />
    </AbsoluteFill>
  );
};
