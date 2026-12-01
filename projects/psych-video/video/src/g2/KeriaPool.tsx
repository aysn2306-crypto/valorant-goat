// Line 49h: by game five of T1 vs Anyone's Legend (Worlds 2025 QF), Keria's four most played champions were already gone,
// so he last-picked Seraphine (3 pro games before it), and T1 still won.
// Reference: MachineLoLing "Top Champion Blindability" 07:48-07:57, icon rows: the player's portrait and name on the left,
// a row of champion icons with two rows of small mono value tags under them (red, then cyan, labelled at the left),
// a big figure with a one-line caption on the right, and a two-colour legend box top right
// (video-research/chart-refs-2026-11-18/02-machinelol-top-champion-blindability/graphs/02_stacked-panels-icon-rows_07m56s.jpg).
// Data: script/CHECK-DRAFT2.1.md (Keria's pool before 31 Oct 2025: Nautilus 65, Rakan 61, Braum 57, Leona 56; Seraphine 3);
// games each was played in from Leaguepedia PicksAndBansS7 (Rakan G1 T1, Braum G1 AL, Nautilus G2 T1, Leona G4 AL).
import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { Icon, MLGround, Tag } from "../ml";
import { ScratchSub, Source, pop, prog, wordAt } from "../kit";

const LINE = "At Worlds last year, by game five of T1's quarter final, Keria's four most played champions were already gone, so he last picked Seraphine, a champion he'd played three times in pro play, and T1 still won.";
const SEC = 10.0, N = 37;
export const L49H_DUR = Math.round(SEC * 30) + 30;

const TOP4 = [
  { slug: "Nautilus", n: 65, game: "G2" },
  { slug: "Rakan", n: 61, game: "G1" },
  { slug: "Braum", n: 57, game: "G1" },
  { slug: "Leona", n: 56, game: "G4" },
];
const S = 116, GAP = 20, IX = 420;

const TagLabels: React.FC<{ top: number; o: number; a: string; b?: string }> = ({ top, o, a, b }) => (
  <div style={{ position: "absolute", left: IX - 150, top, width: 130, textAlign: "right", fontFamily: F.body, fontSize: 22, color: C.mlMute, opacity: o, lineHeight: "40px" }}>
    <div>{a}</div>{b && <div>{b}</div>}
  </div>
);

export const KeriaPool: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const f = useCurrentFrame();
  const w = (n: number) => wordAt(SEC, N, n);
  const head = prog(f, 0, 10);
  const r1 = prog(f, 6, 16);
  const goneAt = (i: number) => w(17) + i * 5;
  const allGone = prog(f, goneAt(3) + 4, goneAt(3) + 12);
  const r2 = Math.min(1, pop(f, w(23)));
  const three = prog(f, w(29), w(29) + 8);
  const won = prog(f, w(35), w(35) + 8);
  const Y1 = 250, Y2 = 640;
  return (
    <AbsoluteFill>
      <MLGround />
      <div style={{ position: "absolute", left: 90, top: 64, fontFamily: F.body, fontWeight: 600, fontSize: 26, color: C.mlText, opacity: head }}>
        T1 vs Anyone's Legend · Worlds 2025 quarter-final · <span style={{ color: C.mlGold }}>game 5</span>
      </div>
      {/* legend box, top right */}
      <div style={{ position: "absolute", right: 70, top: 46, background: C.mlPanel, padding: "14px 22px", borderRadius: 6, fontFamily: F.body, fontWeight: 500, fontSize: 24, lineHeight: 1.6, opacity: head }}>
        <div style={{ color: C.mlCyan }}>pro games before the series</div>
        <div style={{ color: C.mlRed }}>already played this series</div>
      </div>
      {/* player */}
      <div style={{ position: "absolute", left: 90, top: Y1 - 6, width: 160, textAlign: "center", opacity: r1 }}>
        <div style={{ width: 150, height: 150, borderRadius: 8, overflow: "hidden", background: "#24303A", margin: "0 auto", boxShadow: "0 0 0 1px rgba(255,255,255,0.12)" }}>
          <Img src={staticFile("players/keria.png")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "top" }} />
        </div>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 30, color: C.mlText, marginTop: 10 }}>Keria</div>
      </div>
      <TagLabels top={Y1 + S + 12} o={prog(f, w(12), w(12) + 8)} a="games" b={f >= goneAt(0) ? "played in" : undefined} />
      {TOP4.map((c, i) => {
        const s = Math.min(1, pop(f, w(12) + i * 3));
        const tagO = prog(f, w(13) + i * 3, w(13) + i * 3 + 6);
        const g = prog(f, goneAt(i), goneAt(i) + 8);
        return (
          <div key={c.slug} style={{ position: "absolute", left: IX + i * (S + GAP), top: Y1, width: S, display: "flex", flexDirection: "column", alignItems: "center", gap: 12, opacity: s, transform: `scale(${s})` }}>
            <Icon slug={c.slug} size={S} grey={g} ring={g > 0.5 ? C.mlRed : undefined} />
            <Tag text={String(c.n)} bg={C.mlCyan} size={26} style={{ minWidth: 70, textAlign: "center", opacity: tagO }} />
            <Tag text={c.game} bg={C.mlRed} size={26} style={{ minWidth: 70, textAlign: "center", opacity: g }} />
          </div>
        );
      })}
      <div style={{ position: "absolute", right: 110, top: Y1 + 18, textAlign: "right", opacity: allGone }}>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 92, lineHeight: 1, color: C.mlRed }}>4 of 4</div>
        <div style={{ fontFamily: F.body, fontSize: 26, color: C.mlMute, marginTop: 8 }}>gone before game 5</div>
      </div>
      {/* row 2: the last pick */}
      <div style={{ position: "absolute", left: 90, top: Y2 + 30, width: 160, textAlign: "center", opacity: r2, fontFamily: F.body, fontWeight: 700, fontSize: 26, color: C.mlGold, letterSpacing: 1.5 }}>LAST PICK</div>
      <TagLabels top={Y2 + S + 12} o={r2} a="games" />
      <div style={{ position: "absolute", left: IX, top: Y2, width: S, display: "flex", flexDirection: "column", alignItems: "center", gap: 12, opacity: r2, transform: `scale(${r2})` }}>
        <Icon slug="Seraphine" size={S} ring={C.mlGold} />
        <Tag text="3" bg={C.mlCyan} size={26} style={{ minWidth: 70, textAlign: "center", opacity: three }} />
      </div>
      <div style={{ position: "absolute", left: IX + S + 34, top: Y2 + 36, fontFamily: F.body, fontWeight: 600, fontSize: 34, color: C.mlText, opacity: r2 }}>Seraphine</div>
      <div style={{ position: "absolute", right: 110, top: Y2 + 18, textAlign: "right", opacity: three }}>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 92, lineHeight: 1, color: C.mlCyan }}>3 games</div>
        <div style={{ fontFamily: F.body, fontSize: 26, color: C.mlMute, marginTop: 8 }}>in pro play before it</div>
        <div style={{ marginTop: 18, opacity: won, transform: `translateY(${(1 - won) * 8}px)` }}><Tag text="T1 WON THE SERIES 3-2" bg={C.mlGreen} size={28} /></div>
      </div>
      <Source text="Leaguepedia · Keria's pro games before 31 Oct 2025" left bottom={118} />
      <ScratchSub text={`[49h] ${LINE}`} show={sub} />
    </AbsoluteFill>
  );
};
