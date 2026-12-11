# Video tools backup

Code-only backup of the tools, checkers and scripts built for the Mr Poppins stats videos (League GOAT, psych video,
Valorant GOAT). The working copies live in the project's shared folder (`/mnt/project-files/`); every path here is the
same path there. Snapshot taken 11 Dec 2026. Windows user paths are shown as `C:\Users\<user>`.

Not included on purpose: footage, frames, renders, audio, reference images, footage indexes, third-party vendored
code, notes and rule files, and any keys (scripts read keys from environment variables or local files that stay off GitHub).

Main tools (each has a README or a usage line at the top):

| Path | What it does |
|---|---|
| `tools/footage-eyes/` | Footage search, League clock and kill-banner reader, automatic shot list |
| `tools/script-screen-check/` | Checks that the screen shows what the voice says |
| `tools/real-page-capture/` | Captures a real web page and the boxes around a quote |
| `quality-bar/tools/` | QA gate, locked-scene diff, graph hold check, screen OCR |
| `psych-video/tools/` | Per-scene render cache (`scene_render.mjs`), scene swap and its proof |
| `psych-video/overnight-9dec/tools/` | Music map, clip levels, line sheets, flash scan |
| `psych-video/draft12/code/` | Draft 12 cut list, planner and sound code |
| `psych-video/graphics-src-10dec/` | Remotion source of the psych graphics |
| `video-research/league-clip-editing/tools/` | Gameplay clip check |
| `skills/goat-script/` | Script check against the reference transcripts |
| `voice-setup/tools/`, `lol-second-goat/voiceover/tools/` | Voice post chain and take assembly |
| `know-how/check_router.py` | Checks the proof line of the know-how router |
