import React from "react";
import { AbsoluteFill } from "remotion";
import { Picture } from "./Picture";
import { Sound } from "./Sound";

// Picture and sound live in separate files on purpose: scene_render.mjs keys every scene on the picture code and the
// soundtrack on the sound code, so a mix change never re-renders a picture and a picture change never redoes the sound.
export const Edit: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Picture />
    <Sound />
  </AbsoluteFill>
);
