# Greybox spec format

Units are metres and seconds. The court's rim centre is at (0, 3.05, 0), the baseline at z = -1.6, and +z runs
toward half court. Positions on the floor are `[x, z]`.

```json
{
  "title": "...", "fps": 24, "width": 854, "height": 480, "frames": 216,
  "set": "court",            // "court" (NBA lines, hoop) or "empty" (floor and 1 m grid)
  "look": "greybox",         // "greybox" (grey, 1 m grid, blue left / orange right feet and hands) or "toon"
  "arena": true,             // stands and crowd (on by default with toon)
  "hud": false, "background": "#d4d4d8",
  "actors": { "p1": {...}, "ball": {...} },
  "shots": [ ... ]
}
```

## Mannequin actor

`{"height": 1.98, "shirt": "#e9e9ec", "color": "#cfcfcf", "skin": "...", "left": "#3d6fd8", "right": "#e8742a",
"track": [keys]}`

A styled character (the toon finish of a real player) also takes `hands`, `shoes` and `hair` colours; without them
the hands and feet keep the blue left / orange right markers.

Top-level `"pass": "depth"` (or `--pass depth`) renders a depth video instead (near white, far black; the range
follows the camera unless `"depth_range": [near, far]` in metres is set). That is the control video for the open
video model (`docker/modal-wan-vace/app.py`, Wan 2.1 VACE on Modal).

Each key has a time `t` and any of these. Values are interpolated between the keys that set them. A key's `ease`
(`smooth` by default, or `linear`, `in`, `out`, `inOut`, `outExpo`) shapes the move into that key.

| field | meaning |
|---|---|
| `pose` | a name from `poses.js`. Its joint values fill the key, and fields set on the key win |
| `stance` | `[x, z, width, stagger]`: both feet from the body's facing (+stagger puts the left foot ahead) |
| `foot_l`, `foot_r` | `[x, z]` or `[x, y, z]`: plant one foot exactly (they win over `stance`) |
| `face` / `face_to` | facing in degrees (0 = +z) / turn to face a floor point, e.g. the rim `[0, 0]` |
| `pos` | `[x, z]` body centre (default: between the feet) |
| `crouch` | 0 to 1, knee bend (pelvis drop) |
| `jump` | metres off the floor (the feet go up with the body) |
| `pelvis_pitch/yaw/roll`, `spine_pitch/yaw/roll`, `head_pitch/yaw` | degrees. Pitch + leans forward, head pitch - looks up |
| `sh_fwd_l/r`, `sh_out_l/r`, `sh_twist_l/r`, `elbow_l/r`, `wrist_l/r` | arm angles, see `poses.js` |
| `toe_l/r`, `heel_l/r` | foot turn / heel lift in degrees |

## Ball actor

`{"type": "ball", "radius": 0.12, "track": [keys]}`. Key kinds:

- `{"t": 0, "attach": "p1.hand_r"}`: held (`hand_l`, `hand_r`, `hands`, `head`, `chest`)
- `{"t": 0.22, "bounce": "p1.hand_r"}`: on the floor under that point (`p1.center` = between the feet)
- `{"t": 4.1, "shot": {"to": [0, 3.0, 0], "apex": 4.5}}`: a parabola from the last position that tops out at `apex`.
  Work the flight time out from the heights (up `sqrt(2*(apex - release)/9.81)`, down `sqrt(2*(apex - rim)/9.81)`)
- `{"t": 4.4, "at": [x, y, z]}`: a fixed point

## Box actor

`{"type": "box", "size": [0.5, 1.9, 0.4], "color": "#8f8f99", "track": [{"t": 0, "pos": [x, z], "face": 0, "lift": 0}]}`
for props, markers and blockers.

## Shots

```json
{"id": 2, "start": 96, "end": 168, "label": "0.5x, behind", "src": [1.9, 3.4],
 "cam": {"pos": [3.9, 2.0, 12.2], "look": "p1.chest", "lens": 50,
         "to": {"pos": [3.5, 2.1, 11.4], "lens": 55, "ease": "inOut"}, "follow": "p1.center"},
 "action": "...", "learn": "..."}
```

- `start`/`end` are whole frames. Shots are contiguous: each starts where the last ended, and `frames` is the total.
- `src` plays an action-time window over the shot (slow motion when the window is shorter than the shot, a replay
  when it goes back in time). Without it, action time = frame / fps.
- `pos` and `look` are points or `"actor.point"` names. `to` moves the camera over the shot on screen time. `follow`
  makes `pos` and `look` offsets from a moving point. `lens` is millimetres on a 36 mm film gauge.
