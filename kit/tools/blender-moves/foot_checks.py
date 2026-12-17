"""Foot contacts, slides and the step count after the gather, for any move on a rig.

Two faults a draft can pass every other check with:
  * a foot that is drawn along the floor instead of stepping (a slide), and
  * more than two new foot contacts between the gather and the jump (travelling, NBA Rule 10 Section XIII).

The checks work on plain arrays, one value per frame, so they run without Blender (see test_foot_checks.py).
`sample_rig` reads those arrays from a Rigify rig and a ball when Blender is there:

    python foot_checks.py shot.blend --rig rig --ball ball [first last]

Exit code 1 when a fault is found. A real quick foot move can skim the floor for a few frames, so compare each
reported slide with the player's own frames before calling it wrong: the report gives its length in seconds.
"""
import sys

import numpy as np

PLANTED, SLIDING, AIR = "P", "S", "a"


def foot_states(height, xy, fps, floor=None, low=0.025, slow=0.5):
    """State of one foot per frame: planted, sliding (on the floor but moving) or in the air.

    height: lowest point of the shoe per frame (m). xy: its horizontal position per frame (n x 2, m).
    floor: height of a planted shoe; default is the median of `height` over the frames where it is lowest.
    low: a shoe within this of the floor is on it. slow: a shoe on the floor slower than this (m/s) is planted.
    """
    height = np.asarray(height, float)
    xy = np.asarray(xy, float)
    n = len(height)
    if floor is None:
        floor = float(np.median(np.sort(height)[: max(1, n // 4)]))
    states = []
    for i in range(n):
        a, b = max(i - 1, 0), min(i + 1, n - 1)
        speed = float(np.linalg.norm(xy[b] - xy[a])) * fps / max(b - a, 1)
        if height[i] - floor > low:
            states.append(AIR)
        else:
            states.append(PLANTED if speed < slow else SLIDING)
    return states


def spans(states, wanted):
    """(first, last) index pairs of each run of frames whose state is in `wanted`."""
    out, cur = [], None
    for i, s in enumerate(states):
        if s in wanted:
            cur = [i, i] if cur is None else [cur[0], i]
        elif cur is not None:
            out.append(tuple(cur))
            cur = None
    if cur is not None:
        out.append(tuple(cur))
    return out


def slides(states, xy, fps, min_seconds=0.06, min_travel=0.20):
    """Runs where the foot stays on the floor while moving, at least `min_seconds` long and `min_travel` m far.

    A toe-off, a touch-down or a toe skimming the floor in the swing gives a few such frames, so short runs
    are left out.
    """
    xy = np.asarray(xy, float)
    out = []
    for first, last in spans(states, SLIDING):
        seconds = (last - first + 1) / fps
        travel = float(np.linalg.norm(xy[last] - xy[first]))
        if seconds >= min_seconds and travel >= min_travel:
            out.append({"first": first, "last": last, "metres": travel, "seconds": seconds})
    return out


def gather_index(palm_ball_left, palm_ball_right, on=0.17):
    """First frame with both palms on the ball (palm to ball centre within `on` m), or None."""
    both = np.nonzero((np.asarray(palm_ball_left) <= on) & (np.asarray(palm_ball_right) <= on))[0]
    return int(both[0]) if len(both) else None


def steps_after_gather(states_left, states_right, gather):
    """New foot contacts from the gather to the jump. More than two is travelling.

    The jump is the longest stretch after the gather with both feet in the air, so a short hop into a
    two-foot stop is not taken for it. Feet already on the floor at the gather are not counted.
    """
    n = len(states_left)
    both_air = [AIR if states_left[i] == AIR and states_right[i] == AIR else PLANTED for i in range(n)]
    flights = [(a, b) for a, b in spans(both_air, AIR) if a > gather]
    feet_off = max(flights, key=lambda ab: ab[1] - ab[0])[0] if flights else n
    contacts = []
    for side, states in (("L", states_left), ("R", states_right)):
        for first, _last in spans(states, PLANTED + SLIDING):
            if gather < first < feet_off:
                contacts.append((first, side))
    return {"contacts": sorted(contacts), "feet_off": feet_off if feet_off < n else None}


def foot_report(track, fps, first_frame=1, low=0.025, slow=0.5, on=0.17):
    """All of the above for one take. `track` holds per-frame arrays:

    height_L, height_R (m), xy_L, xy_R (n x 2, m) and, for the step count, palm_ball_L and palm_ball_R (m).
    Returns frame numbers (index + first_frame) and a list of faults in plain words.
    """
    both = np.minimum(np.asarray(track["height_L"], float), np.asarray(track["height_R"], float))
    floor = float(np.median(both))
    report = {"floor": floor, "faults": []}
    states = {}
    for side in "LR":
        states[side] = foot_states(track["height_" + side], track["xy_" + side], fps, floor, low, slow)
        report["on_floor_" + side] = [
            (a + first_frame, b + first_frame) for a, b in spans(states[side], PLANTED + SLIDING)
        ]
        found = slides(states[side], track["xy_" + side], fps)
        for s in found:
            s["first"] += first_frame
            s["last"] += first_frame
            report["faults"].append(
                "%s foot slides %.2f m along the floor, frames %d to %d (%.2f s)"
                % (side, s["metres"], s["first"], s["last"], s["seconds"])
            )
        report["slides_" + side] = found
    report["states"] = states
    if "palm_ball_L" in track and "palm_ball_R" in track:
        gather = gather_index(track["palm_ball_L"], track["palm_ball_R"], on)
        if gather is not None:
            steps = steps_after_gather(states["L"], states["R"], gather)
            report["gather"] = gather + first_frame
            report["contacts_after_gather"] = [(i + first_frame, side) for i, side in steps["contacts"]]
            report["feet_off"] = None if steps["feet_off"] is None else steps["feet_off"] + first_frame
            if len(steps["contacts"]) > 2:
                report["faults"].append(
                    "%d new foot contacts between the gather and the jump (two allowed)" % len(steps["contacts"])
                )
    return report


def sample_rig(rig, ball, first, last, toe="DEF-toe.{s}", foot="DEF-foot.{s}", hand="DEF-hand.{s}", heel_drop=0.08):
    """Read the arrays `foot_report` needs from a Rigify rig (and a ball object, or None), frames first..last.

    The shoe's lowest point is the lower of the toe bone's ends and the ankle minus `heel_drop`.
    """
    import bpy

    scene = bpy.context.scene
    bones = rig.pose.bones
    world = np.array(rig.matrix_world)

    def point(v):
        return world[:3, :3] @ np.array(v) + world[:3, 3]

    track = {k + s: [] for k in ("height_", "xy_") for s in "LR"}
    if ball is not None:
        track.update({"palm_ball_L": [], "palm_ball_R": []})
    for frame in range(first, last + 1):
        scene.frame_set(frame)
        centre = np.array(ball.matrix_world.translation) if ball is not None else None
        for s in "LR":
            toe_head = point(bones[toe.format(s=s)].head)
            toe_tail = point(bones[toe.format(s=s)].tail)
            ankle = point(bones[foot.format(s=s)].head)
            track["height_" + s].append(min(toe_head[2], toe_tail[2], ankle[2] - heel_drop))
            track["xy_" + s].append(toe_head[:2])
            if centre is not None:
                palm = (point(bones[hand.format(s=s)].head) + point(bones[hand.format(s=s)].tail)) / 2
                track["palm_ball_" + s].append(float(np.linalg.norm(palm - centre)))
    return {k: np.array(v) for k, v in track.items()}


def print_report(report):
    for side in "LR":
        print("%s foot on the floor, frames: %s" % (side, report["on_floor_" + side]))
    if "gather" in report:
        print("gather (both palms on the ball) at frame %d" % report["gather"])
        print("new foot contacts before the jump: %s" % report["contacts_after_gather"])
        print("both feet in the air from frame %s" % report["feet_off"])
    for fault in report["faults"]:
        print("FAULT: " + fault)
    if not report["faults"]:
        print("no slide, two steps or fewer")


def main(argv):
    import bpy

    args = [a for a in argv if not a.endswith(".py")]
    blend = next(a for a in args if a.endswith(".blend"))
    rig_name = args[args.index("--rig") + 1] if "--rig" in args else "rig"
    ball_name = args[args.index("--ball") + 1] if "--ball" in args else "ball"
    numbers = [int(a) for a in args if a.isdigit()]
    bpy.ops.wm.open_mainfile(filepath=blend)
    scene = bpy.context.scene
    first, last = numbers[:2] if len(numbers) >= 2 else (scene.frame_start, scene.frame_end)
    track = sample_rig(bpy.data.objects[rig_name], bpy.data.objects.get(ball_name), first, last)
    report = foot_report(track, scene.render.fps, first_frame=first)
    print_report(report)
    return 1 if report["faults"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
