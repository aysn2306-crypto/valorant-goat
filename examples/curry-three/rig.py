"""Rigify export. Condense twist segments to the measured two-link chains, bake local transforms."""

import bpy  # Initialize embedded modules first.
import addon_utils
import drive_from_points as dp
import jumpshot_kit as jk
import numpy as np
from mathutils import Matrix, Vector

from motion import at, grip

X, Y, Z = [Vector(v) for v in np.eye(3)]


def mat(pos, rot):
    m = rot.to_4x4()
    m.translation = pos
    return m


def frame(x, y):
    y = y.normalized()
    z = x.cross(y).normalized()
    return Matrix((y.cross(z), y, z)).transposed()


def configure():
    jk.NAMES.update(
        finger="DEF-f_{f}.0{i}.{s}", thumb="DEF-thumb.0{i}.{s}", head="DEF-spine.006", neck="DEF-spine.004"
    )


def create():
    addon_utils.enable("rigify", default_set=True)
    bpy.ops.object.armature_human_metarig_add()
    meta = bpy.context.object
    jk.fit_metarig(meta, 1.88, 1.918)
    bpy.ops.pose.rigify_generate()
    rig = bpy.data.objects["rig"]
    # Work on the generated skeleton. Keep original long bones, replace controller and split chains for game export.
    bpy.context.view_layer.objects.active = rig
    rig.animation_data_clear()
    rig.data.animation_data_clear()
    for b in rig.pose.bones:
        for c in list(b.constraints):
            b.constraints.remove(c)
        b.custom_shape = None
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    defs = {}

    def put(n, a, b, parent, normal=Y):
        defs[n] = (a, b, parent, normal)

    put("spine", 0.985 * Z, 1.581 * Z, "root")
    put("spine.004", 1.581 * Z, 1.755 * Z, "spine")
    put("spine.006", 1.755 * Z, 1.88 * Z, "spine.004")
    for s, j in zip([".R", ".L"], [-1, 1]):
        a = X * 0.093 * j + Z * 0.08
        k = a + 0.46 * Z
        h = k + 0.445 * Z
        put("thigh" + s, h, k, "spine")
        put("shin" + s, k, a, "thigh" + s)
        toe = a - 0.12 * Y - 0.08 * Z
        put("foot" + s, a, toe, "shin" + s, Z)
        put("toe" + s, toe, toe - 0.07 * Y, "foot" + s, Z)
        dir = j * X
        sh = dir * 0.175 + 1.532 * Z
        el = sh + 0.31 * dir
        w = el + 0.275 * dir
        put("upper_arm" + s, sh, el, "spine", Z)
        put("forearm" + s, el, w, "upper_arm" + s, Z)
        put("hand" + s, w, w + 0.10 * dir, "forearm" + s, Z)
        for fi, y, ln in [
            ("f_index", -0.022, 0.093),
            ("f_middle", 0, 0.099),
            ("f_ring", 0.022, 0.091),
            ("f_pinky", 0.043, 0.074),
            ("thumb", -0.038, 0.079),
        ]:
            p = w + dir * (0.043 if fi == "thumb" else 0.10) + Y * y
            v = (dir - (Y * 0.74 if fi == "thumb" else Y * (-y * 3.4))).normalized()
            parent = "hand" + s
            for i, kf in enumerate([0.44, 0.32, 0.24], 1):
                q = p + v * (ln * kf)
                name = fi + ".0" + str(i) + s
                put(name, p, q, parent, Z)
                parent = name
                p = q
    for b in list(eb):
        if b.name != "root" and b.name not in ["ORG-" + k for k in defs]:
            eb.remove(b)
    for b in eb:
        b.use_connect = False
    root = eb["root"]
    root.head = (0, 0, 0)
    root.tail = (0, 0, 0.15)
    root.use_deform = False
    for n, (a, b, par, no) in defs.items():
        for pre in ["ORG-", "DEF-"]:
            k = pre + n
            e = eb.get(k) or eb.new(k)
            e.use_connect = False
            e.parent = root if par == "root" else eb[pre + par]
            e.head = a
            e.tail = b
            e.align_roll(no)
            e.use_deform = pre == "DEF-"
            e.inherit_scale = "FULL"
            e.use_inherit_rotation = True
            e.use_local_location = True
    bpy.ops.object.mode_set(mode="OBJECT")
    # Reset leftover Rigify flags and object data on the export.
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis = Matrix.Identity(4)
        pb.lock_location = (False,) * 3
        pb.lock_rotation = (False,) * 3
        pb.lock_scale = (False,) * 3
        if pb.name.startswith("ORG-"):
            c = pb.constraints.new("COPY_TRANSFORMS")
            c.target = rig
            c.subtarget = "DEF-" + pb.name[4:]
    for o in list(bpy.data.objects):
        if o != rig:
            bpy.data.objects.remove(o, do_unlink=True)
    for c in list(rig.data.collections_all)[::-1]:
        rig.data.collections.remove(c)
    coll = rig.data.collections.new("Performance")
    for b in rig.data.bones:
        coll.assign(b)
        b.hide = b.name.startswith("ORG-")
    rig.data.display_type = "STICK"
    rig.show_in_front = False
    for k in ["rig_id", "rig_ui"]:
        if k in rig.data:
            del rig.data[k]
    bpy.context.view_layer.update()
    print("rig", jk.rig_proportions(rig))
    return rig


def animate(rig, out):
    pts, fps = dp.load_court_json(out / "track.json")
    prev = {}
    roll = {}

    def swing(n, base, vec):
        r = roll.get(n, Matrix.Identity(3))
        v = r @ base
        r = v.rotation_difference(vec.normalized()).to_matrix() @ r
        roll[n] = r
        return r

    sc = bpy.context.scene
    rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
    for f, p in enumerate(pts, 145):
        worlds = {"root": rest["root"]}

        def key(n, pos, r):
            n = "DEF-" + n
            pb = rig.pose.bones[n]
            par = pb.parent.name
            worlds[n] = mat(pos, r) @ rest[n].to_3x3().to_4x4()
            basis = rest[n].inverted() @ rest[par] @ worlds[par].inverted() @ worlds[n]
            q = basis.to_quaternion()
            if n in prev and q.dot(prev[n]) < 0:
                q.negate()
            prev[n] = q
            pb.location = basis.translation
            pb.rotation_quaternion = q
            pb.keyframe_insert("location", frame=f)
            pb.keyframe_insert("rotation_quaternion", frame=f)

        up = (p["Neck"] - p["Hip"]).normalized()
        trunk = frame(p["left"], up) @ frame(X, Z).transposed()
        key("spine", p["Hip"], trunk)
        key("spine.004", p["Neck"], frame(p["left"], p["Head"] - p["Neck"]) @ frame(X, Z).transposed())
        key("spine.006", p["Head"], frame(Z.cross(p["look"]), -p["look"]))
        for s, j in zip("RL", [-1, 1]):
            d = "." + s
            h, k, a, sh, e, w, N, V = [
                p[s + t] for t in ["Hip", "Knee", "Ankle", "Shoulder", "Elbow", "Wrist", "Normal", "Finger"]
            ]
            for n, pos, vec in [("thigh", h, k - h), ("shin", k, a - k)]:
                key(n + d, pos, frame(p["left"], vec) @ frame(X, -Z).transposed())
            shoe = frame(p[s + "Left"], -p[s + "Shoe"])
            key("foot" + d, a, shoe)
            key("toe" + d, a + shoe @ (-0.12 * Y - 0.08 * Z), shoe)
            # Parallel transport avoids a twist flip at full extension.
            key("upper_arm" + d, sh, swing("a" + s, j * X, e - sh))
            key("forearm" + d, e, swing("b" + s, j * X, w - e))
            # Local -Z is the rest palm normal on both hands.
            hand = frame(N, j * V) @ frame(-Z, X).transposed()
            key("hand" + d, w, hand)
    # Smooth the recovery wrist in its parent frame, leaving the forearm path intact.
    pb = rig.pose.bones["DEF-hand.R"]
    qs = []
    for f in range(317, 344):
        sc.frame_set(f)
        qs.append(pb.rotation_quaternion.copy())
    for i in range(3, len(qs) - 3):
        pb.rotation_quaternion = qs[i].slerp(qs[i - 2].slerp(qs[i + 2], 0.5), 0.62)
        pb.keyframe_insert("rotation_quaternion", frame=i + 317)
    sc.frame_set(290)
    for s in "RL":
        c, n, v = jk.palm_frame(rig, s)
        print("palm", s, c, n, "expected", pts[145][s + "Normal"])
    curl = jk.finger_peel(
        rig,
        "R",
        298,
        grip_deg=15,
        flick_deg=-2,
        relax_deg=19,
        order=(("pinky", -6), ("ring", -4), ("middle", -2), ("index", 0)),
        f_set=267,
        thumb_off=-4,
        flick_frames=4,
    )
    # Place the pad over the last contact rather than the centre of the distal bone.
    for i in (1, 2, 3):
        pb = rig.pose.bones[f"DEF-f_index.0{i}.R"]
        jk._key_curl(pb, 16 if i > 1 else 10, 298, curl)
    jk.guide_hand_release(rig, 298, lead=2)
    for f, n in [
        (145, "Cut"),
        (243, "Pass"),
        (267, "Catch"),
        (277, "Dip"),
        (290, "Set"),
        (291, "Lift"),
        (299, "Free"),
        (326, "Land"),
        (332, "Hands down"),
        (385, "Basket"),
    ]:
        sc.timeline_markers.new(n, frame=f)
    return pts


def ball_keys(rig, ball, rim, pts):
    sc = bpy.context.scene
    print(
        "Aim",
        jk.aim_at_target(
            rig,
            rim,
            keys=[(145, 0), (253, 0), (267, 1), (380, 1), (406, 0)],
            head_inf=0.32,
            neck_inf=0,
            eyes=False,
        ),
    )
    res = jk.ball_from_hand(
        rig,
        ball,
        "R",
        267,
        298,
        rim,
        launch_deg=54.315,
        spin_rps=2,
        f_end=386,
        roll=[(f, float(at(grip, f)[5])) for f in range(267, 299)],
    )
    print("flight", res)
    # The incoming pass from the far wing enters the hero crop shortly before the catch.
    sc.frame_set(267)
    start = ball.location.copy()
    ball.hide_render = True
    ball.keyframe_insert("hide_render", frame=213)
    ball.hide_render = False
    ball.keyframe_insert("hide_render", frame=214)
    for f in range(145, 267):
        t = (max(214, f) - 267) / 60
        ball.location = start + Vector((-12.9 * t, 6.32 * t, -2.78 * t - 4.905 * t * t))
        ball.keyframe_insert("location", frame=f)
        ball.rotation_euler.x = t * 7
        ball.keyframe_insert("rotation_euler", frame=f)
    ball.rotation_euler.x = 0
    ball.keyframe_insert("rotation_euler", frame=267)
    sc.frame_set(386)
    end = ball.location.copy()
    for f in range(387, 445):
        t = (f - 386) / 60
        z = end.z - 6.45 * t - 4.905 * t * t
        if z < 0.1194:
            tau = t - ((6.45**2 + 19.62 * (end.z - 0.1194)) ** 0.5 - 6.45) / 9.81
            z = 0.1194 + 5.7 * tau - 4.905 * tau**2
        ball.location = (end.x + 1.46 * t, end.y - 2.1 * t, z)
        ball.keyframe_insert("location", frame=f)
