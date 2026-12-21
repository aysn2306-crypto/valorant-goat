import math

import bpy
import numpy as np
import scene_kit as sk
from mathutils import Matrix, Vector
from scipy.ndimage import gaussian_filter1d

from motion import at, track
from player import athlete
from survey import spec, tc


def stadium(sc):
    sk.court(
        dict(wood="#ebb978", wood2="#da9e62", key="#164386", apron="#143773", line="#fff6df", rim="#ff4d0f"),
        tiers=False,
    )
    obj = bpy.data.objects
    dark = sk.flat_mat("Boundary", "#14274a")
    red = sk.flat_mat("Signal", "#fc521d", 0.2)
    white = sk.flat_mat("Paint", "#fffcf1", 0.15)
    blue = sk.flat_mat("Boards", "#071a42")
    led = sk.flat_mat("LED", "#318bf7", 0.65)
    for o in obj:
        if o.name.startswith(("corner3", "three", "sideline")):
            o.data.materials[0] = dark
    sk._arc("Centre inset", 0, 4.191, 0.86, 0, 360, 0.043, 0.005, white)
    for j in [-1, 1]:
        sk._plane("Inner lane", j * 1.8288 - 0.025, j * 1.8288 + 0.025, -1.60, 4.19, 0.005, white)
        for i in range(5):
            sk._plane(
                "Tick",
                j * 2.438 - 0.12,
                j * 2.438 + 0.12,
                0.0 + i * 0.92,
                0.05 + i * 0.92,
                0.006,
                red if not i else white,
            )
        sk._plane("Seat stripe", j * 7.3 - 0.04, j * 7.3 + 0.04, -1.56, 12.72, 0.007, red)
    # Transparent backboard with double painted border.
    obj["backboard"].hide_render = True
    obj["board_square"].hide_render = True
    for w, h, z, m, d in [
        (1.83, 1.068, 3.43, blue, 0.056),
        (1.78, 1.02, 3.43, white, 0.023),
        (0.61, 0.46, 3.28, white, 0.036),
    ]:
        for s in [-1, 1]:
            sk._box("Glass edge", (0, -0.395, z + s * h / 2), (w, 0.046, d), m)
            sk._box("Glass edge", (s * w / 2, -0.395, z), (d, 0.046, h), m)
    sk._box("Rim bracket", (0, -0.30, 3.038), (0.16, 0.18, 0.045), red)
    sk._box("Board pad", (0, -0.39, 2.89), (1.89, 0.108, 0.09), blue)
    sk._box("Clock housing", (0, -0.52, 4.32), (0.72, 0.16, 0.60), dark)
    for x in [-0.126, 0.126]:
        for j in range(7):
            if j not in ([1, 2] if x < 0 else [0, 2, 3, 5, 6]):
                continue
            dx, dz = [
                (0, 0.184),
                (0.086, 0.094),
                (0.086, -0.094),
                (0, -0.184),
                (-0.086, -0.094),
                (-0.086, 0.094),
                (0, 0),
            ][j]
            sk._box(
                "Clock",
                (x + dx, -0.425, 4.32 + dz),
                (0.158 if not dx else 0.034, 0.013, 0.034 if not dx else 0.157),
                red,
            )
    # Woven net, displaced at the rim crossing.
    obj["net"].hide_render = True
    vs = []
    fs = []
    for j in range(12):
        for sign in [-1, 1]:
            for i in range(8):
                a = (j + sign * i * 0.5) * math.tau / 12
                r = 0.225 - 0.095 * min(i / 5, 1)
                k = len(vs)
                for da, dz in [(-0.03, 0), (0.03, 0), (0, 0.009)]:
                    vs.append((r * math.cos(a + da), r * math.sin(a + da), 3.04 - i * 0.061 + dz))
                if i:
                    for l in range(3):
                        fs.append((k + l, k + (l + 1) % 3, k - 3 + (l + 1) % 3, k - 3 + l))
    me = bpy.data.meshes.new("Cotton")
    me.from_pydata(vs, [], fs)
    net = bpy.data.objects.new("Cotton", me)
    sc.collection.objects.link(net)
    me.materials.append(white)
    net.shape_key_add(name="Rest")
    sw = net.shape_key_add(name="Swish")
    for d in sw.data:
        u = (3.04 - d.co.z) / 0.427
        d.co += Vector((0.09, -0.21, -0.059)) * u
    for f, v in [(383, 0), (390, 1), (397, 0), (402, 0.24), (410, 0)]:
        sw.value = v
        sw.keyframe_insert("value", frame=f)
    for i in range(12):
        sk._box("Bleacher", (11.3 + i * 0.79, 5, 0.39 + i * 0.51), (0.85, 40, 0.58), blue)
    for j in range(6):
        sk._box("Bench", (-2, -5 - j * 0.87, 0.44 + j * 0.48), (26, 0.89, 0.54), blue)
    for i in range(-1, 8):
        sk._box("Court LED", (8.9, 2.62 * i, 0.44), (0.22, 2.58, 0.88), blue)
        for k in [-1, 1]:
            sk._box("LED trim", (8.77, 2.62 * i, 0.45 + k * 0.34), (0.03, 2.58, 0.045), led if i % 2 else red)
    # One low-poly crowd mesh, split into rows with gaps for aisles.
    vs = []
    fs = []
    ms = []
    rng = np.random.default_rng(30)
    colors = [
        "#192246",
        "#122146",
        "#334773",
        "#151c38",
        "#7d4941",
        "#234f92",
        "#ced4da",
        "#b68a76",
        "#754c48",
        "#433543",
    ]

    def piece(x, y, z, r, height, idx):
        off = len(vs)
        for h, s in [(0, 0.88), (0.76, 1), (1, 0.64)]:
            for i in range(6):
                vs.append(
                    (
                        x + s * r * math.cos(i * math.pi / 3),
                        y + s * r * math.sin(i * math.pi / 3),
                        z + h * height,
                    )
                )
        for k in range(2):
            for i in range(6):
                a = off + k * 6 + i
                b = off + k * 6 + (i + 1) % 6
                fs.append((a, b, b + 6, a + 6))
                ms.append(idx)
        fs.append(list(range(off + 12, off + 18)))
        ms.append(idx)

    for row in range(12):
        for seat in range(-30, 27):
            if seat % 13 < 2:
                continue
            x = 11.2 + row * 0.79
            y = seat * 0.61 + rng.uniform(-0.09, 0.09)
            z = 0.6 + 0.51 * row
            h = rng.uniform(0.47, 0.8)
            piece(x, y, z, 0.28, h, int(rng.choice([0, 0, 1, 2, 2, 3, 3, 4, 5, 6])))
            piece(x, y, z + h, 0.124, 0.242, int(rng.integers(7, 10)))
            piece(x, y, z + h + 0.168, 0.13, 0.115, 3)
    me = bpy.data.meshes.new("Stands")
    me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new("Stands", me)
    sc.collection.objects.link(o)
    for i, c in enumerate(colors):
        me.materials.append(sk.flat_mat("Crowd" + str(i), c))
    for p, j in zip(me.polygons, ms):
        p.material_index = j


def light(sc):
    sk.arena_lights(sc, (-4, 7), pool=0, ambient=0)
    for l in list(bpy.data.lights):
        l.energy = 0
    # Warm directional hard light, cool fill baked into materials for a noise-free PS1 pass.
    d = bpy.data.lights.new("Overhead", "SUN")
    d.energy = 2.55
    d.angle = 0
    o = bpy.data.objects.new("Overhead", d)
    sc.collection.objects.link(o)
    o.rotation_euler = Vector((0.51, -0.36, -1)).to_track_quat("-Z", "Y").to_euler()
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        if not b:
            continue
        if m.name.startswith("Crowd") or m.name == "Boards":
            b.inputs["Base Color"].default_value = tuple(
                v * 0.38 for v in b.inputs["Base Color"].default_value[:3]
            ) + (1.0,)
        if b.inputs["Emission Strength"].default_value == 0:
            b.inputs["Emission Strength"].default_value = 0.37
            if b.inputs["Base Color"].is_linked:
                nt.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"])
            else:
                b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value


def cameras(sc, pts):
    # Stabilized review crops. Blender lens shift retains exactly the solved rays.
    for n, (cx, cy) in [("A1", (734, 632)), ("A4", (1504, 601))]:
        cal = tc.calibrate(spec(n))
        cam = sk.look_camera(sc, n, cal["cam_pos"], [0, 0, 1])
        cam.rotation_euler = (Matrix(cal["R"]).transposed() @ Matrix.Diagonal((1, -1, -1))).to_euler()
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.lens = cal["focal_px"] * 36 / 464
        cam.data.shift_x = (cx - 960) / 464
        cam.data.shift_y = (540 - cy) / 464
    c = tc.calibrate(spec("A1"))
    cam = sk.look_camera(sc, "Broadcast", c["cam_pos"], [0, 0, 1])
    sc.camera = cam
    guide = gaussian_filter1d(np.array([list(p["Hip"]) for p in pts]), 6, axis=0)
    framing = track(
        [
            [145, 3.9, 1.29, 0],
            [185, 3.41, 1.2, 0],
            [230, 3.02, 1.14, 0],
            [267, 2.78, 1.17, 0],
            [280, 2.82, 1.17, 0],
            [296, 3.27, 1.434, 0],
            [308, 3.51, 1.52, 0],
            [324, 3.39, 1.39, 0],
            [331, 3.62, 1.3, 0],
            [346, 5.0, 1.3, 0.77],
            [354, 4.3, 1.3, 1],
            [375, 3.49, 1.3, 1],
            [389, 2.89, 1.3, 1],
            [420, 3.37, 1.3, 1],
            [444, 3.58, 1.3, 1],
        ]
    )
    basket = track(
        [
            [331, -1.78, 3.12, 4.95],
            [349, -1.19, 2.09, 4.79],
            [354, -0.94, 1.83, 4.68],
            [370, -0.54, 0.93, 4.01],
            [385, -0.08, 0, 3.13],
            [395, 0.026, -0.13, 2.93],
            [444, 0.1, -0.21, 2.81],
        ]
    )
    for f in range(145, 445):
        h, z, w = at(framing, f)
        q = guide[f - 145].copy()
        q[2] = z
        q[1] -= np.interp(f, [145, 185, 242, 264, 290, 321, 331], [0.31, 0.04, -0.36, -0.05, 0.20, 0.32, 0.43])
        target = Vector(q * (1 - w) + w * at(basket, f))
        ray = target - cam.location
        cam.rotation_euler = ray.to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = ray.length * 36 / (h * 16 / 9)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)


def finish(sc, rig, pts):
    athlete(rig)
    stadium(sc)
    light(sc)
    cameras(sc, pts)
    sk.ps1_render_settings(sc, (768, 432), samples=3)
    sc.cycles.max_bounces = 0
    sc.render.use_persistent_data = True
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 15
    sc.render.film_transparent = False
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 2
    sc.render.filepath = "//frames/hero/"
