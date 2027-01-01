---
name: cinematic-film
description: "Make a film in Blender that looks like cinema, on any subject, from the references a person gives and the way they describe it: a whole video, a story, a trailer, a cutscene, loud or with hardly any movement. Use for any new Blender film or shot that has to look high quality, when a Blender film came out cheap, or when a film must stay the same from frame to frame. Not for data graphs, and not for quick clips from a JSON shot spec (that is `blender`)."
---

# cinematic-film: from references and a description to a film that looks like cinema

**The way of working is the skill. The black hole is only one example.** It was learnt on a 23 second film about a ball that becomes a star, then a
black hole. ay sent five films as the level to reach and said what should happen. The first try was turned down ("nowhere near as good as the
references"), the second one, made this way, got "What you made here was really good, so keep the same quality" (24 Dec 2026) and "it looked like cinema" (27 Dec 2026).

| Part | How sure |
|---|---|
| Sections 1 to 4: references, rows, one picture per row, light from inside the scene, path traced render, own grade | **approved** by ay with that second film |
| Storyboard and rough film first, then the full render; drawn impact pictures; big slow motion; hole that turns white | used on two later films, **not judged yet** |
| Painted look and quiet scenes (`painted()`, `example_quiet.py`) | tried on 27 Dec as a 9 second rough film: the strokes stay on the walls, nothing swims. **Not judged yet** |
| A character who acts, a face, hands, somebody who speaks | **never done by us.** Section 6 says how to find out early |

## Live rules
What is newer than this file is in `rules/cinematic-film.md` of this repo and wins over it. Read it with the skill, from `main`:
`git -C <clone> show origin/main:rules/cinematic-film.md` (no clone: the same path on raw.githubusercontent.com, repo
`aysn2306-crypto/valorant-goat`). New rules go there, not here.

## 1. STOP: no references, nothing gets built
The one thing that decides the quality. Without references a Blender film comes out as grey shapes with a lamp on them, and that has happened to us.
Before the first line of scene code, all of these are in the project's folder and you have opened them:
- **2 to 5 films** at the level the person wants, or links to them. Look and light come from these.
- **One still per kind of shot** you will make: wide place, close object, person from behind, face, the big moment.
- **What it should be about, in their own words**, and what they don't want.

Anything missing: ask for it once, in one message, with a list of what is still needed and for which part. If they gave none, or don't want to be asked, find candidates yourself, pick the best and say which.
Meanwhile do what needs no look: rows, sound list, script timing. Never fill the gap from memory, and never say a reference was used that you didn't open.

## 2. Study the references until you can say how each picture is made
```bash
python3 scripts/study_refs.py STUDY film1.mp4 film2.mp4            # sheets with the second on every still, shots, light, colours, flashes
python3 scripts/study_refs.py STUDY film1.mp4 step=0.04 from=12.2 to=13.4      # one great moment, picture by picture
```
Open every sheet and write `STUDY.md`. For each film: the look in one line with shares ("81 % dark, one red, white only in the middle"), then what happens
second by second, then **what it is built from**, each thing marked *seen* or *guess*. After the last film, two tables, and these two are what you build from:
1. **What all of them do**: step, when, why it works. From the five films: the normal world first, light and colour go out before anything glows, one small
   thing grows into one giant thing, a drawn or white picture of under 0.2 s hides every change of the world, something new every second, then ONE view held for 9 to 28 seconds.
2. **Tool box**: every effect, material or light you saw, how it is made in Blender, whether `scripts/` has it, and which second of which film to copy.

Also write down the rules of the look as numbers: how much of the picture is dark, how many colours, how big the person is in wide shots (8 to 12 % of
the height in ours), how high the camera stands, how long shots last, what is sharp and what is soft, what moves and what never does.

## 3. From their words to a storyboard
1. **Rows.** Split the description into rows, word for word. Beside each: what must be ON SCREEN for them to say "yes, that". Newest words win. A question
   ("why is it there?") is a row too: find a reason in the real world. Ten minutes of reading about how stars die gave a better picture than any effect.
2. **The latest moment it can start.** The first picture is already in the story. No warming up.
3. **Nothing that nobody asked for.** No lettering, symbols, auras, cracks or sparks to fill a gap. That was half of what was disliked in the first try.
4. **One strong reference per row**, and for anything big a REAL one: photos, physics pictures, a real street at night. They beat other people's effects.
5. **Look card**, ten lines, kept beside the code: palette with shares, where light comes from, how dark, lens and camera height, how surfaces look, what moves, NEVER list.
6. **The style picture.** Build ONE shot, the one that carries the film, until it holds up beside its reference at full size. This is the gate: if
   that picture isn't stunning, no film will save it. For a new look (painted, comic, toy) send it to the person beside the reference and carry on.
7. **A still for every row**, then `scripts/board.py rows.json BOARD.jpg`: their words, the reference, our picture, side by side.

## 4. What makes it look like cinema, in order of what it gave us
1. **One story, one change per shot.** Each shot shows one thing becoming the next.
2. **Light comes from a thing in the picture**: a star, a window, a lantern. Take the general light away first. A glowing thing in a bright scene looks like a sticker.
   Warm against cold: one warm source, everything else in moonlight or sky.
3. **Dark is most of the picture.** Shapes against a lit haze, faces and edges caught by a thin light from behind.
4. **Depth in layers**: something dark and soft close to the lens, the subject, the place, haze, something big far away, sky. `fog()` between them.
5. **A lens**: 24 to 50 mm, low or at eye height, one thing sharp. `focus` in `camera()`. Soft background also hides that it is simple.
6. **The camera never stands still and never hurries.** One slow move per shot. A camera that stops inside a shot reads as a freeze.
7. **Size shown by something known**: a small person beside the big thing. Without one, growing looks like zooming.
8. **Few, big, slow shapes with fine detail inside** instead of many particles. Nothing is a clean box: every edge crooked, worn or broken.
9. **Real path traced light, real motion blur, then our own grade.** The glow is wide and weak in four sizes, never one strong blur.
10. **Dark or silence just before a hit**, a tenth of a second. It makes the hit bigger.

**When a picture looks cheap, look for these first:** even light from everywhere; no haze; plain one-colour materials; clean boxes without worn edges; camera at an
adult's eye height looking slightly down; everything sharp; everything moving at once; a pure black or pure white field; the person lit from the front.

## 5. A film with little movement, where nothing changes between frames
This is what Blender does better than any video model: the same lamp is the same lamp in frame 1 and frame 9,000. Keep it that way:
- **Everything sits on the objects.** Brush strokes, dirt and grain of a surface are in the material (`painted()`), never a paint filter over finished frames: that flickers.
  No picture model makes frames. It may help with a look before building.
- **Every shot is a living painting**: a camera that creeps, and three to five small things that never stop: flame, haze, dust in light, cloth, water, a shadow, one swinging object.
  Pick from the references which ones. Then one event per shot, on the word that names it.
- **Sets, not shots.** A long video is 6 to 10 places seen from many sides, in other light and weather. Build a place well once.
- **The voice is the clock.** Time each shot from the recording. 4 to 8 seconds is normal; hold a great picture longer rather than adding a weak one.
- **Do the sum before promising.** Frames times seconds: 8 minutes at 24 a second is 11,520 frames. Our card did 6 to 12 s a frame with two running at once (1920x816, 128
  samples), so 10 to 19 hours for one pass, and some shots are always made twice. Say so at the start. Ways down: a finished minute first; 64 samples; figures that move on every second frame if the references do it.

## 6. What our films never had. Find out in the first hour, not in the last
Our person was a game character with a ready body, a printed face and recorded moves. Nobody spoke or cried. So before a story leans on a character, make these four tests and look at each beside its reference:
| Test | Passes when | If it fails |
|---|---|---|
| Three stills of the head: front, three quarters, side, in the film's own light | you would know who it is with the sound off | show less: from behind, a hood, a shadow on the wall, eyes in the dark, hands and props |
| One change of face: calm to the strongest feeling in the script | you can name the feeling without being told | painted faces that swap (6 to 8 of them, on a cut or a blink), or a mask or puppet that hardly moves: the easiest first character there is |
| One hand that picks something up | no finger goes through anything | gloves, sleeves, the hand outside the picture, only the thing moves |
| Two seconds of standing: breath, a blink, weight moving, head turning | it doesn't look like a doll by accident | on a still body move cloth, hair and light instead |

Ready help in this repo: the `blender` skill has a rigged cartoon cast, `player-likeness` measures a real person into a model. Bought models and model makers with
credits need the person's yes first. Free downloads the film needs don't. A character from somebody else's game or series: build your own version, follow the owner's rules for fan work, copy no frames.
**Painted look**: `painted()` gives strokes that catch light one by one, worn edges and bristles. It carried streets, cloth, wood and stone. Not tried: skin, faces, hair, bright daylight.
If the references paint on top of the models by hand, that is a texture job: test one object first.

## 7. Build it: `scripts/`
The scene is Python, and every value is a function of the second, so any moment renders alone, on any machine, and a note costs one line.
```bash
pip install bpy==5.3.1 numpy numba opencv-python-headless OpenEXR     # needs Python 3.13 and ffmpeg; no window, no graphics card needed for stills
cd scripts && mkdir -p /tmp/film
python3 example_quiet.py -- t=2,5,8 w=960 s=16 out=/tmp/film/stills         # about 1 to 2 minutes a still on 4 cores
python3 grade.py /tmp/film/stills /tmp/film/sheet.jpg 1                     # look at it
python3 example_quiet.py -- f=0,270,3 part=0,4 w=640 s=10 skip=1 out=/tmp/film/rough &      # rough film: start part=1,4 2,4 3,4 too, about 15 minutes
python3 example_sound.py /tmp/film/q.wav quiet
python3 finish.py /tmp/film/rough /tmp/film/quiet.mp4 /tmp/film/q.wav step=3 && python3 check_film.py /tmp/film/quiet.mp4 cuts=3.6,6.2
```
| File | What |
|---|---|
| `film.py` | the kit: shots and command line, `Geo` (shapes in one mesh), `rock`, `Mat` (materials in a line), `painted`, `anim`, `camera` with focus, `lamp`, `sky`, `fog`, `light_lines` |
| `example_quiet.py` | the last lamp in an old street goes out: painted, dark, hardly any movement. **Copy this one for a story** |
| `example_blackhole.py`, `blackhole.py` | star, dark, black hole, stones fall in, white light, evening again. Bent light, traced for the exact camera of each frame |
| `grade.py`, `finish.py` | glow, roll-off, corners, grain; frames and sound to a film, colour fringe on hits, drawn impact pictures |
| `soft_back.py` | the background out of focus after the render, when people or models at the back look like toys |
| `sound.py`, `example_sound.py` | every sound made from nothing, a tiny silence before hits, loudness set |
| `study_refs.py`, `board.py`, `check_film.py` | reading references, the storyboard, the checks |
| `run_hidden.ps1` | full render on a Windows PC: no window, no sound, low priority, goes on after a stop |

Start your scene as a copy of an example in your project's folder, with the kit files beside it. Never edit the kit for one film. How each effect
is made, with numbers and traps: `references/effects.md`. The full render and what broke in ours: `references/full-render.md`.

## 8. The order, with gates
| Step | Ours took | Gate |
|---|---|---|
| References in, study, rows, look card | 25 min | section 1 is complete |
| Style picture | 30 min and up | holds up beside its reference |
| Stills for every row, board | 1 hour | every row has a picture that shows its words |
| **Rough film**: whole length, small (640 to 960 wide, 10 to 16 samples), with sound | 15 to 40 min of rendering | watched twice; "the five things that look worst" fixed; twice over |
| `check_film.py`, and `study_refs.py` on our film beside the numbers of theirs | 2 min | no FAIL; not brighter, busier or faster than theirs without a reason |
| **Board and rough film go to the person together** | | no waiting for a yes: our own checks above decide, the rough film is kept. Each note becomes a row, in their words |
| One full size still per shot, looked at in full | 20 min | ours found three faults here that no small film had shown |
| Full render, finish, checks again | about 40 min for 700 frames | |

A rough film finds dead shots that no still shows. Rendering everything before looking at full size cost us 250 frames made twice.
Say plainly what is checked and what isn't: Claude can't hear, so sound is measured, not listened to.

## 9. No repo in the project?
```bash
git clone -q --depth 1 --filter=blob:none --sparse https://github.com/aysn2306-crypto/valorant-goat kit-src
git -C kit-src sparse-checkout set .claude/skills/cinematic-film      # it is in kit-src/.claude/skills/cinematic-film
```

**Keeping it alive:** when a person approves or refuses a film made with this, change the table at the top and the line that was wrong, in the same piece of work.
