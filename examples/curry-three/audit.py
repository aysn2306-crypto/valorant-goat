import json
import sys
from pathlib import Path

import bpy
import foot_checks as fc
import jumpshot_kit as jk

from marks import events, pose
from rig import Vector, configure


def inspect_take(rig, ball, rim, out, full=True):
    sc = bpy.context.scene
    configure()
    t = fc.sample_rig(rig, ball, 145, 444)
    feet = fc.foot_report(t, 60, 145)
    fc.print_report(feet)
    feet.pop("states")
    ev = dict(pickup=267, dip=277, set=290, feet_off=291, release=299, landing=326, hands_down=332)
    prop = jk.check_proportions(
        rig,
        dict(
            height_m=1.880,
            wingspan_m=1.918,
            shoulder_width_m=0.35,
            thigh_m=0.445,
            shin_m=0.46,
            upper_arm_m=0.31,
            forearm_m=0.275,
        ),
    )
    real = {e: {k: Vector(v) for k, v in pose(i).items()} for i, e in enumerate(events)}
    poses = jk.pose_match(rig, real, ev)
    timings = jk.phase_timing(events, ev)
    refs = {290: (0.02, 0.24, 0.10), 299: (0.04, 0.55, 0.63)}
    # 298 last touch, 299 first free. Report both samples.
    qa = jk.qa_report(
        rig,
        ball,
        rim,
        f_from=267,
        f_release=298,
        ref_ball_head=refs,
        ref_frames=events,
        garments=["Jersey", "Shorts"] if full else [],
        body=bpy.data.objects.get("Body"),
        garment_skin={n: bpy.data.objects.get(n + "_skin") for n in ["Jersey", "Shorts"]},
    )
    ranges = dict(
        set_up_cm=(2, 18),
        set_forward_cm=(16, 32),
        release_up_cm=(55, 71),
        feet_off_to_release_s=(0.1, 0.167),
        air_s=(0.4, 0.584),
        pickup_to_release_s=(0.5, 1.134),
        landing_drift_m=(0.1, 0.3),
        guide_off_lead_frames=(1, 3),
        feet_width_release_cm=(20, 36),
        feet_stagger_release_cm=(0, 14),
        follow_hold_s=(0.30, 0.48),
    )
    move = jk.move_checks(rig, ball, ev, ranges, front=Vector((0.5, -0.866, 0)))
    for f, key, lo, hi in [(290, "set_m", 1.82, 1.98), (299, "free_m", 2.63, 2.83)]:
        sc.frame_set(f)
        z = ball.matrix_world.translation.z
        move["values"][key] = z
        if not lo <= z <= hi:
            move["fail"].append(f"{key} = {z} outside {lo} to {hi}")
    print(move)
    probe = {}
    for f in range(255, 337):
        sc.frame_set(f)
        pos = ball.matrix_world.translation
        b = rig.pose.bones
        probe[f] = [
            round(v, 4)
            for v in (
                pos.z,
                *[t["height_" + s][f - 145] for s in "RL"],
                *[t["palm_ball_" + s][f - 145] for s in "RL"],
                b["DEF-hand.R"].head.z,
                b["DEF-spine.006"].head.z,
                b["DEF-spine"].head.z,
            )
        ]
        if f in [265, 266, 267, 277, 289, 290, 291, 298, 299, 325, 326, 332]:
            print(f, probe[f])
    result = dict(proportions=prop, qa=qa, timing=timings, move=move, pose=poses, feet=feet, probe=probe)
    json.dump(
        result, open(out / "logs" / ("gate.json" if full else "rough.json"), "w"), indent=2, default=float
    )


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    bpy.ops.wm.open_mainfile(filepath=str(out / "curry_three.blend"))
    ob = bpy.data.objects
    inspect_take(ob["rig"], ob["ball"], ob["Target"], out)
