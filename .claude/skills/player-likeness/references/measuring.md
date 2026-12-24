# Measuring a face and a body

## Face: what each row means
Points in brackets are the usual names in face measuring. FaceIQ Labs (faceiqlabs.com) lists about 70 such ratios for a front and a side
photo; these are the ones that carry a likeness. We copy him: "ideal" scores don't matter here.
| Measure | From, to |
|---|---|
| Top third | hairline (trichion) to brow line |
| Middle third | brow line to nose base (subnasale) |
| Lower third | nose base to chin (gnathion) |
| Face width | cheekbone to cheekbone at the widest (zygion) |
| Jaw width | jaw corner to jaw corner (gonion) |
| Temple width | across the temples, over face width |
| Midface | pupil distance over pupils to upper lip |
| Eye length and height | inner to outer corner; lid to lid. PFL is the eye length |
| Eye tilt | inner to outer corner against level |
| Eye gap | inner corner to inner corner |
| Brow | length, thickness, height above the pupil, tilt |
| Nose width | wing to wing (alare), over the eye gap and over face width |
| Philtrum | nose base to upper lip edge |
| Chin | lower lip edge to chin, over the philtrum |
| Lips | upper and lower height, mouth width over nose width |
| Side view | forehead slope, nose bridge angle, nose tip angle, lips against the line nose tip to chin, chin forward or back, jaw angle |
| Ears | top and bottom height against brow and nose base, how far they stand out |

## Photo traps
- A close camera widens the nose and hides the ears: about 30 percent at 12 inches, almost nothing at 5 feet (Ward and others, JAMA Facial
  Plastic Surgery 2018). Face width over height read 1.70 with a 50 mm and 1.79 with an 85 mm lens on the same men (Trebicky and others,
  PLoS ONE 2016). So never mix lenses inside one comparison.
- A head turned or tilted more than about 5 degrees changes the thirds and the widths. Turn the model's camera to match.
- An open mouth moves the chin. Those rows are information only.
- One man's ratios wander between photos: 0 to 1.5 percent on big ratios, 1 to 4 on small parts, about 6 on hair, 10 on mouth width and eye opening
  (5 front photos of one player). Take the median of three or more where you can.

## Body card
| Measure | How |
|---|---|
| Height, wingspan, reach, weight | listed or combine figure, with source and date |
| Scale of a photo | a full-height photo with straight legs gives his head size in cm; use that head size to scale half-body photos |
| Eye line to chin | from that scale, used for `--face-cm` |
| Shoulders | joint to joint, outside to outside, height below the eyes, slope |
| Neck | narrowest width; where it meets the slope |
| Chest, waist, hips | widths from the front, depths from the side |
| Upper arm, forearm, hand | lengths, and the thickest and thinnest width |
| Shirt | width every 5 cm; strap width; hem; armhole bottom |

Anatomy notes for the outline: the collarbone runs from the pit of the neck to the shoulder tip; at eye level it looks almost straight, and
rises when the arms go up. The trapezius comes from the back of the skull and neck to the outer collarbone and the shoulder blade's ridge. The deltoid
starts on that same line and ends about halfway down the upper arm. The upper traps
bulge near the shoulder tip only on muscular men; keep that end flat on a thin one. From the side the spine enters behind the jaw, so the neck
sits back from the chin. Sources: Proko's lessons on shoulder bones, upper back, deltoids and neck.

## Cloth settings to start from (PIXXO 3D's shirt lesson, Blender 4.3, metres)
Two flat pieces in front of and behind the body, side faces deleted, their edges kept as sewing threads. Normals outwards on cloth and body, collision
on the body. Quality 12, sewing on with max force 20, collision quality 5, object and self distance 0.005, no pin group. Too tight: shrinking
factor below zero (-0.1 hangs, -0.3 is baggy). Then solidify, then subdivision. Start in a T pose or with the arms well out.

## Settings that worked once (Blender 5.2, a very tall thin player; not approved by ay yet)
- Jersey: flat pattern, half widths read off his photo at straps, chest and hem. Dropped in a standing pose, then carried back to rest. Cloth
  quality 7, bending stiffness 0.15 (below that the straps collapsed), strap tops pinned, collision distance 0.003, collider thickness 0.004.
- Shorts: bending stiffness 0.12. Draw the leg edges as smooth curves, because small steps crumple the cloth. Keep the hands out of the collider.
- Short coily hair: 42,000 small coils, 0.36 mm thick at the root to 0.20 at the tip, dark root and lighter tip. The solid cap ends about 6.5 mm
  inside the hairline; a cap up to the line leaves a hard edge and hooks at the temples.
- Teeth: 12 in a row on an arch. Eyes: set the pupils from the photos, not at the middle of the lids (his sat 2.8 mm further out).
