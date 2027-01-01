# VIDEO: live rules for every video project

Read after `ALL.md` in every video thread, before `ay-video-rules`.

## Every new video project starts at the channel's bar (ay 14 Dec)
ay: "If I start a new project, we have everything here to make the new projects work like this one. I don't get why
that's not possible." On 14 Dec a first draft in a new project came out as a slideshow of text cards (no footage, no
player photos, half-empty frames) although every rule and reference had been handed over: nothing made the project
use them. These are hard blocks in every video project, from draft 1:
- **Start from the recipe. League is the quality bar, never the template (ay 23 Dec).** Before any plan or graphic, open `kit/quality-bar/RECIPE.md` (how the
  League video reached its bar, as steps) and `kit/quality-bar/LEAGUE-CODE-MAP.md` (which code
  does what). Reuse the machinery: cue timing, camera, photo rings, label fitting. Don't reuse a scene, title, layout, look or script line from
  an earlier video. Each video has its own look and its own signature shot.
- **Beat sheet with a picture for every line**: what is on screen, the reference frame it copies, the clip or photo
  file. Footage under every named event and every chapter opener; player photos on every graph that names a player.
- **The draft gate, before ay sees any draft:** `kit/quality-bar/tools/bar_check.py` on the render with zero FAIL and
  its sheet opened (the draft next to the channel's last published video), `qa_gate.py` and `graph_check.py` with zero FAIL, a side-by-side
  in `REF-REGISTRY.csv` for every graph, and the `ay-video-rules` pre-delivery checklist. A draft that fails any of these
  is not sent; fix and re-run. The coordinator checks the gate's result before relaying a draft.
- **Proof it was opened:** a project's first video thread names in its first reply the recipe, the code map, the
  League `LOCKED-VISUALS.md` and the floor frames it opened (the `Files opened:` line). Without it, no build starts.

## Music comes from Epidemic Sound first (ay 22 Dec)
- ay: "We have epidemic sound." Every video's music comes from ay's Epidemic Sound account, through ay's signed-in Chrome
  (steps in `ay-project-workflow`, section 8; how to choose in `stats-video-sound.md`). This replaces every older line that
  puts free or "monetisation-safe" libraries first. Another library only when ay asks for it or Epidemic has nothing that
  fits. Never ask ay to open a cloud environment to a music site.
- Before an upload, check that an Epidemic plan is active and that the channel being posted to is covered. Songs from
  Suno's free plan are never used in a video meant to earn.

## Real people in any image (ay 14 Dec)
- Any image of a real person (a player's face or body for a character or cartoon, a thumbnail) is built from SHARP
  STILL PHOTOS found on Google Images (official headshots, media day, press photos), fed to the image model as
  images. Never from a written description, never from blurry frames grabbed out of game video. Make a side-by-side
  against the real photo and check the likeness yourself before ay sees it.
- Every GPT (or other model) ask for an image, look, location or video carries real reference images, never words
  only (`gpt-tandem.md`).

## 3D moves of real players in Blender (15 Dec)
- Any thread animating a real player's move in Blender starts from `kit/tools/blender-moves/` (README there):
  install with its `install.sh`, use Pose2Sim with the court line calibration from 2+ angles about 90 degrees apart,
  and gate every shot with `qa_report`, the el4cteo checks, `foot_checks.py`, `contact_check.py`, `wrist_checks.py`
  and `arm_checks.py`, over every frame with the run up included, before ay sees it. A tracker guesses an arm it can't see: look
  at both arms from the front, both sides and above next to the real frames, not only from the camera the clip used.

## Names ay dictates
"trophy" or "Trovy" is usually Chovy, "Death" is Deft, "Jimmy" is JxmyHighroller, "waiting" can be weighting. Read the message in
context before acting on the odd word.
