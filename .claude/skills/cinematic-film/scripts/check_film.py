"""check_film.py: what the eye misses in one viewing. python3 check_film.py FILM.mp4 [cuts=3.2,6.0]   exit 1 = fix it before it goes out

flash    more than 3 light changes there and back in a second can harm people with epilepsy
jumps    a frame that differs far more than its neighbours but is not one of your cuts: something switched on in one frame
freezes  nothing moves for a tenth of a second or longer: a camera that stopped, a doubled frame
black    empty pictures
sound    loudness and peak"""
import subprocess
import sys

import numpy as np
from study_refs import H, W, flashes, frames, probe, shots

film = sys.argv[1]
cuts = [float(x) for a in sys.argv[2:] if a.startswith("cuts=") for x in a[5:].split(",") if x]
fps = probe(film)[2]
v = frames(film, W, H)
_, diff, y = shots(v)
bad = 0


def say(ok, name, text):
    global bad
    bad += not ok
    print("ok  " if ok else "FAIL", name.ljust(8), text)


f = flashes(y, fps)
say(f <= 3, "flash", f"{f:.1f} in the worst second, 3 at most")
near = [np.median(diff[max(1, i - 5) : i + 6]) for i in range(len(v))]
jumps = [i / fps for i in range(2, len(v)) if diff[i] > 9 and diff[i] > 3 * near[i] and not any(abs(i / fps - c) < 1.6 / fps for c in cuts)]
say(not jumps, "jumps", ("look at " + ", ".join("%.2f" % j for j in jumps[:20]) + " (a hit you meant is fine)") if jumps else "none outside the cuts")
runs, n = [], 0
for i, d in enumerate([*diff[1:], 99]):
    if d < 0.15:
        n += 1
    else:
        if n >= 0.1 * fps:
            runs.append("%.2f for %.2f s" % ((i - n) / fps, n / fps))
        n = 0
say(not runs, "freezes", ", ".join(runs) or "none")
dark = [i / fps for i in range(len(v)) if y[i].max() < 12]
say(len(dark) <= 0.35 * fps, "black", f"{len(dark)} empty pictures" + (", first at %.2f" % dark[0] if dark else ""))
e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", film, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
if "I:" in e:
    loud, peak = float(e.rsplit("I:", 1)[1].split("LUFS")[0]), float(e.rsplit("Peak:", 1)[1].split("dBFS")[0])
    say(peak <= -0.9 and -24 < loud < -12, "sound", f"{loud:.1f} LUFS, peak {peak:.1f} dB")
else:
    print("--   sound    none in the file")
sys.exit(bool(bad))
