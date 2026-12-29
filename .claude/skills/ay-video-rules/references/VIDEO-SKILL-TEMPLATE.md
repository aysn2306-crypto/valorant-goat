# Per-video skill template (copy when a new video's plan is locked)

The psych video's skill (`psych-video`) is the model: one small file that holds only what is true for THIS video right
now, read with `ay-video-rules` in every thread of that video. Channel-wide rules never go in it. Since 20 Dec it is a
file, `<video>/VIDEO-SKILL.md` in the shared folder (it holds the unreleased plan, so never the public repo and never a
skill card for ay); update it in place at each new draft.
Name it after the video, e.g. `valorant-goat-video`. Keep it under about 12 KB.

```markdown
---
name: "<video>-video"
description: "The <title> video: locked title, current draft and where it lives, keep/cut switches, ledger gate, locked scenes, sound rules, checkers. Load with ay-video-rules for any work on it."
---

# <video>-video: what's true for this video right now

Load with `ay-video-rules`. State as of <date>, draft <n>. Check the newest `WHAT-CHANGED-*.md` and the ledger before
trusting a line here.

## Locked decisions (never reopen)
- Title (our pick, or ay's with words and date). The one question the video answers.
- What ay said they LIKED, with times: keep exactly.
- Sound for this video: which music (and its licence: monetisable or not), whether ANY sound effect is allowed.
- Model decisions (weights, caps, pools): ay's with ay's words, ours with the reason and the other option.

## Where the video lives
| What | Where |
|---|---|
| Current draft + timeline | `<video>/.../draft N - half size.mp4` |
| What changed, what's open | `WHAT-CHANGED-*.md` (read all since ay last watched) |
| Script, recording sheet, line map | ... |
| ay's asks (the gate) | `<video>/AY-MASTER-LEDGER.md`, rows in `<video>/ledger-work/` (`ledger.py`) |
| ay's ideas (never drop one) | `<video>/AY-IDEAS-AUDIT.md` |
| Data and model | ... |
| Build code and the exact build command | ... |

## Keep/cut switches
| Piece | Switch |

## Gates for this video
1. Ledger gate (`ledger.py gate <video>` exits 0).
2. Locked scenes once ay has watched a draft (`locked_diff.py`, `swap_scene.sh` + `check_swap.py`).
3. Checkers on every render: voice_gaps, footage_freeze, music_map, sound_check, clip_check, script-screen-check,
   flash_scan, hold_check, qa_gate. Known noise (named so nobody chases it): ...

## Lessons from this video's drafts (don't repeat)
- one line each, newest first
```
