# ay-video-rules: sound, graph timing, builds and packaging

Sections 9 to 12 of `ay-video-rules`, moved here on 21 Dec so the skill keeps headroom under the 20,000-character
compaction cut. They are as binding as the rest of the skill: open this file from disk before any music or sound
work, any graph timing, any build or render, and any title, thumbnail or upload text.

## 9. Sound

- Music is picked by GPT's ears, not ay's (ay 13 Dec 10:38-11:00: "Why are you giving me sound and music by ear
  options? Then we just run a GPT study"): never send ay by-ear options. Picks follow the method in `stats-video-sound`
  step 1 (references measured, curated pools, GPT listens to the files); ay gets the verdict and can veto a song (ay
  vetoed one on 14 Dec: "sounds like Pink Panther"). Source: ay's Epidemic Sound account first (ay 22 Dec),
  with an active plan at upload and the channel covered; another library only if ay asks or Epidemic has nothing that
  fits; Suno free-plan songs can't be monetised. One song per part, its mood following the script inside the part (no
  triumphant music while the team is still losing), musical moments placed on story beats (`stats-video-sound` step 1b).
- Songs change only at chapter boundaries (Jxmy; ay 12 Dec T585). No backing music under any clip
  (gameplay, interview, documentary, stream; ay 19 Dec, T751): it comes back with ay's voice. No unplanned silences.
- Low under the voice (voice 13-21 dB over music). Song switches crossfade; no accidental silence or music cut-outs. Drops only on
  payoffs (~1 s). Check no bed runs past the end of its track.
- Sound effects: only what ay asks for by name, taken from myinstants.com (downloaded on the PC), never one picked
  unheard (ay, or a GPT ear pass that passed the gpt-tandem ear test, auditions it first). The video skill says
  whether a video uses any.
- Clips within -4..+4 LU of ay's voice (casters about +2); 0.2-0.5 s from a clip's last sound to ay's first word.

## 10. Graph timing

- Never cut a graph, clip, quote or side-by-side before it finishes; give the narrator a pause instead.
- A graph that runs after the voice stops plays only until its animation ends, then a short hold (about 0.7 s).
  Never jump to the next graphic the instant an animation lands while the line continues.
- No title over an empty graph for over ~3 s while ay talks; a graph held still 10 s+ gets states on the narrated words.

## 11. Builds and renders

- Drafts are half size; the 1080p final is built once ay has watched the draft and every note is in.
- A new video builds its drafts with `edit-engine/` (from kit; read its README.md and TESTED.md): copy it to a work
  folder, `npm install`, `python3 plan.py cut.json`, `node tools/scene_render.mjs --dry-run`, then the half-size
  build. The psych `scene_render.mjs` (`psych-video/tools/`; ay-draft-fix-gate, `EDIT-WORKFLOW.md`) is only the old
  worked example. Either way: dry run first; only new
  or changed scenes render; sound in one pass; never join chunks that carry sound.
- **Once ay has watched a draft it is the master and every unflagged scene is LOCKED.** Change it only with
  `swap_scene.sh` on the delivered file + `check_swap.py` proof, and `quality-bar/tools/locked_diff.py --allowed <fix
  ids>`. Any frame outside the fix list that moved fails the draft.
- A full render (or a change to shared drawing code) only when the change really touches every scene; say how long it took.
- The delivery message says how many scenes were re-rendered and how long it took.
- Before the delivery message: open `<skill>/references/PRE-DELIVERY-CHECKLIST.md` from disk and tick every line.

## 12. Packaging

- Titles: we pick; once ay chose one, never propose others. Upload text goes through `uv run tools/copy_lint.py`; the
  description (not the end card, ay 15 Dec) carries the publisher's fan-content line where the game has one (Riot: "not endorsed by
  Riot"); chapters measured from the real render. Full steps: `ay-video-packaging`.
- Thumbnails: ay makes the images in ChatGPT; Claude finds references and writes the prompts. Never AI-made faces of
  real players. Each concept starts from a real graph or frame of the video (`rules/ay-video-packaging.md`).
