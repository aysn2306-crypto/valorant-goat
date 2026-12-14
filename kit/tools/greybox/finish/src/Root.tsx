import React from 'react';
import { Composition } from 'remotion';
import { Finish, FinishProps } from './Finish';

// Size, fps and length come from the props file (see ../README in the greybox folder), so one composition fits any render.
export const Root: React.FC = () => (
  <Composition
    id="Finish"
    component={Finish}
    width={1080}
    height={1920}
    fps={24}
    durationInFrames={24}
    defaultProps={{ video: 'base.mp4', frames: 24, fps: 24, width: 1080, height: 1920 } as FinishProps}
    calculateMetadata={({ props }) => ({ durationInFrames: props.frames, fps: props.fps, width: props.width, height: props.height })}
  />
);
