// Named poses for the mannequin. Angles in degrees. A key's "pose" fills these; any field set on the key wins.
// Shoulder: sh_fwd_<side> = forward raise (0 hanging, 90 pointing forward, 180 straight up),
//           sh_out_<side> = sideways raise (negative = across the body), sh_twist_<side> = upper-arm roll.
// elbow_<side> = bend (0 straight); wrist_<side> = flexion (+ = snapped down, - = cocked back).
// spine_pitch + = lean forward; head_pitch + = look down, - = look up; crouch 0..1 = knee bend (pelvis drop).
// Feet are not posed here: they are planted with foot_l / foot_r [x, z] or [x, y, z] on the key (leg IK).
const relaxed = { sh_fwd_l: 8, sh_fwd_r: 8, sh_out_l: 8, sh_out_r: 8, elbow_l: 15, elbow_r: 15, wrist_l: 0, wrist_r: 0, sh_twist_l: 0, sh_twist_r: 0 };

export const POSES = {
  stand: { ...relaxed, crouch: 0, spine_pitch: 2, head_pitch: 0 },
  athletic: { ...relaxed, sh_fwd_l: 25, sh_fwd_r: 25, elbow_l: 50, elbow_r: 50, crouch: 0.35, spine_pitch: 18, head_pitch: -12 },
  // ball handler, ball low on the right side
  dribble_r: { sh_fwd_l: 35, sh_out_l: 25, elbow_l: 60, sh_fwd_r: 30, sh_out_r: 12, elbow_r: 55, wrist_r: 25, wrist_l: 0,
    crouch: 0.45, spine_pitch: 22, head_pitch: -18 },
  dribble_l: { sh_fwd_r: 35, sh_out_r: 25, elbow_r: 60, sh_fwd_l: 30, sh_out_l: 12, elbow_l: 55, wrist_l: 25, wrist_r: 0,
    crouch: 0.45, spine_pitch: 22, head_pitch: -18 },
  // pickup: both hands meet the ball at the hip, body sinking
  gather: { sh_fwd_l: 30, sh_fwd_r: 30, sh_out_l: -8, sh_out_r: -8, elbow_l: 85, elbow_r: 85, wrist_l: 10, wrist_r: 10,
    crouch: 0.6, spine_pitch: 24, head_pitch: -20 },
  // ball travelling up the midline to the shot pocket
  pocket: { sh_fwd_l: 70, sh_fwd_r: 75, sh_out_l: -12, sh_out_r: -4, elbow_l: 115, elbow_r: 120, wrist_l: 0, wrist_r: -40,
    crouch: 0.55, spine_pitch: 12, head_pitch: -25 },
  // set point: ball above the forehead, shooting elbow under the ball, guide hand on the side
  set: { sh_fwd_r: 125, sh_out_r: 2, elbow_r: 105, wrist_r: -60, sh_fwd_l: 120, sh_out_l: -14, elbow_l: 95, wrist_l: -20,
    crouch: 0.15, spine_pitch: 2, head_pitch: -30 },
  // release: arm extending to the rim, wrist snapping
  release: { sh_fwd_r: 150, sh_out_r: 0, elbow_r: 25, wrist_r: 10, sh_fwd_l: 128, sh_out_l: -6, elbow_l: 55, wrist_l: -10,
    crouch: 0, spine_pitch: -2, head_pitch: -30 },
  // follow-through held (gooseneck)
  follow: { sh_fwd_r: 152, sh_out_r: 0, elbow_r: 12, wrist_r: 75, sh_fwd_l: 120, sh_out_l: 10, elbow_l: 30, wrist_l: 10,
    crouch: 0, spine_pitch: -2, head_pitch: -28 },
  land: { sh_fwd_r: 95, elbow_r: 20, wrist_r: 50, sh_fwd_l: 60, sh_out_l: 15, elbow_l: 30, wrist_l: 0, sh_out_r: 0,
    crouch: 0.35, spine_pitch: 8, head_pitch: -15 },
  // defender: wide, hands up
  contest: { sh_fwd_l: 160, sh_fwd_r: 100, sh_out_l: 5, sh_out_r: 40, elbow_l: 10, elbow_r: 30, wrist_l: 0, wrist_r: 0,
    crouch: 0.1, spine_pitch: 0, head_pitch: -20 },
  guard: { sh_fwd_l: 40, sh_fwd_r: 40, sh_out_l: 45, sh_out_r: 45, elbow_l: 40, elbow_r: 40, wrist_l: 0, wrist_r: 0,
    crouch: 0.5, spine_pitch: 18, head_pitch: -10 },
};
