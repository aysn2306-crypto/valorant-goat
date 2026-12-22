"""Shoulders and elbows past what a body can do, per frame, for any move on a rig.

A tracker that loses an arm behind the body often guesses the elbow through the chest. The hand still lands in the
right place, so contact and wrist checks pass, and on screen the arm looks dislocated. Three things are checked,
all in the trunk's own frame (forward, up, and out to that arm's side, from the shoulder and hip joints):

- across: the upper arm pointing in over the chest. A hanging arm is stopped by the ribs after about 12 degrees, an arm
  raised to shoulder height goes about 40 degrees past straight ahead, and the limit runs between the two.
- behind: the upper arm further back than about 65 degrees from hanging.
- turn: the forearm swung out (or in behind the back) further than the upper arm can turn in its socket.
- fold: the elbow closed tighter than the forearm and the biceps allow.

The checks work on plain arrays, so they run without Blender (see test_arm_checks.py). `sample_rig` reads them from
a Rigify rig when Blender is there:

    python arm_checks.py shot.blend --rig rig [first last]

Exit code 1 on a fault. A pass doesn't prove the arm looks right: compare it with real frames from every side.
"""
import sys

import numpy as np

ACROSS_DOWN = 12.0      # degrees in past the trunk's side plane, arm hanging
ACROSS_LEVEL = 40.0     # the same with the upper arm at shoulder height or above
BEHIND = 65.0
TURN_OUT = 80.0
TURN_IN = 100.0
FOLD = 30.0             # smallest angle between upper arm and forearm


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def dot(a, b):
    return np.sum(a * b, axis=-1)


def trunk_axes(left_shoulder, right_shoulder, left_hip, right_hip):
    """(forward, up, right) of the trunk per frame, from four n x 3 joint tracks in a z-up world."""
    ls, rs, lh, rh = (np.asarray(v, float) for v in (left_shoulder, right_shoulder, left_hip, right_hip))
    right = unit(rs - ls)
    up = (ls + rs - lh - rh) / 2
    up = unit(up - right * dot(up, right)[:, None])
    return np.cross(up, right), up, right


def arm_angles(side, shoulder, elbow, wrist, axes):
    """Degrees per frame: `across` (plus is in over the chest), `behind`, `turn` (plus is out), `fold`, and `room`,
    how far across the arm may go at the height it is held."""
    forward, up, right = axes
    out = right if side == "R" else -right
    upper = unit(np.asarray(elbow, float) - np.asarray(shoulder, float))
    fore = unit(np.asarray(wrist, float) - np.asarray(elbow, float))
    a = np.stack([dot(upper, forward), dot(upper, up), dot(upper, out)], -1)
    b = np.stack([dot(fore, forward), dot(fore, up), dot(fore, out)], -1)
    across = np.degrees(np.arcsin(np.clip(-a[:, 2], -1, 1)))
    height = np.clip(1 + a[:, 1], 0, 1)
    room = ACROSS_DOWN + (ACROSS_LEVEL - ACROSS_DOWN) * height
    behind = np.degrees(np.arcsin(np.clip(-a[:, 0], -1, 1)))
    fold = np.degrees(np.arccos(np.clip(-dot(a, b), -1, 1)))
    # carry "straight ahead" along as the arm swings up from hanging: that is where the forearm points with no turn
    down = np.array([0.0, -1.0, 0.0])
    axis = np.cross(np.broadcast_to(down, a.shape), a)
    ahead = np.array([1.0, 0.0, 0.0])
    k = 1 / np.maximum(1 + dot(down, a), 0.05)
    zero = ahead + np.cross(axis, ahead) + np.cross(axis, np.cross(axis, ahead)) * k[:, None]
    zero = unit(zero - a * dot(a, zero)[:, None])
    swing = b - a * dot(a, b)[:, None]
    turn = np.degrees(np.arctan2(dot(swing, np.cross(a, zero)), dot(swing, zero)))
    turn = np.where(np.linalg.norm(swing, axis=-1) < 0.35, 0.0, turn)      # a nearly straight arm has no readable turn
    return {"across": across, "room": room, "behind": behind, "turn": turn, "fold": fold}


def spans_of(over, first_frame):
    """[(first, last, worst)] frames for every run where `over` (amount past the limit) is above zero."""
    bad = np.nonzero(over > 0)[0]
    runs = np.split(bad, np.nonzero(np.diff(bad) > 1)[0] + 1) if len(bad) else []
    return [(int(r[0]) + first_frame, int(r[-1]) + first_frame, int(r[np.argmax(over[r])]) + first_frame) for r in runs]


def arm_report(track, first_frame=1):
    """`track`: {"L": (shoulder, elbow, wrist), "R": (...), "hips": (left, right)}, n x 3 each.
    Returns the angles per side and a list of faults."""
    axes = trunk_axes(track["L"][0], track["R"][0], *track["hips"])
    report = {"faults": []}
    for side in "LR":
        ang = arm_angles(side, *track[side], axes)
        report[side] = ang
        for over, values, text in (
            (ang["across"] - ang["room"], ang["across"], "upper arm {:.0f} degrees in across the chest"),
            (ang["behind"] - BEHIND, ang["behind"], "upper arm {:.0f} degrees behind the body"),
            (ang["turn"] - TURN_OUT, ang["turn"], "forearm swung out {:.0f} degrees"),
            (-TURN_IN - ang["turn"], -ang["turn"], "forearm swung in {:.0f} degrees"),
            (FOLD - ang["fold"], ang["fold"], "elbow folded to {:.0f} degrees"),
        ):
            for first, last, worst in spans_of(over, first_frame):
                report["faults"].append(
                    f"{side} {text.format(values[worst - first_frame])}, frames {first} to {last} (worst at {worst})")
    return report


def sample_rig(rig, first, last, upper="ORG-upper_arm.{s}", fore="ORG-forearm.{s}", hand="ORG-hand.{s}",
               thigh="ORG-thigh.{s}"):
    """Read the arrays `arm_report` needs from a Rigify rig, frames first..last."""
    import bpy

    bones = rig.pose.bones
    names = {s: [n.format(s=s) for n in (upper, fore, hand, thigh)] for s in "LR"}
    got = {s: [[] for _ in range(4)] for s in "LR"}
    for frame in range(first, last + 1):
        bpy.context.scene.frame_set(frame)
        for s in "LR":
            for values, name in zip(got[s], names[s]):
                values.append(np.array(rig.matrix_world @ bones[name].head))
    got = {s: [np.array(v) for v in got[s]] for s in "LR"}
    return {"L": got["L"][:3], "R": got["R"][:3], "hips": (got["L"][3], got["R"][3])}


def print_report(report, first_frame=1):
    for side in "LR":
        a = report[side]
        tight = int(np.argmax(a["across"] - a["room"]))
        print(f"{side} arm: most across {a['across'][tight]:.0f} of {a['room'][tight]:.0f} degrees at frame "
              f"{tight + first_frame}, most behind {a['behind'].max():.0f}, turn {a['turn'].min():.0f} to "
              f"{a['turn'].max():.0f}, elbow {a['fold'].min():.0f} to {a['fold'].max():.0f}")
    for fault in report["faults"]:
        print("FAULT: " + fault)
    if not report["faults"]:
        print("both shoulders and elbows inside their limits")


def main(argv):
    import argparse

    import bpy

    ap = argparse.ArgumentParser(description="Shoulder and elbow limits of both arms, per frame")
    ap.add_argument("blend")
    ap.add_argument("--rig", default="rig")
    ap.add_argument("frames", nargs="*", type=int, help="first and last frame (default: the scene's)")
    args = ap.parse_args(argv)
    bpy.ops.wm.open_mainfile(filepath=args.blend)
    scene = bpy.context.scene
    first, last = args.frames[:2] if len(args.frames) >= 2 else (scene.frame_start, scene.frame_end)
    report = arm_report(sample_rig(bpy.data.objects[args.rig], first, last), first)
    print_report(report, first)
    return 1 if report["faults"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
