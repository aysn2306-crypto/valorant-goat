import React from "react";
import { Composition, registerRoot } from "remotion";
import { FPS, H, W, loadFonts } from "../theme";
import { PsychDraft, PSYCH_TOTAL } from "./PsychDraft";
loadFonts();
const Root: React.FC = () => React.createElement(Composition, { id: "PsychDraft", component: PsychDraft, durationInFrames: Math.max(30, PSYCH_TOTAL), fps: FPS, width: W, height: H });
registerRoot(Root);
