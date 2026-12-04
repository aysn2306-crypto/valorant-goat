# scene_render.mjs

Builds a draft of a timeline-driven Remotion video by rendering only the scenes that are new or changed and joining
the rest from a cache without re-encoding. Full procedure, measured times and rules: the project's
`psych-video/EDIT-WORKFLOW.md`.

```bash
# inside the Remotion project (src/psych/timeline.json written by the planner)
node scene_render.mjs --cache <cache dir> --out out/draft.mp4 --dry-run      # what would render
node scene_render.mjs --cache <cache dir> --out out/draft.mp4 --scale 0.5 --crf 28 --max-minutes 100
```

- Scene key = hash of what the scene shows (visual, tag, subtitles, fades, length), its media fingerprints, render
  settings and drawing code. Start frame is not in the key, so scenes after a length change are reused.
- Picture: `renderMedia` with `frameRange` and `muted`, one bundle and one browser for the run.
- Sound: one audio-only render of the whole timeline (WAV, then AAC once), run alongside the scenes, cached by its own key.
- Join: ffmpeg concat demuxer, `-c copy` for picture and sound; frame count checked against the timeline.

# swap_scene.sh + check_swap.py

Change one scene of a finished video without touching the rest (a delivered draft is the master):

```bash
swap_scene.sh MASTER.mp4 4971-5542 NEW.mp4 OUT.mp4          # same length: sound copied byte for byte
LENGTH=new swap_scene.sh MASTER.mp4 1397-1632 NEW.mp4 OUT.mp4   # new length: the rest moves, sound rebuilt around it
python3 check_swap.py MASTER.mp4 OUT.mp4 4971-5542 --png proof.png   # proof: frames outside identical / >50 dB
```

Cuts at the nearest keyframes, stream-copies the outer pieces, re-encodes only the scene plus the frames up to those
keyframes (x264 CRF 8, 54-56 dB measured).
