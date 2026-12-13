import React from "react";
import { Composition } from "remotion";
import { Edit } from "./Edit";
import T from "./timeline.json";

// One composition: the whole video, as long as the timeline says. scene_render.mjs renders it a scene at a time.
export const Root: React.FC = () => (
  <Composition id="Edit" component={Edit} durationInFrames={Math.max(1, (T as { total: number }).total)} fps={30} width={1920} height={1080} />
);
