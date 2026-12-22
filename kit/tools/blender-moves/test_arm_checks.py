"""Proof that arm_checks flags a dislocated shoulder and passes real arm positions. No Blender needed.

A made-up trunk with two arms, turned to a random place in space. The hand stays in the same believable spot in the
bad shot: only the elbow goes through the chest, which is the fault a tracker makes when it loses an arm.
Run: python test_arm_checks.py  (exit 1 if a fault is missed or a good arm fails).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arm_checks as ac

N = 20
UPPER, FORE = 0.33, 0.26
# (upper arm, forearm) as forward, up, out to that arm's side
GOOD = {
    "hanging": ((0.0, -1.0, 0.1), (0.2, -1.0, 0.0)),
    "running, elbow back": ((-0.6, -0.8, 0.3), (0.9, -0.3, -0.1)),
    "running, hand in front of the belly": ((-0.2, -0.95, 0.2), (0.75, -0.3, -0.6)),
    "reaching for a pass": ((0.95, 0.2, -0.1), (0.4, 0.9, 0.0)),
    "arms crossed at chest height": ((0.85, -0.1, -0.45), (0.2, 0.2, -0.95)),
    "shooting, elbow under the ball": ((0.8, 0.3, 0.1), (-0.3, 0.95, 0.0)),
    "arm straight up": ((0.2, 0.98, 0.1), (0.1, 1.0, 0.05)),
}
BAD = {
    "in across the chest": ((0.6, -0.4, -0.7), (0.85, 0.1, 0.4)),
    "behind the body": ((-0.97, -0.2, 0.2), (0.2, -0.9, 0.1)),
    "swung out": ((0.0, -1.0, 0.1), (-0.5, 0.0, 0.85)),
    "swung in": ((0.0, -1.0, 0.1), (-0.6, 0.0, -0.8)),
    "folded": ((0.0, -1.0, 0.2), (0.3, 0.95, -0.1)),
}


def turn(axis, degrees):
    a = np.radians(degrees)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]], float)
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k


def body(side, poses, place):
    """`poses`: one (upper, fore) per frame for `side`; the other arm hangs. World: x forward, y left, z up."""
    track = {"L": [[], [], []], "R": [[], [], []]}
    hips = [[], []]
    for pose in poses:
        for s in "LR":
            left = 1.0 if s == "L" else -1.0
            upper, fore = (ac.unit(v) for v in (pose if s == side else GOOD["hanging"]))
            to_world = lambda v: np.array([v[0], left * v[2], v[1]])
            shoulder = np.array([0.0, 0.18 * left, 1.5])
            elbow = shoulder + UPPER * to_world(upper)
            for row, p in zip(track[s], (shoulder, elbow, elbow + FORE * to_world(fore))):
                row.append(place @ p + (2.0, -1.0, 0.3))
            hips["LR".index(s)].append(place @ np.array([0.0, 0.09 * left, 1.0]) + (2.0, -1.0, 0.3))
    track = {s: tuple(np.array(r) for r in track[s]) for s in "LR"}
    track["hips"] = tuple(np.array(h) for h in hips)
    return track


def main():
    ok = True
    place = turn(np.array([0.6, 0.0, 0.8]), 130)
    for side in "LR":
        for name, pose in GOOD.items():
            faults = ac.arm_report(body(side, [pose] * N, place))["faults"]
            if faults:
                print("FAIL a good arm was reported:", side, name, faults)
                ok = False
        for word, pose in BAD.items():
            poses = [GOOD["running, elbow back"]] * N
            poses[8:13] = [pose] * 5
            faults = ac.arm_report(body(side, poses, place), first_frame=101)["faults"]
            if not any(f.startswith(side) and word in f and "frames 109 to 113" in f for f in faults):
                print("FAIL not found:", side, word, faults)
                ok = False
    print("ARM_CHECKS_TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
