// Line 49b: the last pick is the counter-pick slot; "if you're picking Ahri last, you're probably doing something wrong".
// Reference: MachineLoLing "The math behind who should pick first" 00:12-00:32 champ-select rebuild (see DraftBoard.tsx);
// the "?" circle while the pick is open is his 00:32 frame. Quote: same video, 19:13-20:13 (credited on screen).
import React from "react";
import { AbsoluteFill } from "remotion";
import { C } from "../theme";
import { MLGround } from "../ml";
import { ScratchSub, Source, wordAt } from "../kit";
import { DraftBoard, fillTimes } from "./DraftBoard";

const LINE = "That's because the last pick is the counter pick slot, and in his words, if you're picking Ahri last, you're probably doing something wrong.";
const SEC = 6.49, N = 24;
export const L49B_DUR = Math.round(SEC * 30) + 24;
const anon = { champ: null, slug: null, player: "" };

export const LastPickSlot: React.FC<{ sub?: boolean }> = ({ sub = true }) => {
  const w = (n: number) => wordAt(SEC, N, n);
  const b = { title: "TOURNAMENT DRAFT", blue: "Blue side", red: "Red side", bluePicks: Array(5).fill(anon), redPicks: [anon, anon, anon, anon, { champ: null, slug: null, player: "" }] };
  return (
    <AbsoluteFill>
      <MLGround />
      <DraftBoard b={b} cue={{
        lockAt: fillTimes(2, w(4) - 4, 99999),
        pickingAt: w(4),
        slotLabel: { text: "LAST PICK: COUNTER PICK SLOT", at: w(8) },
        focus: { slug: "Ahri", name: "Ahri", at: w(18) },
        tag: { text: "SAFE BLIND PICK", at: w(21), color: C.mlRed },
      }} />
      <Source text={'MachineLoLing, "The math behind who should pick first"'} left top={20} />
      <ScratchSub text={`[49b] ${LINE}`} show={sub} sec={SEC} />
    </AbsoluteFill>
  );
};
