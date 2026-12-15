"""Proof that the 1:1 checks catch the faults seen in a real draft (v4, 15 Dec): arms not to his wingspan, a knee
locked straight, feet staggered at the release, the ball set above the head instead of in front of the forehead,
and the follow-through held after he has dropped his hands.

It animates the same jump shot twice on a Rigify rig: GOOD (fitted to the player, knees bent, feet together, ball
set in front of the forehead, hands dropped after the release) and V4 (default proportions, straight legs, one
foot back, ball above the head, arms held up). GOOD stands in for the real capture: its joint points become the
"real" reference, its numbers become the measured ranges. The test passes only if GOOD passes every check and V4
fails each check it should. Run: python test_v4_faults.py  (exit 1 if a check misses a fault)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, addon_utils
from mathutils import Vector
addon_utils.enable("rigify", default_set=True)
import jumpshot_kit as jk

HEIGHT, WINGSPAN = 1.98, 2.12          # example player; use his listed height and measured wingspan
EV = dict(pickup=10, dip=16, feet_off=22, set=24, release=27, landing=40)
FWD = Vector((0, -1, 0))


def build(fit):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("rigify", default_set=True)
    sc = bpy.context.scene
    sc.render.fps, sc.frame_start, sc.frame_end = 30, 1, 60
    bpy.ops.object.armature_human_metarig_add()
    meta = bpy.context.active_object
    if fit:
        jk.fit_metarig(meta, HEIGHT, WINGSPAN)
    bpy.context.view_layer.objects.active = meta
    bpy.ops.pose.rigify_generate()
    rig = bpy.data.objects["rig"]
    for pb in rig.pose.bones:
        if pb.get("IK_FK") is not None:
            pb["IK_FK"] = 0.0
    rim = bpy.data.objects.new("Rim", None)
    sc.collection.objects.link(rim)
    rim.location = (0, -4.5, jk.RIM_H)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=jk.BALL_R)
    ball = bpy.context.active_object
    return sc, rig, ball, rim


def key(rig, name, frame, offset):
    """Key a control at its rest position plus an offset in armature space (metres)."""
    pb = rig.pose.bones[name]
    sc = bpy.context.scene
    sc.frame_set(frame)
    pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    rest = rig.data.bones[name].matrix_local.copy()
    m = pb.matrix.copy()
    m.translation = rest.translation + Vector(offset)
    pb.matrix = m
    pb.keyframe_insert("location", frame=frame)


def animate(rig, good):
    b = rig.data.bones
    head = b["ORG-spine.006"].head_local
    sh = b["ORG-upper_arm.R"].head_local
    hand0 = b["hand_ik.R"].matrix_local.translation
    def hand_at(p):                      # offset that puts the right wrist at armature point p
        return tuple(p - hand0)
    for f, z in ((1, -0.08), (EV["pickup"], -0.12), (EV["dip"], -0.2), (EV["feet_off"], 0.0), (30, 0.16),
                 (EV["landing"], -0.1), (60, -0.04)):
        key(rig, "torso", f, (0, 0, z if good else max(z, 0.0)))
    for s, x in (("L", 1), ("R", -1)):
        back = 0.0 if good or s == "R" else 0.32          # V4: guide-side foot well behind
        for f, z in ((1, 0), (EV["feet_off"], 0), (30, 0.24 if good else 0.16), (EV["landing"], 0), (60, 0)):
            key(rig, "foot_ik." + s, f, (0, back, z))
    chest = sh + Vector((0.12, -0.3, -0.1))
    set_good = head + Vector((0.1, -0.2, 0.05))           # in front of the forehead
    set_v4 = head + Vector((0.12, -0.05, 0.38))           # above the head, arm nearly straight
    rel_pt = head + Vector((0.12, -0.25, 0.42))
    up = head + Vector((0.12, -0.35, 0.45))
    drop = sh + Vector((0.05, -0.25, -0.35))
    keys = [(1, sh + Vector((0.1, -0.2, -0.5))), (EV["pickup"], chest),
            (EV["set"], set_good if good else set_v4), (EV["release"], rel_pt), (31, up)]
    keys += [(37, drop), (60, drop)] if good else [(37, up), (60, up)]
    for f, p in keys:
        key(rig, "hand_ik.R", f, hand_at(p))


def run(good, real=None, ranges=None):
    sc, rig, ball, rim = build(fit=good)
    animate(rig, good)
    jk.ball_from_hand(rig, ball, "R", EV["pickup"], EV["release"], rim)
    prop = jk.check_proportions(rig, {"height_m": HEIGHT, "wingspan_m": WINGSPAN})
    pts = {}
    for ev, f in EV.items():
        sc.frame_set(f)
        pts[ev] = jk.rig_points(rig)
    mc = jk.move_checks(rig, ball, EV, ranges or {}, front=FWD) if ranges is not None else \
        jk.move_checks(rig, ball, EV, {}, front=FWD)
    pm = jk.pose_match(rig, real, EV) if real else dict(fail=[], table={})
    return dict(prop=prop, mc=mc, pm=pm, pts=pts)


good = run(True)
v = good["mc"]["values"]
print("GOOD values:", v)
TOL = dict(set_up_cm=8, set_forward_cm=8, knee_locked_s=0.1, feet_width_release_cm=8, feet_stagger_release_cm=8,
           follow_hold_s=0.1, pickup_to_release_s=0.04, air_s=0.04)
ranges = {k: (v[k] - t, v[k] + t) for k, t in TOL.items()}
ranges["knee_locked_s"] = (None, 0.1)
good = run(True, real=good["pts"], ranges=ranges)
bad = run(False, real=good["pts"], ranges=ranges)
print("V4 values:", bad["mc"]["values"])

expect_bad = {"arm scale (wingspan)": lambda r: any("wingspan" in x for x in r["prop"]["fail"]),
              "follow-through held": lambda r: any(x.startswith("follow_hold_s") for x in r["mc"]["fail"]),
              "knee locked straight": lambda r: any(x.startswith("knee_locked_s") for x in r["mc"]["fail"]),
              "feet staggered": lambda r: any(x.startswith("feet_stagger") for x in r["mc"]["fail"]),
              "ball set above the head": lambda r: any(x.startswith("set_up_cm") or x.startswith("set_forward")
                                                       for x in r["mc"]["fail"]),
              "joint angles vs the real rep": lambda r: any("knee" in x for x in r["pm"]["fail"])}
miss = []
good_fails = good["prop"]["fail"] + good["mc"]["fail"] + good["pm"]["fail"]
print("GOOD fails (want none):", good_fails)
if good_fails:
    miss.append("GOOD run should pass")
for name, test in expect_bad.items():
    ok = test(bad)
    print("V4 %-28s %s" % (name, "caught" if ok else "MISSED"))
    if not ok:
        miss.append(name)
print("V4 pose_match fails:", bad["pm"]["fail"][:8])
print("V4_TEST", "PASS" if not miss else "FAIL " + ", ".join(miss))
sys.exit(1 if miss else 0)
