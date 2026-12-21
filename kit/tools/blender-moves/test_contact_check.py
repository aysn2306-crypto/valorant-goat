"""Proof that contact_check.py passes a clean shot and catches each fault it is meant to catch.

    .venv-blender-moves/bin/python test_contact_check.py      ->  CONTACT_TEST PASS

Builds two small scenes with the bpy module: a stand-in body (two legs, a torso, a hand) whose vertex groups use
Rigify names, a ball, a rim position, a backboard and a net. The clean scene holds the ball in the hand, lets it go
on a true free-fall arc through the middle of the ring and checks that every check passes. The faulty scene has the
ball floating off the hand, flying in a straight line (no gravity) into the rim metal, the net strings and the backboard,
teleporting into the left leg, the legs crossing through each other and a foot under the floor; each of those
checks must FAIL. Joint limits need a rig and are covered by test_v4_faults-style rigs, not here.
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
    ok &= check(bad, rel, ["held", "flight", "rim", "board", "net", "ball_body", "ball_inside", "self_overlap", "floor"], False)
    print("CONTACT_TEST", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)
