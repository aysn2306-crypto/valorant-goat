"""Proof that contact_check.py passes a clean shot and catches each fault it is meant to catch.

    .venv-blender-moves/bin/python test_contact_check.py      ->  CONTACT_TEST PASS

Builds two small scenes with the bpy module: a stand-in body (two legs, a torso, a hand) whose vertex groups use
Rigify names, a ball, a rim position, a backboard and a net. The clean scene holds the ball in the hand, lets it go
on a true free-fall arc through the middle of the ring and checks that every check passes. The faulty scene has the
ball floating off the hand, flying in a straight line (no gravity) into the rim metal, the net strings and the backboard,
teleporting into the left leg, the legs crossing through each other and a foot under the floor; each of those
checks must FAIL. The third scene holds what a frame by frame look misses: a ball that jumps through a leg between two
frames, a bounce that turns in mid-air, a ring that is too small, a net that never moves on a make, a foot that hovers
and a jump that hangs in the air. Joint limits need a rig and are covered by test_v4_faults-style rigs, not here.
"""
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import bmesh  # noqa: E402
import numpy as np  # noqa: E402

import contact_check as cc  # noqa: E402

FPS = 30
RIM = (0.0, 3.0, 3.048)
BALL_R = cc.BALL_R_NBA


def plain_maths():
    ok = True
    # a ball through the middle of the ring is clear of the metal; 0.2 m off centre it is not
    ok &= cc.sphere_torus_gap(RIM, BALL_R, RIM, cc.RIM_INNER_R + cc.RIM_TUBE_R, cc.RIM_TUBE_R) > 0.1
    off = (RIM[0] + 0.2, RIM[1], RIM[2])
    ok &= cc.sphere_torus_gap(off, BALL_R, RIM, cc.RIM_INNER_R + cc.RIM_TUBE_R, cc.RIM_TUBE_R) < 0
    # a sphere 5 cm into a box face overlaps by 5 cm
    g = cc.sphere_box_gap((0, 0, 0.5 + BALL_R - 0.05), BALL_R, (0, 0, 0), np.eye(3), (1, 1, 0.5))
    ok &= abs(g + 0.05) < 1e-9
    # an exact free fall has no acceleration error, a straight line has 9.81
    t = np.arange(10) / FPS
    fall = np.stack([t, 0 * t, 5 * t - 0.5 * cc.G * t * t], 1)
    line = np.stack([t, 0 * t, 5 * t], 1)
    ok &= np.abs(cc.free_fall_errors(fall, FPS)).max() < 1e-6
    ok &= abs(np.abs(cc.free_fall_errors(line, FPS)).max() - cc.G) < 1e-6
    ok &= cc.crosses_ring_down((0, 3, 3.1), (0, 3, 3.0), RIM, cc.RIM_INNER_R, BALL_R)
    ok &= not cc.crosses_ring_down((0.5, 3, 3.1), (0.5, 3, 3.0), RIM, cc.RIM_INNER_R, BALL_R)
    ok &= cc.part_of("DEF-thigh.L") == "thigh.L" and cc.part_of("DEF-f_index.01.R") == "hand.R"
    ok &= cc.part_of("DEF-spine.003") == "torso" and cc.part_of("DEF-hand.R") == "hand.R"
    # a real bounce that lands between two frames: 0.76 back, at the floor. The same arc raised 10 cm turns in mid-air
    def bounce(e, lift=0.0, fps=60, t_hit=0.5042):
        v0 = cc.G * t_hit
        return [BALL_R + lift + (0.5 * cc.G * (t_hit ** 2 - t * t) if t < t_hit else
                                 e * v0 * (t - t_hit) - 0.5 * cc.G * (t - t_hit) ** 2) for t in np.arange(45) / fps]
    b = cc.floor_bounces(bounce(0.76), BALL_R, 60)
    ok &= len(b) == 1 and abs(b[0][2] / b[0][1] - 0.76) < 0.02 and abs(b[0][3]) < 0.005
    b = cc.floor_bounces(bounce(0.4), BALL_R, 60)
    ok &= len(b) == 1 and abs(b[0][2] / b[0][1] - 0.4) < 0.02
    b = cc.floor_bounces(bounce(0.76, 0.1), BALL_R, 60)
    ok &= len(b) == 1 and abs(b[0][3] - 0.1) < 0.01
    # drag against the motion is allowed, the same push along the motion is not
    v = np.array([9.0, 0.0, 0.0])
    ok &= cc.drag_free_error((-1.6, 0, 0), v) < 1e-6 and cc.drag_free_error((1.6, 0, 0), v) > 1.5
    # a cord 5 cm from the ball centre is found although both its ends are far away
    ok &= abs(cc.segment_distances(np.zeros(3), np.array([[0.05, -1, 0]]), np.array([[0.05, 1, 0]]))[0] - 0.05) < 1e-9
    # a hinge about bone Z is measured as Z; a joint that bends every way has no hinge
    axis, share = cc.hinge_axis([(0, 0, 0.9)] * 10, [60] * 10)
    ok &= abs(axis[2] - 1) < 1e-6 and share > 0.99
    ok &= cc.hinge_axis([(math.cos(a), 0, math.sin(a)) for a in np.linspace(0, 3, 20)], [60] * 20)[1] < 0.8
    print("plain maths", "PASS" if ok else "FAIL")
    return bool(ok)


def add_part(bm, deform, groups, shape, **kw):
    """Add a primitive to the bmesh and remember its new vertices under a vertex group name."""
    before = set(bm.verts)
    if shape == "cyl":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=kw["r"], radius2=kw["r"], depth=kw["h"],
                              matrix=__import__("mathutils").Matrix.Translation(kw["at"]))
    elif shape == "box":
        bmesh.ops.create_cube(bm, size=1.0, matrix=__import__("mathutils").Matrix.Translation(kw["at"])
                              @ __import__("mathutils").Matrix.Diagonal((*kw["size"], 1.0)))
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=kw["r"],
                                  matrix=__import__("mathutils").Matrix.Translation(kw["at"]))
    groups[deform] = [v for v in bm.verts if v not in before]


def fcurves(ob):
    act = (ob.animation_data or ob.data.shape_keys.animation_data).action
    if hasattr(act, "layers"):
        ad = ob.animation_data or ob.data.shape_keys.animation_data
        return act.layers[0].strips[0].channelbag(ad.action_slot).fcurves
    return act.fcurves


def build_subtle():
    """60 fps: two feet that jump and hang, one hovering; a ball that skips through a shin, bounces above the floor and
    goes through a small ring with a dead net."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = 60, 1.0
    sc.frame_start, sc.frame_end = 1, 146
    bm = bmesh.new()
    groups = {}
    for sd, x in (("L", -0.15), ("R", 0.15)):
        add_part(bm, "DEF-shin." + sd, groups, "cyl", r=0.04, h=0.5, at=(x, 0.0, 0.4))
        add_part(bm, "DEF-foot." + sd, groups, "box", size=(0.1, 0.28, 0.08), at=(x, 0.0, 0.04))
    add_part(bm, "DEF-spine.001", groups, "box", size=(0.4, 0.25, 0.6), at=(0.0, 0.0, 1.2))
    bm.verts.index_update()
    bm.normal_update()
    me = bpy.data.meshes.new("Body")
    ids = {name: [v.index for v in vs] for name, vs in groups.items()}
    bm.to_mesh(me)
    bm.free()
    body = bpy.data.objects.new("Body", me)
    sc.collection.objects.link(body)
    for name, vs in ids.items():
        body.vertex_groups.new(name=name).add(vs, 1.0, "REPLACE")
    body.shape_key_add(name="Basis")
    sk = body.shape_key_add(name="hover")
    for i in ids["DEF-foot.R"]:
        sk.data[i].co.z += 0.03
    for f, v in ((9, 0.0), (10, 1.0), (30, 1.0), (31, 0.0)):
        sk.value = v
        sk.keyframe_insert("value", frame=f)
    # up 0.3 m in 0.1 s, hangs there for 0.4 s, down again
    for f, z in ((40, 0.0), (46, 0.3), (70, 0.3), (76, 0.0)):
        body.location.z = z
        body.keyframe_insert("location", frame=f)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=BALL_R, segments=32, ring_count=16)
    ball = bpy.context.active_object
    ball.name = "Ball"
    rim = np.array([0.0, 5.0, 3.048])
    dt = 1 / 60
    for f in range(1, 147):
        if f <= 36:                                         # through the left shin at 24 m/s: clear on both frames
            p = np.array([-0.15, -0.2 + 0.4 * (f - 6), 0.4])
        elif f <= 90:                                       # falls, turns 10 cm above the floor
            t, h = (f - 37) * dt, 0.8
            tb = math.sqrt(2 * h / cc.G)
            z = h - cc.G * t * t / 2 if t < tb else 0.76 * cc.G * tb * (t - tb) - cc.G * (t - tb) ** 2 / 2
            p = np.array([2.0, 0.0, BALL_R + 0.10 + z])
        else:                                               # a clean make, 100 to 150
            t = (f - 91) * dt
            v0 = np.array([0.0, -3.0, 0.0])
            p = rim + np.array([0, 0, 0]) + v0 * (t - 0.6) + np.array([0, 0, 0.5 * cc.G * (0.36 - t * t)])
        ball.location = p.tolist()
        ball.keyframe_insert("location", frame=f)
    bpy.ops.mesh.primitive_torus_add(location=rim.tolist(), major_radius=0.2286, minor_radius=0.012, major_segments=48)
    bpy.context.active_object.name = "Ring"
    pts, eds = [], []
    for k in range(5):
        for j in range(12):
            a, r = 2 * math.pi * (j + k / 2) / 12, 0.2286 - 0.02 * k
            pts.append((rim[0] + r * math.cos(a), rim[1] + r * math.sin(a), rim[2] - 0.1 * k))
            if k:
                eds += [((k - 1) * 12 + j, k * 12 + j), ((k - 1) * 12 + (j + 1) % 12, k * 12 + j)]
    nme = bpy.data.meshes.new("Net")
    nme.from_pydata(pts, eds, [])
    sc.collection.objects.link(bpy.data.objects.new("Net", nme))
    for ob in (ball, body):
        for fc in fcurves(ob):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    path = os.path.join(tempfile.gettempdir(), "contact_subtle.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    return path


def check_subtle(path):
    import json
    cc.main([path, "--body", "Body", "--ball", "Ball", "--ring-mesh", "Ring", "--net", "Net", "--expect-make",
             "--json", path + ".json"])
    rep = json.load(open(path + ".json"))["checks"]
    got = {k for k, v in rep.items() if v["status"] == "FAIL"}
    want = {"swept", "bounce", "ring", "net", "net_react", "hover", "airborne", "no_contact"}
    print("subtle fails:", sorted(got), "expected:", sorted(want), "->", "PASS" if got == want else "FAIL")
    return got == want


def build(faulty):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = FPS, 1.0
    sc.frame_start, sc.frame_end = 1, 64 if faulty else 55
    hold = (0.0, 0.0, 2.2)
    bm = bmesh.new()
    groups = {}
    add_part(bm, "DEF-thigh.L", groups, "cyl", r=0.07, h=0.9, at=(-0.12, 0.0, 0.45))
    add_part(bm, "DEF-thigh.R", groups, "cyl", r=0.07, h=0.9, at=(0.12, 0.0, 0.45))
    add_part(bm, "DEF-spine.001", groups, "box", size=(0.4, 0.25, 0.6), at=(0.0, 0.0, 1.2))
    add_part(bm, "DEF-hand.R", groups, "sphere", r=0.05, at=(hold[0], hold[1] - 0.16, hold[2]))
    bm.normal_update()
    me = bpy.data.meshes.new("Body")
    index = {}
    for name, verts in groups.items():
        for v in verts:
            index[v] = name
    bm.verts.index_update()
    names = [index[v] for v in bm.verts]
    bm.to_mesh(me)
    bm.free()
    body = bpy.data.objects.new("Body", me)
    sc.collection.objects.link(body)
    for name in groups:
        vg = body.vertex_groups.new(name=name)
        vg.add([i for i, n in enumerate(names) if n == name], 1.0, "REPLACE")
    if faulty:  # legs cross and the left foot goes under the floor at frame 58
        body.shape_key_add(name="Basis")
        sk = body.shape_key_add(name="cross")
        for i, n in enumerate(names):
            co = me.vertices[i].co
            if n == "DEF-thigh.R":
                sk.data[i].co = (co.x - 0.2, co.y, co.z)
            if n == "DEF-thigh.L" and co.z < 0.05:
                sk.data[i].co = (co.x, co.y, co.z - 0.05)
        for f, v in ((57, 0.0), (58, 1.0), (59, 0.0)):
            sk.value = v
            sk.keyframe_insert("value", frame=f)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=BALL_R, segments=32, ring_count=16)
    ball = bpy.context.active_object
    ball.name = "Ball"
    release = 20
    # free fall from the hand through the middle of the ring in 1.0 s
    p0 = np.array(hold)
    t_hit = 1.0
    v = np.array([(RIM[0] - p0[0]) / t_hit, (RIM[1] - p0[1]) / t_hit, 0.0])
    v[2] = (RIM[2] - p0[2] + 0.5 * cc.G * t_hit * t_hit) / t_hit
    for f in range(1, sc.frame_end + 1):
        if f <= release:
            p = p0.copy()
            if faulty and 5 <= f <= 8:
                p = p0 + np.array([0.0, 0.08, 0.0])          # floats away from the hand
        else:
            t = (f - release) / FPS
            if faulty:   # straight line (no gravity), 0.2 m off centre: into the rim tube and the strings
                q = np.array([RIM[0] + 0.2, RIM[1], RIM[2]])
                p = p0 + (q - p0) * (t / t_hit)
            else:
                p = p0 + v * t + np.array([0.0, 0.0, -0.5 * cc.G * t * t])
        if faulty and 60 <= f <= 62:
            p = np.array([-0.12, 0.0, 0.5])                 # inside the left leg
        ball.location = p.tolist()
        ball.keyframe_insert("location", frame=f)
    for fc in ball.animation_data.action.layers[0].strips[0].channelbag(ball.animation_data.action.slots[0]).fcurves \
            if hasattr(ball.animation_data.action, "layers") else ball.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"

    # backboard: front face 0.381 m behind the rim centre
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, RIM[1] + 0.381 + 0.025, RIM[2] + 0.4))
    board = bpy.context.active_object
    board.name = "Board"
    board.scale = (1.83, 0.05, 1.07)
    bpy.ops.object.transform_apply(scale=True)
    # net: loose vertices under the ring. The clean scene's net is only its top band, because a ball that drops
    # through a real net pushes the lower strings aside, and a static stand-in net cannot do that.
    nme = bpy.data.meshes.new("Net")
    pts = []
    for k in range(6 if faulty else 2):
        z = RIM[2] - 0.08 * k
        r = cc.RIM_INNER_R - 0.012 * k
        for j in range(24):
            a = 2 * math.pi * j / 24
            pts.append((RIM[0] + r * math.cos(a), RIM[1] + r * math.sin(a), z))
    nme.from_pydata(pts, [], [])
    net = bpy.data.objects.new("Net", nme)
    sc.collection.objects.link(net)
    if not faulty:  # the ball goes through at frame 50 and the net answers
        net.shape_key_add(name="Basis")
        sk = net.shape_key_add(name="swish")
        for i in range(24, 48):
            sk.data[i].co.z -= 0.05
        for f, v in ((50, 0.0), (52, 1.0), (55, 0.2)):
            sk.value = v
            sk.keyframe_insert("value", frame=f)
    path = os.path.join(tempfile.gettempdir(), "contact_%s.blend" % ("bad" if faulty else "good"))
    bpy.ops.wm.save_as_mainfile(filepath=path)
    return path, release


def check(path, release, expect_fail, expect_make):
    args = ["--body", "Body", "--ball", "Ball", "--rim", ",".join(str(x) for x in RIM), "--board", "Board",
            "--net", "Net", "--catch", "1", "--release", str(release)]
    if expect_make:
        args.append("--expect-make")
    code = cc.main([path] + args + ["--json", path + ".json"])
    import json
    rep = json.load(open(path + ".json"))
    got_fail = {k for k, v in rep["checks"].items() if v["status"] == "FAIL"}
    ok = got_fail == set(expect_fail)
    print("scene", os.path.basename(path), "fails:", sorted(got_fail), "expected:", sorted(expect_fail),
          "->", "PASS" if ok else "FAIL")
    return ok and (code == (1 if expect_fail else 0))


if __name__ == "__main__":
    ok = plain_maths()
    good, rel = build(False)
    ok &= check(good, rel, [], True)
    bad, rel = build(True)
    ok &= check(bad, rel, ["held", "flight", "rim", "board", "net", "ball_body", "ball_inside", "self_overlap", "floor",
                          "no_contact"], False)
    ok &= check_subtle(build_subtle())
    print("CONTACT_TEST", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
