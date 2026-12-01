// Draft board used by lines 49b, 49e and 49f.
// Reference: MachineLoLing "The math behind who should pick first" 00:12-00:32, a rebuilt champ select: five round
// portraits down each side with a gold role/name label, a big circle in the middle for the champion being picked,
// a gold title with a rule under it, "?" in the circle while nobody is locked
// (video-research/chart-refs-2026-11-18/01-machinelol-recent-pick-first-draft/sheet-01.jpg).
// Also the same channel's blindability video 00:08-00:10: a thin red line from a pick to the enemy it faces.
import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { C, F } from "../theme";
import { Circle, Tag } from "../ml";
import { clamp, ease, pop, prog } from "../kit";

export type Pick = { champ: string | null; slug: string | null; player: string };
export type Board = { title: string; blue: string; red: string; bluePicks: Pick[]; redPicks: Pick[] };

// Tournament pick order: B1 R1 R2 B2 B3 R3 | R4 B4 B5 R5
export const ORDER: ["b" | "r", number][] = [["b", 0], ["r", 0], ["r", 1], ["b", 1], ["b", 2], ["r", 2], ["r", 3], ["b", 3], ["b", 4], ["r", 4]];

const SLOT = 108, ROW = 148, TOP = 232, SIDE_X = 150;
const BLUE = "#4F8FD8";

export type BoardCues = {
  /** frame each of the 10 picks locks, in ORDER; the last one is the last pick */
  lockAt: number[];
  /** frame the last-pick slot starts pulsing ("PICKING...") */
  pickingAt: number;
  /** the champion in the middle circle and when it appears; null keeps "?" */
  focus?: { slug: string; name: string; at: number } | null;
  /** tag lines under the middle circle */
  tag?: { text: string; at: number; color?: string } | null;
  /** label on the last-pick slot (49b) */
  slotLabel?: { text: string; at: number } | null;
  /** red line from the last pick to a blue slot (index in bluePicks) */
  link?: { to: number; at: number } | null;
  /** result: which side won, and when */
  result?: { winner: "b" | "r"; at: number } | null;
  /** fade the picks out (for a board change) */
  clearAt?: number;
};

const SlotRow: React.FC<{ p: Pick; side: "b" | "r"; i: number; pickNo: number; lockT: number; picking: number; f: number; clear: number; hi?: number; label?: { text: string; o: number } | null }> = ({ p, side, i, pickNo, lockT, picking, f, clear, hi = 0, label }) => {
  const locked = f >= lockT;
  const s = locked ? Math.min(1, pop(f, lockT)) : 0;
  const pulse = picking > 0 && !locked ? 0.55 + 0.45 * Math.sin((f / 30) * Math.PI * 2 * 1.2) : 0;
  const ring = hi > 0 ? `rgba(224,80,110,${hi})` : picking > 0 && !locked ? `rgba(200,170,110,${pulse})` : locked ? C.mlGold : "#3A4448";
  const x = side === "b" ? SIDE_X : 1920 - SIDE_X - SLOT;
  const y = TOP + i * ROW;
  const o = 1 - clear;
  const textStyle: React.CSSProperties = { position: "absolute", top: y + 18, ...(side === "b" ? { left: x + SLOT + 26 } : { right: 1920 - x + 26 }), textAlign: side === "b" ? "left" : "right", opacity: o };
  return (
    <>
      <div style={{ position: "absolute", left: x, top: y, transform: `scale(${0.92 + 0.08 * s})`, opacity: 0.35 + 0.65 * Math.max(o, locked ? 0 : 1) }}>
        <Circle slug={locked && clear < 1 ? p.slug : null} size={SLOT} ring={ring} ringW={locked || picking ? 3 : 2} o={s * o} />
        {!p.slug && locked && <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: "#1C2427", opacity: o }} />}
      </div>
      <div style={textStyle}>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 25, letterSpacing: 2, color: locked && p.player ? C.mlGold : picking > 0 && !locked ? C.mlGold : "#5E6A6E" }}>{locked && p.player ? p.player.toUpperCase() : picking > 0 && !locked ? "PICKING..." : !p.player && !p.slug ? `PICK ${pickNo}` : ""}</div>
        <div style={{ fontFamily: F.body, fontWeight: 500, fontSize: 23, color: C.mlMute, marginTop: 4, opacity: s }}>{locked && p.champ ? p.champ : ""}</div>
      </div>
      {label && (
        <div style={{ position: "absolute", top: y + SLOT + 14, right: 1920 - x - SLOT, opacity: label.o, textAlign: "right" }}>
          <Tag text={label.text} bg={C.mlGold} size={22} />
        </div>
      )}
    </>
  );
};

export const DraftBoard: React.FC<{ b: Board; cue: BoardCues; titleO?: number }> = ({ b, cue, titleO = 1 }) => {
  const f = useCurrentFrame();
  const clear = cue.clearAt !== undefined ? prog(f, cue.clearAt, cue.clearAt + 8) : 0;
  const lockOf = (side: "b" | "r", i: number) => cue.lockAt[ORDER.findIndex(([s, k]) => s === side && k === i)];
  const lastPicking = f >= cue.pickingAt ? 1 : 0;
  const fo = cue.focus ? prog(f, cue.focus.at, cue.focus.at + 8) : 0;
  const fs = cue.focus ? Math.min(1.06, pop(f, cue.focus.at)) : 0;
  const tg = cue.tag ? prog(f, cue.tag.at, cue.tag.at + 8) : 0;
  const lk = cue.link ? prog(f, cue.link.at, cue.link.at + 12) : 0;
  const res = cue.result ? prog(f, cue.result.at, cue.result.at + 8) : 0;
  const head = (side: "b" | "r") => {
    const won = cue.result && res > 0 ? cue.result.winner === side : null;
    return (
      <div style={{ position: "absolute", top: 156, ...(side === "b" ? { left: SIDE_X } : { right: SIDE_X }), display: "flex", alignItems: "center", gap: 16, flexDirection: side === "b" ? "row" : "row-reverse" }}>
        <div style={{ width: 6, height: 30, background: side === "b" ? BLUE : C.mlRed }} />
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 30, letterSpacing: 1.5, color: C.mlText }}>{(side === "b" ? b.blue : b.red).toUpperCase()}</div>
        {won !== null && <Tag text={won ? "WON" : "LOST"} bg={won ? C.mlGreen : C.mlRed} size={24} style={{ opacity: res, transform: `translateY(${(1 - res) * 8}px)` }} />}
      </div>
    );
  };
  // link: from the red last-pick slot to a blue slot
  const rx = 1920 - SIDE_X - SLOT - 250, ry = TOP + 4 * ROW + SLOT / 2;
  const bx = SIDE_X + SLOT + 230, by = cue.link ? TOP + cue.link.to * ROW + SLOT / 2 : 0;
  return (
    <>
      <div style={{ position: "absolute", left: 0, right: 0, top: 58, textAlign: "center", opacity: titleO }}>
        <div style={{ fontFamily: F.body, fontWeight: 700, fontSize: 24, letterSpacing: 3, color: C.mlGold }}>{b.title}</div>
        <div style={{ width: 360, height: 2, background: C.mlGold, margin: "14px auto 0", opacity: 0.8 }} />
      </div>
      {head("b")}
      {head("r")}
      {cue.link && (
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <line x1={rx} y1={ry} x2={interpolate(lk, [0, 1], [rx, bx])} y2={interpolate(lk, [0, 1], [ry, by])} stroke={C.mlRed} strokeWidth={3} />
          <circle cx={rx} cy={ry} r={6} fill={C.mlRed} />
          <circle cx={bx} cy={by} r={6} fill={C.mlRed} opacity={lk > 0.95 ? 1 : 0} />
        </svg>
      )}
      {b.bluePicks.map((p, i) => (
        <SlotRow key={"b" + i} p={p} side="b" i={i} pickNo={1 + ORDER.findIndex(([s, k]) => s === "b" && k === i)} lockT={lockOf("b", i)} picking={0} f={f} clear={clear} hi={cue.link && cue.link.to === i ? lk : 0} />
      ))}
      {b.redPicks.map((p, i) => (
        <SlotRow key={"r" + i} p={p} side="r" i={i} pickNo={1 + ORDER.findIndex(([s, k]) => s === "r" && k === i)} lockT={lockOf("r", i)} picking={i === 4 ? lastPicking : 0} f={f} clear={clear}
          label={i === 4 && cue.slotLabel ? { text: cue.slotLabel.text, o: prog(f, cue.slotLabel.at, cue.slotLabel.at + 8) } : null} />
      ))}
      {/* middle circle */}
      <div style={{ position: "absolute", left: 960 - 170, top: 330, width: 340, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <div style={{ transform: `scale(${cue.focus && fo > 0 ? 0.9 + 0.1 * fs : 1})` }}>
          <Circle slug={cue.focus && fo > 0 ? cue.focus.slug : null} size={300} ring={C.mlGold} ringW={3} o={fo} q={!cue.focus || fo === 0} />
        </div>
        <div style={{ fontFamily: F.body, fontWeight: 600, fontSize: 32, color: C.mlText, marginTop: 20, opacity: fo }}>{cue.focus ? cue.focus.name : ""}</div>
        {cue.tag && (
          <div style={{ marginTop: 16, opacity: tg, transform: `translateY(${(1 - tg) * 10}px)` }}>
            <Tag text={cue.tag.text} bg={cue.tag.color || C.mlCyan} size={24} />
          </div>
        )}
      </div>
    </>
  );
};

export const fillTimes = (from: number, to: number, last: number) => {
  // picks 1-9 spread from..to (eased), pick 10 at `last`
  const t: number[] = [];
  for (let k = 0; k < 9; k++) t.push(Math.round(interpolate(k / 8, [0, 1], [from, to], { ...clamp, easing: ease })));
  t.push(last);
  return t;
};
