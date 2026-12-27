"""example_sound.py OUT.wav quiet|blackhole : sound for the two examples, all of it made from nothing. The seconds are the film's own"""
import sys

from sound import *  # noqa: F403

out, which = sys.argv[1], sys.argv[2]
if which == "quiet":
    m = Mix(9.0)
    m.put("night air", 0, air(9, 60, 420, 0.4), -20).put("chord", 0, pad(7.4, [55, 82.4, 110], 420, 1.5, 0.5), -20)
    for i in range(9):  # the lantern creaks as it swings, louder when we are close
        m.put("creak", 0.5 + i * 0.83, sweep(420, 360, 0.16, 0.02, 0.2, 0.05, 0.08), -36 if i < 4 else -30, 0.3)
    m.put("flame", 3.6, cutoff(crackle(3.7, 200, 3000, 2, 400) + 0.2 * air(3.7, 100, 900), 100, 3000), -22, 0.2)
    m.put("flares up", 7.0, air(0.35, 200, 2500, 0.3), -14)
    m.hole(7.30, 7.38, 0.2)
    m.put("gone", 7.36, thump(90, 34, 0.9, 0.08), -5).put("cold", 7.4, pad(1.6, [46.2, 69.3], 260, 0.1, 0.8), -10)
else:
    m = Mix(8.0)
    m.put("evening", 0, air(3.2, 70, 600, 0.4), -16).put("star", 0.7, pad(2.42, [185, 277, 370, 554], 3200, 0.9, 0.03), -14)
    m.put("light runs in", 1.4, air(1.72, 400, 7000, 0.95), -9).put("ring", 1.7, ring([(740, 1, 0.8), (1109, 0.7, 0.7), (1661, 0.5, 0.5)], 1.2), -16)
    m.hole(3.14, 3.29, 0.02)  # nothing at all, then the hit
    boom(m, 3.3)
    m.put("pull", 3.35, sweep(34, 96, 2.1, 0.01, 0.6, 0.3, 0.05), -7).put("wind in", 3.4, air(2.08, 60, 2600, 0.93), -6)
    for i in range(12):
        m.put("stones", 3.7 + 0.13 * i, crackle(0.3, 90, 1800, i, 200), -17, (-1) ** i * 0.7)
    m.hole(5.40, 5.49, 0.05)
    boom(m, 5.5, -2, 0.8)
    m.put("white", 5.5, ring([(494, 1, 0.9), (740, 0.8, 0.8), (988, 0.6, 0.6), (1480, 0.4, 0.4)], 1.2), -9).put("all goes", 6.0, air(0.72, 90, 8000, 0.97), -8)
    m.hole(6.69, 6.74, 0.05)
    boom(m, 6.75, -5, 0.6)
    m.put("evening again", 6.8, air(1.2, 70, 600, 0.3), -18)
m.save(out)
