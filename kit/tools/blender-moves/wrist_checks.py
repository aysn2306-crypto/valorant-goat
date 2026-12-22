"""How far each wrist is bent sideways, per frame, for any move on a rig.

A hand can sit on the ball with every finger touching and still look broken, because the forearm meets it from an
angle a wrist can't reach. The contact checks don't see that. A wrist bends a long way back or forward, but sideways
(toward the thumb or the little finger) only about 20 to 35 degrees, so that is the angle checked here.

The checks work on plain arrays, so they run without Blender (see test_wrist_checks.py). `sample_rig` reads them from
a Rigify rig when Blender is there:

    python wrist_checks.py shot.blend --rig rig [--limit 35] [first last]

Exit code 1 when a wrist passes the limit. A pass doesn't prove the hand looks right: compare it with real frames.
"""
import sys

import numpy as np


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def wrist_angles(elbow, wrist, index, middle, pinky):
    """(sideways, back) in degrees per frame. Every input is n x 3: joint positions, the last three are knuckles.

    sideways: forearm out of line with the hand within the plane of the palm; plus is a bend toward the little finger.
    back: size of the bend out of the palm's plane, either way.
    """
    forearm = unit(np.asarray(wrist, float) - np.asarray(elbow, float))
    fingers = unit(np.asarray(middle, float) - np.asarray(wrist, float))
    across = np.asarray(index, float) - np.asarray(pinky, float)
    across = unit(across - fingers * np.sum(across * fingers, axis=-1, keepdims=True))
    normal = np.cross(fingers, across)
    along = np.sum(forearm * fingers, axis=-1)
    out = np.sum(forearm * normal, axis=-1)
    side = np.sum(forearm * across, axis=-1)
    sideways = np.degrees(np.arcsin(np.clip(side, -1, 1)))
    back = np.degrees(np.abs(np.arctan2(out, along)))
    return sideways, back


def wrist_report(track, first_frame=1, limit=35.0):
    """`track` maps a side ("L", "R") to the five arrays of `wrist_angles`. Returns angles, spans and faults."""
    report = {"faults": []}
    for side, joints in track.items():
        sideways, back = wrist_angles(*joints)
        bad = np.nonzero(np.abs(sideways) > limit)[0]
        runs = np.split(bad, np.nonzero(np.diff(bad) > 1)[0] + 1) if len(bad) else []
        spans = []
        for run in runs:
            worst = int(run[np.argmax(np.abs(sideways[run]))])
            span = {"first": int(run[0]) + first_frame, "last": int(run[-1]) + first_frame,
                    "worst": worst + first_frame, "degrees": float(sideways[worst])}
            spans.append(span)
            report["faults"].append(
                "%s wrist bent up to %.0f degrees toward the %s, frames %d to %d (worst at %d)"
                % (side, abs(span["degrees"]), "little finger" if span["degrees"] > 0 else "thumb",
                   span["first"], span["last"], span["worst"])
            )
        report[side] = {"sideways": sideways, "back": back, "spans": spans}
    return report


def sample_rig(rig, first, last, elbow="DEF-forearm.{s}", hand="DEF-hand.{s}", knuckle="DEF-f_{f}.01.{s}"):
    """Read the arrays `wrist_report` needs from a Rigify rig, frames first..last."""
    import bpy

    bones = rig.pose.bones
    names = {s: [elbow.format(s=s), hand.format(s=s)] + [knuckle.format(f=f, s=s) for f in ("index", "middle", "pinky")]
             for s in "LR"}
    track = {s: [[] for _ in range(5)] for s in "LR"}
    for frame in range(first, last + 1):
        bpy.context.scene.frame_set(frame)
        for s in "LR":
            for values, name in zip(track[s], names[s]):
                values.append(np.array(rig.matrix_world @ bones[name].head))
    return {s: [np.array(v) for v in track[s]] for s in "LR"}


def print_report(report, first_frame, limit):
    for side in "LR":
        sideways = report[side]["sideways"]
        worst = int(np.argmax(np.abs(sideways)))
        print("%s wrist: most sideways bend %.0f degrees at frame %d" % (side, abs(sideways[worst]), worst + first_frame))
    for fault in report["faults"]:
        print("FAULT: " + fault)
    if not report["faults"]:
        print("no wrist bent sideways past %.0f degrees" % limit)


def main(argv):
    import argparse

    import bpy

    ap = argparse.ArgumentParser(description="Sideways bend of both wrists, per frame")
    ap.add_argument("blend")
    ap.add_argument("--rig", default="rig")
    ap.add_argument("--limit", type=float, default=35.0)
    ap.add_argument("frames", nargs="*", type=int, help="first and last frame (default: the scene's)")
    args = ap.parse_args(argv)
    bpy.ops.wm.open_mainfile(filepath=args.blend)
    scene = bpy.context.scene
    first, last = args.frames[:2] if len(args.frames) >= 2 else (scene.frame_start, scene.frame_end)
    report = wrist_report(sample_rig(bpy.data.objects[args.rig], first, last), first, args.limit)
    print_report(report, first, args.limit)
    return 1 if report["faults"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
