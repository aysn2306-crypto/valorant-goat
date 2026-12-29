---
name: player-likeness
description: Build a real player (or any real person) as a one-to-one Blender model from photos, body, kit, head, face and hair, before it is made low-poly or pixelated. Use for any new player model, a head or body that does not look like him, shoulders, jersey or hair notes, or a check of a model against photos.
---

# player-likeness: a real player as a Blender model that looks like him

The order never changes: measure him, build the clean model, prove it next to photos, and only then make it low-poly or pixelated.
Pixels hide a wrong model from us, not from ay.

What is proven and what is not is at the end.

## Live rules
What is newer than this file is in `rules/player-likeness.md` on `main` and wins over it.

Read `references/faults.md` before building: every fault that has come back at least once, with the check that catches it. The private project
may hold a longer list in ay's own words (search its INDEX.md for "PLAYER-LOOK-CHECKLIST"); that one wins.

## Setup
```bash
python3.13 -m venv /tmp/pl && /tmp/pl/bin/pip install -q mediapipe opencv-python-headless numpy scipy pillow bpy==5.2.6
apt-get install -y -q libegl1 libgles2          # mediapipe stops without them ("libEGL.so.1")
mkdir -p /tmp/pl/models; B=https://storage.googleapis.com/mediapipe-models; export LIKENESS_MODELS=/tmp/pl/models
curl -sfo /tmp/pl/models/face_landmarker.task $B/face_landmarker/face_landmarker/float16/1/face_landmarker.task
curl -sfo /tmp/pl/models/selfie_multiclass.tflite $B/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite
```
`scripts/likeness.py` measures a photo and a render with the same tool: `face`, `body`, `sheet`, `picks`. `-h` explains each.
`scripts/headfit/` fits a head to his photos (section 4).

## 1. Photos first
- 30 or more sharp stills of his head: front, both three-quarters, both sides, back, a smile that shows teeth, from slightly above and below.
  10 or more of his body: front, back, side, one standing with the arms down. Never a paused blurry frame for the face.
- ONE season. Hair, beard, weight and kit change. Write the season down, and leave other years out of hair and kit.
- Leave out game faces, edited art and beauty filters.
- Prefer photos taken from far away. At 30 cm a nose looks about 30 percent wider than it is; from 1.5 m on the effect is close to nothing
  (`references/measuring.md`). Match the render's camera to the photo: same side angle, same height, a long lens.
- Write the source of each photo in a list. Photos stay in the private folder, never in a public repo.

## 2. Write him down before modelling
Fill the card in `references/measuring.md`: body numbers with source, the face study (each feature, what the photos show, which photos),
hair, kit. A feature nobody looked up gets modelled as an average man's.
Two numbers from two photos are two answers. Pick the photo the model will be shown beside, and match that one. Never the top of a range.

## 3. Body
1. Start from a full human mesh with a rig (MPFB is free, its output is CC0). Set listed height, then wingspan in a T pose, then joint widths.
2. Shoulders are four numbers, not one: joint to joint, outside to outside, height below the eyes, and the slope of the line from neck to
   shoulder tip. Skinny is not narrow: a thin man can have wide shoulders. Slim the thickness, keep the bones.
3. The top of the shoulder is a flat bony box and the deltoid hangs from it like an upside-down pyramid: straight at the top, thickest
   just below its middle. A ball there is the usual mistake. The neck runs into the trapezius, which ends at the shoulder tip (acromion) and the outer collarbone. The deltoid starts there and goes
   down to about half of the upper arm. So the outline goes neck, soft slope, flat bony tip, round deltoid. A trap that ends higher than
   the tip reads as a hunch; a tip that sits low reads as round shoulders.
4. Pose the model like the photo before measuring. Arms that hang wider change every width below the armpit.

## 4. Head and face
1. Fit the head by program to all the photos. It moves the base mesh's face sliders and then adds a smooth correction, with one camera per
   photo, on 478 face points plus the skin outline. A few minutes for 50 photos:
   ```bash
   H=scripts/headfit; PY=/tmp/pl/bin/python
   $PY $H/read_photos.py photos/ fit/             # look at fit/faces, then edit fit/photos.json: which face, smiles, beard, bad photos out
   $PY $H/fit_head.py fit/photos.json fit/seg fit/test refine=3 holdout=5      # 5 photos kept out, to judge the fit
   $PY $H/fit_head.py fit/photos.json fit/seg fit/him refine=3                 # all photos, the one to use
   $PY $H/build_head.py fit/test check.blend KEPT_OUT_PHOTO_NAME               # photo, bare head, both overlaid
   $PY $H/build_head.py fit/him head.blend
   ```
   "holdout lm" in the log times 63 is about millimetres. Under 2 mm is good. Then look at the overlays of the kept-out photos.
   The fit does not see the skull under the hair, and it comes out too tall. Lower the crown so skull plus hair ends where his hair ends.
2. Never start from another player's finished head and push points by hand. That was tried, and it looked like neither man.
3. After the fit, measure the nose by hand. The point finder pulls every nose toward an average one: on a model whose nose was a quarter
   too wide it reported no difference.
4. For any check by eye, change the camera's angle of view to suit that photo and overlay the two. Side by side hides a lens difference.
5. Paint by hand from the face study: brows, lids, lips, beard edge, skin tone as the median over many photos. Check the tone in the
   final render, not as a colour code.
6. Mouth: open means upper teeth with dark behind them. Shut means shut lips. Never a pink filling.
7. A beard or goatee with depth is its own piece.

## 5. Hair
Its own piece. Measure from the photos: height above the hairline, widest point, how far it stands off at the sides and back, where the
fade starts. Trace the hairline: flat or round, corner or curve at the temples. Take the colour from lit and shaded hair; dark hair
under arena light is brown, not black. For a fade, cut the scalp out along the traced hairline and paint length and density on it, full on
top to nothing at the ear. A solid cap under the strands has to stop short of the hairline. Look from the top and the back before anything else: no bare skull.

## 6. Kit
One mesh per piece, built on the final body, each from its own photos. For a basketball jersey:
- straps even and as wide as on the photo, lying on the shoulder;
- the shirt gets wider from the straps to the underarm and does not pinch in below it. Measure its width every 5 cm down to the band;
- back collar at the base of the neck; trims start and stop where the photo's do, front and back separately;
- cut it flat, front and back, to the widths measured on the photo, and let a cloth simulation sew and drop it on him. Do not shrink it onto
  the body: that shows the lats. Settings to start from are in `references/measuring.md`;
- cloth hangs, it does not puff. Socks are 2 to 4 mm thick;
- no team words or logos.
Test it on a moving body. A rest pose hides holes and wrong weights.

## 7. The check, before anyone sees it
```bash
P="/tmp/pl/bin/python scripts/likeness.py"
$P face  --photo front1.jpg front2.jpg --model model_front.png --out checks/face
$P body  --photo standing.jpg --model model_same_pose.png --face-cm <his eye line to chin> --out checks/body
$P sheet --photo front1.jpg --model model_front.png --span 2.6 --ruler --out checks/face_sheet.jpg
$P picks --file picks.json          # nose, teeth, hairline corners: read off the sheet by eye
```
- Look at the point and outline pictures in `--out` first. A wrong mask gives a confident wrong number.
- Limits: 3 percent on big face ratios, 6 on small parts, 10 on hair, 15 on mouth width and eye opening (they follow the expression),
  1 cm on the shoulder line and 1.5 cm on widths. The table shows real, model and difference. A row outside is red, also when it is "within the range of
  two photos".
- Then the eye test: front, three-quarter, side and back at one scale, eyes on one line, same light side. Then the head alone at the size
  it will have in the video. List the three biggest differences in words. If you can't name three, look again.
- Go through `references/faults.md` row by row on the new model, also the rows that passed last time.

## 8. Show it, then style it
Show the clean model beside the photos, with the table and what still differs. Once it passes the checks above, make about three styles on
that same model, pick the best yourself and show all three. Rerun the sheet on the styled one at video size.

## What is proven
- Proven: the head fit gave the head ay liked, on 35 photos of one player. The packed version was rerun on 46 photos of a second player: about
  1.7 mm off on 5 photos it never saw. The measuring tool found the shirt taper and brow height that ay's eye found, and gives zero
  difference when a photo is measured against itself.
- Worked once, on the clean model of the second player, by our own check and not yet approved by ay: the dropped flat-cut jersey and shorts, the
  coil hair, the teeth (settings in `references/measuring.md`). Some face rows were still outside the limits on that model.
- From an expert's video, not tested here: sewing the shirt with the sim's sewing threads, and the painted fade.
- Untested: the whole order from start to finish on a new player, up to ay liking the result.
