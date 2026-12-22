# blender-moves: a real player's move on a Rigify rig, 1:1, in headless Blender

Tools for animating a real athlete's move (first used on a basketball dead stop pull up) from two or more camera
angles of the same rep, on a Rigify rig in Blender 5, with no screen, no GPU and only free, commercial safe parts.
Tested in a cloud container on 15 Dec 2026 with `bpy` 5.2.6 (Python 3.13).

Pipeline: court line calibration per camera, then Pose2Sim (or our own triangulation) turns the angles into 3D
points, `drive_from_points.py` puts them on the rig, `jumpshot_kit.py` fixes the ball, fingers, guide hand, head aim
and clothes, then `qa_report` and the el4cteo checks gate the shot before anyone sees it.

## Install

```bash
bash kit/tools/blender-moves/install.sh            # venv in kit/tools/blender-moves/.venv-blender-moves
```

It pins `bpy==5.2.6`, `pose2sim==0.10.51`, `aniposelib==0.8.0`, `opencv-python-headless`, `numpy`, `toml`, and
clones EL4CTEO/blender-skills at commit `ab56338` (v2.0.0) into `third_party/` (ignored by git).

## Files

| File | What it does |
|---|---|
| `triangulate_court.py` | calibrates each camera from NBA court lines (SQPnP plus a focal sweep), time aligns angles by event marks, triangulates (weighted DLT), and `write_pose2sim_calib` writes a Pose2Sim or anipose `Calib.toml` |
| `pose2sim_headless.py` | makes a Pose2Sim project run with no screen: GUIs, displays and plots off, no saved videos, pose models from the Hugging Face copies (download.openmmlab.com can be blocked) |
| `drive_from_points.py` | loads a `.trc` (Pose2Sim output) or our court JSON, sizes the rig, drives Rigify IK controls and poles, bakes, reports follow error in cm |
| `jumpshot_kit.py` | ball on the palm until release then a real arc, finger peel (pinky first, index last), relaxed guide hand, partial head and neck aim with the eyes doing the rest, garments that don't clip (Shrinkwrap above surface onto an unmasked body twin), and `qa_report`, and `move_checks` (set point and release height, feet off to release, air time, pickup to release, guide hand lead, run up and landing drift against ranges you measured) |
| `jumpshot_kit.py` 1:1 checks | `fit_metarig` (his height and wingspan on the metarig before generating), `check_proportions` (height, wingspan, limb lengths within 2%), `pose_match` (every knee, hip, elbow, shoulder and spine angle within 10 degrees of his 3D capture at each event), `phase_timing` (every phase within 1 frame), and `move_checks` ranges for set point height and depth, locked knees, feet width and stagger at the release, and follow-through hold |
| `jumpshot_kit.py` one camera | `pose_match_view` for the moments only one camera shows: the rig's joints go through that camera's matrix (`project_points`) and are compared with his joints marked in the same picture, as angles in the picture (`picture_angles`), within 10 degrees. `rig_proportions` also reports `reach_up_m` to compare with a combine standing reach (not a gate: that reach is taken with the shoulder shrugged). `ball_from_hand(roll=...)` lets the ball roll from the palm centre toward the fingers before it leaves, up to 8 cm, because a real last touch is on the fingertips |
| `test_v4_faults.py` | proof the checks catch a real draft's faults: a good shot passes everything, a v4 style shot (default arms, locked knee, staggered feet, ball above the head, held follow-through) fails each one |
| `scene_kit.py` | the scene a new move reuses: low-poly body from a full MPFB mesh (hands and head kept detailed, hems cut as real edges), clothes painted on by rest-pose geometry, garments held above their own skin, shoes sculpted into the feet, hair stubs, flat eyes, a full NBA half court with hoop and stands, arena lights, real-camera and review camera presets, PS1 render settings and dither |
| `el4run.py` | runs an el4cteo tool through the `bpy` module (rig_check, stress poses, `garment.py --check`) |
| `test_kit.py`, `test_triangulate.py`, `test_drive.py` | self tests: a generated Rigify rig, a synthetic two camera rep, and the bundled demo `.trc` on a rig |
| `test_pose_view.py` | proof that `pose_match_view` passes the same pose and fails a wrong one through a side-on camera |
| `foot_checks.py` | foot contacts for any move: each foot planted, sliding or in the air per frame, slides (a foot drawn along the floor instead of stepping), the gather frame, and the new foot contacts between the gather and the jump (more than two is travelling). Plain arrays in, so it runs without Blender; `sample_rig` reads them from a Rigify rig. `python foot_checks.py shot.blend --rig rig --ball ball` exits 1 on a fault |
| `test_foot_checks.py` | proof that `foot_checks` passes a clean stop, reports a 1.2 m slide and reports a third step (no Blender needed) |
| `wrist_checks.py` | how far each wrist is bent sideways, per frame: a hand can touch the ball with every finger and still look broken because the forearm meets it from an angle a wrist can't reach, and `contact_check` passes it. Plain arrays in, so it runs without Blender; `sample_rig` reads them from a Rigify rig. `python wrist_checks.py shot.blend --rig rig` exits 1 past 35 degrees. Run it over the whole move, then look at each span it names next to real frames |
| `test_wrist_checks.py` | proof that `wrist_checks` flags a 55 degree sideways bend on either hand in either direction, and passes a wrist bent 70 back (no Blender needed) |
| `arm_checks.py` | shoulders and elbows past what a body can do, per frame: the upper arm in across the chest or too far behind, the forearm swung further than the upper arm turns, the elbow folded too tight. A tracker that loses an arm behind the body often puts the elbow through the chest while the hand stays in the right place, and the contact and wrist checks pass it. Plain arrays in, so it runs without Blender; `sample_rig` reads them from a Rigify rig. `python arm_checks.py shot.blend --rig rig` exits 1 on a fault. Run it over the whole move, the run up included |
| `test_arm_checks.py` | proof that `arm_checks` flags each fault on either arm and passes seven real arm positions (no Blender needed) |
| `contact_check.py` | physics and contact on any move, per frame and between frames, from the evaluated meshes: the ball sinking into a body part, shoe or garment (hands get 1 cm, the rest 0.4 cm, cloth 2.5 cm), body parts cutting through each other, anything under the floor, the ball into the rim, backboard or net cords, the ball speeding up, turning or hanging with nothing touching it, free fall after the release (air drag allowed), the ball on a hand while held, dead or mid-air floor bounces, a foot hovering, a body hanging in the air, the drawn ring's size, the make with its entry angle, the net answering the ball, knees and elbows bending the wrong way. Name every object you have (`--extra` shoes, `--cloth`, `--ring-mesh`, `--board`, `--net`): what was not checked is printed on the SKIP line. Exits 1 on a FAIL; a WARN needs a look. Command below |
| `test_contact_check.py` | proof that `contact_check` passes a clean held shot that swishes and catches each fault in two faulty scenes, one of them with faults a frame by frame look misses |
| `net_sim.py` | a cloth net for a made shot: builds a 12-loop net on the ring, lets the keyed ball push through it and bakes it headless into the output blend. See "Net sim" |
| `grip_kit.py` | hands on the ball, ball first: `hand_on_ball` puts a palm on the ball where a shooter's sits (upper palm by the knuckles, a few mm off, fingers along a chosen direction, through the IK hand control), and `grip` closes every finger from the knuckle out until each segment lies on the ball, undoing any step that would go into it. Finger thickness comes from the mesh (`finger_radii`), the curl direction is read off the rig per control. Use it on every held frame you key, then run `contact_check`. `grip` measures distance only: `pad_angles` says how far each pad is turned off the ball, and `flat_thumb` turns a thumb that touches with its edge until its pad lies flat |
| `test_grip_kit.py` | proof that `grip_kit` closes both hands on a ball at the catch and at the set point with no segment inside it and every pad on it |
| `compare_real_demo.py` | our triangulation against anipose on Pose2Sim's demo, by camera pair |
| `data/pose2sim_demo_filt.trc` | filtered 3D points from Pose2Sim's demo (BSD 3 Clause, see `data/README.md`) |

## Run the tests

```bash
V=kit/tools/blender-moves/.venv-blender-moves/bin/python
cd kit/tools/blender-moves
$V test_kit.py            # expected FAILs: the fake reference checks it plants on purpose
$V test_triangulate.py    # calibration under 1 px, 3D median about 1 cm
$V test_drive.py data/pose2sim_demo_filt.trc
$V test_v4_faults.py     # V4_TEST PASS = every check catches its fault
$V test_pose_view.py     # POSE_VIEW_TEST PASS
$V test_foot_checks.py   # FOOT_CHECKS_TEST PASS (plain numpy, any Python works)
$V test_wrist_checks.py  # WRIST_CHECKS_TEST PASS (plain numpy, any Python works)
$V test_arm_checks.py    # ARM_CHECKS_TEST PASS (plain numpy, any Python works)
$V test_contact_check.py # CONTACT_TEST PASS
$V test_grip_kit.py      # GRIP_TEST PASS
```

## Check a shot, then hang a net that moves

```bash
$V contact_check.py shot.blend --body Body --ball Ball --rig rig --extra Shoe.L,Shoe.R --cloth Jersey,Shorts \
  --ring-mesh Rim --board Glass --net Net --catch 33 --release 59 --expect-make --json out.json
$V net_sim.py shot.blend shot_net.blend --replace-net Net     # then run the check again with --net netsim_net
```

A flag is a frame to look at, not a verdict: render it with a see-through ball before changing keys.

### Net sim
- The ball stays on its keys and only the net reacts, so the keys must slow the ball in the net. Cords that stretch over
  about 10% (in the JSON report) mean the ball is not slowed enough: fix the ball, not the net.
- Blender's cloth ignores the scene's frame rate. At 60 fps a net moves 1.9 times too fast unless the speed multiplier is
  31.62 x fps_base / fps. The script sets it.
- Use linear bending (angular crumples a diamond mesh) and 45 steps a frame (at 15, cords end up inside the ball).
- Key the floor bounce after the net: one parabola per hop, speed x 0.76 at each floor hit.
- Sources, read 21 Dec 2026: ring 18 in inside, 6 in off the board (NBA Rule 1); bar at most 5/8 in (NCAA 1-14.2); ring
  450 to 459 mm, 12 loops, net 400 to 450 mm, stiffer at the top (FIBA 2026 equipment 1.2 and 1.3); bounce test, 6 ft drop
  back to 49 to 54 in at the top of the ball, so 0.74 to 0.79 (NCAA 1-16.7). Cord thickness and net weight are guesses.

## Pose2Sim with no screen

```bash
cp -r <Pose2Sim>/Demo_SinglePerson /tmp/p2s && $V pose2sim_headless.py /tmp/p2s
cd /tmp/p2s && MPLBACKEND=Agg $V -c "from Pose2Sim import Pose2Sim as P; P.calibration(); P.poseEstimation(); \
  P.synchronization(); P.personAssociation(); P.triangulation(); P.filtering()"
```

For broadcast footage skip `P.calibration()` and put the `Calib.toml` from `write_pose2sim_calib` in
`calibration/`.

## What we learned

- Two angles must be about 90 degrees apart. On the demo, a 102 degree pair kept forearm length within 1.8 cm; a 49
  degree pair swung the shin by 37 cm and swapped left and right.
- Shrinkwrap mode ABOVE_SURFACE, not OUTSIDE (OUTSIDE took clipping from 0% to 3.7%). The twin it targets must not
  be hidden, or Blender never evaluates it.
- Check clothes with the body's Mask modifier OFF, or el4cteo's `garment --check` sees no covered skin and fails as
  inconclusive.
- Full head tracking lifts the chin. Aim the head about 55% and the neck about 25%; the eye target does the rest.
- In Blender 5 select pose bones with `pb.select`; Rigify's `pole_vector` is a bool.
- A broadcast rarely shows the release and the landing from two cameras 90 degrees apart. Check those moments
  through the one calibrated camera with `pose_match_view`, and say which moments were checked that way.
- A listed NBA height is barefoot. Size the rig to it without shoes and add the sole to the shoe model.
- Feet need their own check. A draft passed every pose and timing check while one foot was drawn 1.2 m along the
  floor in a step back. `foot_checks.py` reports it. Before calling a slide wrong, read the player's own feet at 60
  fps: a real foot can skim the floor for a tenth of a second, and the same move at half speed reads as a slide.
- One rep is one stop. Read the feet on 8 or more of the player's possessions (full-size crops, every frame) before
  keying a stop, a step back or a landing from a single rep.
- Never make up a run. A run cycle built from step times reads as high knees at full speed. Fit the player's own run
  from one calibrated broadcast camera, drive the rig with it, then render through that same camera beside the frames.
- One camera cannot tell a chest turned 20 degrees left of it from one turned 20 degrees right of it. Read the side off
  the shirt number and the nearer hip, give it to the fit as a starting point, and let the shoulder width set the rest.
- In a swing, let the real ankle lead and spread the plant's correction over the whole swing. Blending the foot onto
  its spot in the last tenth of a second snaps (accelerations over 1000 m/s2; about 200 to 400 after the change).
- A shot leaves the fingertips, not the palm. From the moment the guide hand is off, move the ball along the hand to
  the middle fingertip while the wrist turns, with the last touch straight behind the flight line.

## Licences

Our files here: the repo's licence. Pose2Sim: BSD 3 Clause (PyPI, not copied). aniposelib: BSD 2 Clause (PyPI).
EL4CTEO/blender-skills: MIT, cloned at a pinned commit with its own LICENSE, not copied into this repo. Footage,
frames and reference photos of real people never go in this repo.
