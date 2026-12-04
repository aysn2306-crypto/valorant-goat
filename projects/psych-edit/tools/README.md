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
