# The full render, and what broke in ours

Only after board and rough film passed our own checks; no yes needed. It runs on ay's PC (`rules/ALL.md`, "ay's PC"),
when nothing heavy is running there. Install no program on it (files the film needs are fine).

1. **Full size stills first**, one per shot, in the cloud: `python3 scene.py -- t=... w=1920 s=48 n=1400 out=DIR`. Open each one whole, not as a sheet.
   Look for: blurred main thing in a close-up, specks in dark areas, dotted thin lines, square ends, things cut off by a card, a shadow or line across the face, soft enlarged pictures.
2. **Black hole pictures** are made where numba is: `python3 scene.py -- only=cards n=1400 cdir=cards`, in several processes with `part=0,4` and so on (28 minutes for 994 frames on 4 cores), then copied into `cards` beside the scene.
   The scene itself needs only numpy, which Blender brings along.
3. **On the Windows PC, hidden:** put the scene, `film.py`, `blackhole.py`, pictures and `run_hidden.ps1` in one folder. Try three frames from different shots first, look at them, then start it twice:
   ```powershell
   powershell -File run_hidden.ps1 -Scene scene.py -List 0,120,240 -Out test
   powershell -File run_hidden.ps1 -Scene scene.py -List 0-701 -Part 0,2
   powershell -File run_hidden.ps1 -Scene scene.py -List 0-701 -Part 1,2
   ```
   Ours, on ay's PC: 1920x816, 128 samples, 6 to 12 s a frame in each of the two: 700 frames in about 40 minutes. Proven again on 1 Jan: 306 frames at 1920x1080 and 128 samples in 19 min 40 s, two at once.
   While a game runs there `film.py` stops after the current frame and goes on by itself when the game is closed.
   **In the cloud, only when the PC is off or ay says so:** `python3 scene.py -- list=0-701 w=1920 s=128 cards=0 skip=1`. Measured 30 Dec on 4 cores, no graphics card:
   190 s for one frame of `example_blackhole.py` (t=2) at the same size and samples, so 700 frames would take about a day and a half. One frame only, others can differ.
   On Mac or Linux with a graphics card the same line without the script: `blender -b -noaudio --factory-startup -P scene.py -- list=0-701 w=1920 s=128 gpu=1 cards=0 skip=1`.
4. **Impact plate**, if there is one: `python3 scene.py -- t=5.5 solo=plate w=1920 blur=0 out=frames`.
5. **Finish:** `python3 finish.py frames FILM.mp4 sound.wav hits=3.3:.8,5.5:1`. It stops when frames are missing, and a film may start at any frame. The look (glow, contrast, tint) can be changed here without rendering again: `look.glow=1.2`.
   A crowd or other models at the back look like toys at full size: `soft_back.py` puts them out of focus from masks, without a new render (head of the file).
6. **Redo a shot:** render only its frames into a second folder and copy them over the first.
7. `check_film.py FILM.mp4 cuts=...` once more, watch it at full size, then hand it over.

## What broke
- 250 of 702 frames made twice, because nobody looked at full size before the big render.
- Two shots that worked as stills were dead in motion. Only the rough film showed it.
- A camera that eased to a stop before the cut looked like a frozen film.
- 8 light changes a second from a bright net sweeping past the lens. Shake and light halved.
- A light that was right on its own but crossed the face. Check the face in every frame.
- Blender on a PC has no OpenCV, scipy or numba. Keep them out of the scene file.
- Mantaflow, Blender's own smoke, does not work in the pip version.
- Two versions of Blender draw slightly differently: one film, one version.
