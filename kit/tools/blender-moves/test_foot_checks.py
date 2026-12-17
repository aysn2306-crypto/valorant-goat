"""Proof that foot_checks sees a slide and a third step, and passes a clean stop. No Blender needed.

A made-up stop at 60 fps: both feet are down in a wide stance, the ball is gathered, the left foot steps back and the
right foot follows, then he jumps. Three takes of it:
  clean  the right foot is lifted as it comes back                         -> no fault
  slide  the right foot comes back the same 1.2 m but never leaves the floor -> a slide is reported
  extra  the clean take plus one more left step before the jump              -> travelling is reported
Run: python test_foot_checks.py  (exit 1 if a fault is missed or a clean take fails).
"""
import sys
import os

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import foot_checks as fc

FPS = 60
N = 60
FLOOR = 0.04


def hop(n, a, b, start, end, lift):
    """A foot at `start` until frame a, at `end` from frame b, moving between; `lift` is how high it goes."""
    x = np.full(n, float(start))
    z = np.full(n, FLOOR)
    for i in range(a, b + 1):
        u = (i - a) / (b - a)
        x[i] = start + (end - start) * u
        z[i] = FLOOR + lift * np.sin(np.pi * u)
    x[b:] = end
    return x, z


def take(right_lift, extra_left_step=False):
    left_x, left_z = hop(N, 21, 27, 0.17, -0.24, 0.10)
    right_x, right_z = hop(N, 16, 29, 1.22, -0.01, right_lift)
    if extra_left_step:
        more_x, more_z = hop(N, 31, 36, -0.24, -0.40, 0.08)
        left_x[31:], left_z[31:] = more_x[31:], more_z[31:]
    for z in (left_z, right_z):
        z[42:] = FLOOR + 0.3
    palms = np.where(np.arange(N) >= 18, 0.14, 0.60)
    zero = np.zeros(N)
    return {
        "height_L": left_z,
        "height_R": right_z,
        "xy_L": np.stack([left_x, zero], 1),
        "xy_R": np.stack([right_x, zero + 0.2], 1),
        "palm_ball_L": np.full(N, 0.14),
        "palm_ball_R": palms,
    }


def main():
    ok = True
    clean = fc.foot_report(take(right_lift=0.10), FPS)
    slide = fc.foot_report(take(right_lift=0.0), FPS)
    extra = fc.foot_report(take(right_lift=0.10, extra_left_step=True), FPS)

    if clean["faults"]:
        print("FAIL clean take reported:", clean["faults"])
        ok = False
    if len(clean.get("contacts_after_gather", [])) != 2:
        print("FAIL clean take: expected 2 contacts after the gather, got", clean.get("contacts_after_gather"))
        ok = False
    if not slide["slides_R"] or slide["slides_R"][0]["metres"] < 1.0:
        print("FAIL the 1.2 m slide was not found:", slide["slides_R"])
        ok = False
    if slide["slides_L"]:
        print("FAIL a slide was reported on the foot that stepped:", slide["slides_L"])
        ok = False
    if not any("contacts" in f for f in extra["faults"]):
        print("FAIL the third step was not reported:", extra["faults"], extra.get("contacts_after_gather"))
        ok = False

    for name, report in (("clean", clean), ("slide", slide), ("extra step", extra)):
        print("%-10s gather f%s, contacts %s, faults %s" % (
            name, report.get("gather"), report.get("contacts_after_gather"), report["faults"]))
    print("FOOT_CHECKS_TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
