# How each effect is made: numbers and traps

**A** = in the film ay approved (24 Dec 2026). **N** = made later, not judged yet. "Kit" = a function in `scripts/`. Units: the person is about 5 high in our films, 1.8 in the examples.

## Things of light
| Effect | How | Traps |
|---|---|---|
| Something heats up (A) | colour follows one number: dark orange, orange, yellow, white. It shrinks a little as it gets denser. Its lamp grows with it | the general light must be gone by then |
| Star (A) | small white core, a few thin lines with a pulse that runs along them, one beam like a lighthouse with a REAL spot lamp in it, so walls light up as it passes | a big glowing ball reads as a sun in a game |
| Light lines (A, kit `light_lines`) | thin tubes, each with a head that runs and a tail that fades | square tips; lines that cross a face; more than about 70 at once |
| Black hole (A, kit `HoleCard`) | light rays bent round the hole, a gas disc with one brighter side, one picture per frame for that exact camera, on a card. Two lamps carry its light | camera or size changed: paint the pictures again. Seen edge-on it is thin: stand a little above or below. The scene behind it isn't bent, so keep something dark there |
| The collapse (A) | everything dark for a tenth of a second BEFORE the burst | without the dark the burst is only bright |
| Hole turns white (N, kit `look` with `white=1`) | light boils out of the middle with blue in it, and rays | a flat white disc reads as a lamp |
| Falling over the edge (N) | the thing is stretched toward the hole, slower and slower, redder, darker, gone. A watcher would really see that | let its own spin slow down too, or its surface is a smear in the biggest close-up |
| Impact pictures (N, kit `finish.py impact=`) | two pictures white on black, two black on white, from a plate with only the main things in it | in a wide view full of lines it is noise |

## Places and things
| Effect | How | Traps |
|---|---|---|
| Painted surfaces (N, kit `painted`) | cells of three sizes tilt the light and shift the colour, bristles as fine bumps, worn edges lighter | `stroke` must fit the size of the thing: about 1 for a house, 2 for a cloak, 5 for a lantern. `edge` costs most of the render time: leave it off (0) on ground and far things |
| Old houses (N) | boxes with crooked beams, braces and window bars in one mesh each; upper floor stands out over the street | leave out windows at random; let them go dark one by one |
| Haze (A, kit `fog`) | 3 to 6 big faint clouds that face the camera, between near and far | more than about 0.6 power is a wall |
| Sky (A, kit `sky`) | stars in two sizes, thin clouds in two colours | the sky ball blocks every sun lamp unless `visible_shadow=False`. The kit sets it. Any other shell round the scene needs it too |
| A place breaks up and flies (N) | cut into about 150 lumps, each with its own start and path; the painted side turned to the camera | hide a piece once it is tiny, or it stays as a speck of light. List every camera spot and take out what flies through the lens |
| Rocks (A, kit `rock`) | a ball, flat cuts, three sizes of noise | smooth noise alone looks like a potato |
| Rope, net, cloth that gets hit (N) | simulate once in numpy (points on springs, the object pushes them), save as shape keys, play them | waves made by hand never look like rope |
| Explosion (N) | own fire simulation, one volume file per frame, lit in Cycles. Not in this kit | brightness needs its own curve: low in the first half second, or it is one white blob |
| A known thing, big (N) | paint its picture again at 8 times the detail | a small picture enlarged looks cheap, and people see it at once |

## People
- **Standing in the air, slow motion (N):** a tenth of a second of a real move, spread over many seconds, plus our own slow fall. Hair and hands go on drifting, or it reads as a still picture.
- **Turning, stepping (N):** real steps: one foot stands while the other moves. A blend of two poses slides both feet. Print both feet's places every 0.1 s before rendering.
- **Eyes** stay on the thing the story is about. Check the angle in numbers.
- **From behind** (N, `example_quiet.py`): a cloak on a round profile, one arm, a prop. A thin light from the front of them gives the outline.

## Camera and rhythm
- One slow move per shot, soft start and stop (`ez`), a tiny drift on top (`wobble`, 0.02 to 0.05 of a unit). Shake only on a hit, gone in half a second.
- Cuts in the first part, none in the last seconds. Two hits close together: check the flash count.
- Growing: the camera flies back while the lens gets longer, or the thing grows beside a person.
- Things that switch on in one frame are the fault people feel but can't name. `check_film.py` finds them.
- No motion blur on the frame beside a cut (the kit does that), or two shots smear into each other.

## Flicker and shimmer
- Everything random uses a fixed seed. Nothing is picked anew per frame.
- Thin bright lines and nets that sweep past the lens count as flashes. Slower camera, half the light.
- The denoiser swims on dark, noisy walls when samples are low. In the rough film that is normal; in the full film 64 samples or more, and look at 20 frames in a row of the darkest shot.
