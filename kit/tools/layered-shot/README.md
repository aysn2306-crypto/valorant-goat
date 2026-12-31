# layered-shot: a drawn picture that really moves

For a shot of objects that hang, snap, fall or fill, without Blender. ay on the first one, five chains that snap and drop a badge: "clean as hell"
(31 Dec 2026). It took under 4 minutes to render in the cloud; the Blender version of the same shot took about 43.

1. **What does the line mean?** Write what the picture has to say, then who pulls, holds, breaks or falls. The picture must mean the same as the line.
2. **GPT draws one finished picture**, then EDITS it: whole, broken, and the empty background (`gpt-tandem`). Edits of one picture line up to about a pixel,
   so they can be laid over each other. Three separate drawings don't.
3. **Cut it into layers** (`layers.py`): the background with the object gone, the light and shadow map, each moving piece with a soft edge, and one or two
   links of the chain that get repeated.
4. **Move them with physics** (`sim.py`): points joined by fixed lengths, gravity, one body with mass and turn. A snap removes a joint and gives the loose
   end a kick. Never move things by hand-drawn curves: weight is what makes it look real.
5. **Put it together** (`comp.py`): links drawn one by one, shadows that fall down and to one side and grow as a piece leaves the wall, four pictures
   mixed for blur on the fast parts, a small camera shake on every hit.
6. **Last pass** (`post_mix.py`): dust that every hit shoves, soft edges, a little grain, the light dips on a hit.
7. **Finish the movement.** What falls leaves the picture completely; then it lands out of sight (`HIT` in `sim.py`), the wall shakes and the chains jump.
   Sound: `.claude/skills/sound-effects/`, with the times taken from `SNAP`, `START` and `HIT`.

The four scripts are the worked example, with that shot's own coordinates in them. Copy them, change the numbers at the top. The pictures they read stay in
the project's shared folder. For the clock: 30 pictures a second, every time in the code is a frame number.
