# valorant-goat (public): start page for every video thread

This fork makes one YouTube channel's videos (Mister Poppins). This page and a few short files are all a thread needs before it
starts; the rest is opened when the job gets there. **Roblox thread? Skip this page:** the roblox repo's `CLAUDE.md` is yours.

## Start
1. Read the rules, newest version: `git -C /home/user/valorant-goat fetch -q origin main; git -C /home/user/valorant-goat show origin/main:rules/ALL.md origin/main:rules/VIDEO.md`
2. In the project's shared folder (`/mnt/project-files/`): `RULES.md`, your row in `KNOW-HOW.md` and the files it names, `STATE.md` and
   `QUESTIONS.md` where they exist, and the `HANDOFF.md` of your work. Search `INDEX.md` for your topic, don't read it through.
3. Load `ay-project-workflow`, `ay-video-rules`, the video's own `<video>/VIDEO-SKILL.md`, and what the table names, with
   `rules/<skill>.md` for each. Project instructions may name a longer list to load; follow it.
4. No `RULES.md` and no `SETUP-CHECK.md` in the shared folder means a new project: run `video-project-bootstrap` before any video work.
5. The first reply opens with `Skills loaded: ... · Files opened: ...`, only what you really loaded and opened, rules files included.

Skills load by plain name from `.claude/skills/`. The saved `anthropic-skills:` copies of our own skills are older.

## Which skill for which job
| Job | Load |
|---|---|
| A new video, topic or idea | `new-video-kickoff` |
| Script of a long video, or any line ay will say | `goat-script` |
| Script of a Short | `short-scripts` |
| Data, models, claims, fact checks | `stats-data-sources` |
| Anything about League itself: wards, vision, the map, what wins games | read `kit/league/README.md` first |
| A graph, card or source page | `stats-graph-build`; for a new reference also `video-reference-study` |
| A motion graphic or documentary shot | `ai-motion-shot-prompts` |
| A film or scene in Blender that has to look like cinema, any subject | `cinematic-film`: it needs references first |
| A real player's 3D model: body, kit, head, face, hair | `player-likeness` |
| 3D: a shot, a sports move, League 3D | `ai-3d-video-pipeline`, `kit/tools/blender-moves/README.md` |
| Gameplay clips | `gameplay-clip-editing` |
| Music, drops, clip sound, loudness | `stats-video-sound` |
| A sound effect on something that moves, a page turn | `sound-effects` |
| ay's recording, takes, re-records | `ay-voiceover` |
| Any draft, rebuild or scene fix, before ay sees it | `ay-draft-fix-gate`, the checklist in `ay-video-rules` |
| A review of a whole draft | `video-council` |
| Title, thumbnail, description, chapters, comments | `ay-video-packaging` |
| How a published video is doing | `youtube-stats` |
| Finding fresh references: scrolling Reels, YouTube, TikTok | `reference-hunt` |
| Hearing a finished video, draft or clip: what plays when, word times, music against the voice, cuts a minute | `hear-video` |
| A video link ay sends | `kit/tools/watch-video/README.md` |
| Learning a subject from YouTube | `expert-video-study` |
| GPT, or any picture made by a model | `gpt-tandem` |
| Remotion code | `remotion`, `remotion-official` |
| ay away for hours | `overnight-run` |
| Several jobs in one message, or a thread getting too full | `spread-the-work` |
| Main chat, handoffs, storage, ay's PC, downloads | `ay-project-workflow` |

## Decide, don't ask
ay doesn't approve things: make the call, keep the old version, say what you chose. Ask first only before spending money, publishing anything, or
deleting ay's own recordings, projects or files. Permission prompts still go to ay. In full: `rules/ALL.md`, "Decide, don't ask".

## This repo is public
No keys, no PC paths with a user name, no private life, no unreleased script lines, no third-party footage, frames, audio or
transcripts. Run `python3 tools/copy_lint.py` on new text (no dashes, no stock AI phrasing); CI checks new lines and commit subjects.

## What is where
| Path | What |
|---|---|
| `rules/` | the live rules; `rules/README.md` says how to change one; `rules/history/` says where every old wording is |
| `kit/` | our own tools (`kit/README.md`); `kit/quality-bar/RECIPE.md` is how a video reaches the channel's bar |
| `docs/toolkit-guide.md` | the video toolkit itself: templates, tools, timing, design, Remotion rules. Read it before using a toolkit template or tool |
| `_internal/toolkit-registry.json` | every toolkit skill, command, tool and template, with its options |
| `projects/` | video code in git; big files live in the shared folder |

Toolkit defaults that don't apply here: the voice is ay's own recording (no AI voiceover), thumbnails are made outside the toolkit, and
a command that stops for the user's approval (`/scene-review`, `/design`, `/video`) doesn't stop here: decide and go on, money and publishing aside.

`kit/SHARED.txt` lists what the private roblox repo also holds. The master copy is here: change it here and roblox takes it by itself.
Making something a Roblox thread would need too? Add its path to that list in the same PR (`rules/README.md`, "Shared by both repos").
