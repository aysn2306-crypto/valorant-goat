"""Proof that wrist_checks flags a wrist bent sideways and passes one bent straight back. No Blender needed.

A made-up forearm and hand, bent by a known angle, for both hands and turned to a random place in space.
Run: python test_wrist_checks.py  (exit 1 if a fault is missed, a good wrist fails or an angle is off).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wrist_checks as wc

N = 20


def turn(axis, degrees):
    a = np.radians(degrees)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]], float)
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k


def arm(side, sideways, back, place):
    """n frames of one arm: fingers along +y, palm facing -z, the forearm turned by the two bends at the wrist."""
    thumb = 1.0 if side == "L" else -1.0
    hand = {"index": (0.03 * thumb, 0.09, 0), "middle": (0, 0.095, 0), "pinky": (-0.04 * thumb, 0.08, 0)}
    rows = [[] for _ in range(5)]
    for s, b in zip(sideways, back):
        forearm = turn((1, 0, 0), b) @ turn((0, 0, 1), -s * thumb) @ np.array([0, 1.0, 0])
        points = [-0.26 * forearm, np.zeros(3)] + [np.array(hand[f], float) for f in ("index", "middle", "pinky")]
        for row, p in zip(rows, points):
            row.append(place @ p + (1.0, 2.0, 1.1))
    return [np.array(r) for r in rows]


def main():
    ok = True
    place = turn(np.array([0.6, 0.0, 0.8]), 130)
    zero = np.zeros(N)
    bump = np.zeros(N)
    bump[8:13] = (30, 45, 55, 45, 30)
    for side in "LR":
        good = wc.wrist_report({side: arm(side, zero + 20, zero + 70, place)})
        if good["faults"]:
            print("FAIL a wrist bent 70 back and 20 sideways was reported:", good["faults"])
            ok = False
        for sign, word in ((1, "little finger"), (-1, "thumb")):
            bad = wc.wrist_report({side: arm(side, sign * bump, zero, place)})
            spans = bad[side]["spans"]
            if len(spans) != 1 or (spans[0]["first"], spans[0]["last"], spans[0]["worst"]) != (10, 12, 11):
                print("FAIL the 55 degree bend at frames 10 to 12 was not found:", side, spans)
                ok = False
            elif abs(spans[0]["degrees"] - 55 * sign) > 0.5 or word not in bad["faults"][0]:
                print("FAIL wrong size or direction:", side, bad["faults"])
                ok = False
        _, back = wc.wrist_angles(*arm(side, zero, zero + 60, place))
        if np.abs(back - 60).max() > 0.5:
            print("FAIL a 60 degree bend back read as", back[0])
            ok = False
    print("WRIST_CHECKS_TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
