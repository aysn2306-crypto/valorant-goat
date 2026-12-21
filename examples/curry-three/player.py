"""Original faceted kit and body. Ring lofts, seam bands, hand-drawn number shapes."""

import math

import bpy
import numpy as np
import scene_kit as sk
from mathutils import Vector

from rig import X, Y, Z


def athlete(rig):
    mats = {
        k: sk.flat_mat(k, "#" + h)
        for k, h in dict(
            skin="bc7950",
            skin2="a75b40",
            hair="241a20",
            fade="39252a",
            beard="442e2b",
            blue="1444ad",
            deep="0a2264",
            stripe="ea3636",
            white="fffaf2",
            sock="e2e6f3",
            ink="0f1630",
            gold="ffba41",
            lace="8091b1",
        ).items()
    }

    def obj(n, vs, fs, ms, ws):
        me = bpy.data.meshes.new(n)
        me.from_pydata(vs, [], fs)
        me.update()
        o = bpy.data.objects.new(n, me)
        bpy.context.scene.collection.objects.link(o)
        for m in mats.values():
            me.materials.append(m)
        keys = list(mats)
        for pol, m in zip(me.polygons, ms):
            pol.material_index = keys.index(m)
        for b in dict.fromkeys(ws):
            g = o.vertex_groups.new(name="DEF-" + b)
            g.add([i for i, w in enumerate(ws) if w == b], 1, "REPLACE")
        o.modifiers.new("Follow", "ARMATURE").object = rig
        return o

    vs = []
    fs = []
    ms = []
    ws = []
    groups = {"Top": [], "Legs": []}

    def loft(b, rings, color, N=12, axes=(X, Y), group=None, caps=True):
        start = len(vs)
        i0 = start
        for i, (p, a, c) in enumerate(rings):
            for j in range(N):
                q = j * math.tau / N
                vs.append(p + axes[0] * a * math.cos(q) + axes[1] * c * math.sin(q))
                ws.append(b)
            if i:
                for j in range(N):
                    k = (j + 1) % N
                    fs.append([i0 - N + j, i0 - N + k, i0 + k, i0 + j])
                    ms.append(color if isinstance(color, str) else color(i, j))
            i0 += N
        if caps:
            fs.extend([list(range(start, start + N))[::-1], list(range(i0 - N, i0))])
            ms.extend(
                [
                    color if isinstance(color, str) else color(1, 0),
                    color if isinstance(color, str) else color(len(rings) - 1, 0),
                ]
            )
        if group:
            groups[group].extend(range(start, i0))

    def column(b, r, c, n=12, group=None, caps=True):
        loft(b, [(Vector((x, y, z)), a, d) for z, a, d, x, y in r], c, n, group=group, caps=caps)

    def bulb(b, p, r, c, n=10):
        a, d, h = r
        loft(
            b,
            [
                (p + Z * q * h, a * l, d * l)
                for q, l in [(-0.99, 0.17), (-0.62, 0.8), (-0.08, 1), (0.5, 0.9), (0.93, 0.36)]
            ],
            c,
            n,
        )

    # Trunk and exposed neck.
    column(
        "spine",
        [
            (z, x, y, 0, 0)
            for z, x, y in [
                (1.012, 0.145, 0.102),
                (1.04, 0.151, 0.108),
                (1.07, 0.155, 0.106),
                (1.096, 0.148, 0.103),
                (1.14, 0.144, 0.106),
                (1.23, 0.149, 0.107),
                (1.34, 0.178, 0.117),
                (1.44, 0.197, 0.123),
                (1.492, 0.196, 0.111),
                (1.53, 0.182, 0.092),
                (1.556, 0.145, 0.077),
                (1.57, 0.087, 0.069),
            ]
        ],
        "blue",
        20,
        "Top",
        False,
    )
    column(
        "spine.004",
        [(1.515, 0.081, 0.077, 0, 0), (1.59, 0.067, 0.067, 0, 0), (1.70, 0.059, 0.062, 0, -0.006)],
        "skin",
        12,
    )
    bulb("spine", Z * 0.995, (0.152, 0.108, 0.102), "deep", 14)
    h = "spine.006"
    column(
        h,
        [
            (1.634, 0.035, 0.04, 0, -0.053),
            (1.658, 0.067, 0.075, 0, -0.035),
            (1.702, 0.083, 0.095, 0, -0.013),
            (1.751, 0.093, 0.112, 0, -0.005),
            (1.79, 0.093, 0.107, 0, 0),
            (1.836, 0.087, 0.092, 0, 0),
            (1.868, 0.062, 0.067, 0, 0),
        ],
        lambda i, j: "beard" if i <= 2 else "skin",
        16,
    )
    column(
        h,
        [
            (1.795, 0.095, 0.108, 0, 0.001),
            (1.822, 0.098, 0.11, 0, 0.002),
            (1.858, 0.087, 0.095, 0, 0),
            (1.881, 0.063, 0.067, 0, 0),
            (1.886, 0.024, 0.023, 0, 0),
        ],
        lambda i, j: "fade" if i == 1 else "hair",
        16,
    )
    bulb(h, Vector((0, -0.113, 1.738)), (0.018, 0.019, 0.022), "skin", 6)
    bulb(h, Vector((0, -0.112, 1.70)), (0.039, 0.009, 0.009), "beard", 8)
    rng = np.random.default_rng(30)
    for i in range(45):
        a = i * 2.4
        r = math.sqrt((i + 0.5) / 45)
        bulb(
            h,
            Vector((r * 0.089 * math.cos(a), r * 0.097 * math.sin(a), 1.883 - 0.051 * r * r)),
            (0.016, 0.016, rng.uniform(0.012, 0.019)),
            "hair",
            5,
        )
    for j, s in [(-1, ".R"), (1, ".L")]:
        bulb(h, Vector((j * 0.093, 0, 1.728)), (0.019, 0.017, 0.033), "skin", 8)
        bulb(h, Vector((j * 0.04, -0.108, 1.783)), (0.022, 0.006, 0.006), "hair", 6)
        sh = j * 0.175 * X + 1.532 * Z
        bulb("upper_arm" + s, sh, (0.075, 0.076, 0.076), "skin")
        for b, p, seq in [
            (
                "upper_arm",
                sh,
                [(0, 0.068), (0.079, 0.066), (0.155, 0.058), (0.20, 0.059), (0.272, 0.044), (0.316, 0.043)],
            ),
            (
                "forearm",
                sh + j * 0.31 * X,
                [
                    (-0.013, 0.041),
                    (0.048, 0.05),
                    (0.087, 0.047),
                    (0.18, 0.034),
                    (0.222, 0.029),
                    (0.234, 0.03),
                    (0.263, 0.027),
                    (0.279, 0.027),
                ],
            ),
        ]:
            loft(
                b + s,
                [(p + X * j * q, d, d * 1.08) for q, d in seq],
                lambda i, k: (
                    ("white" if i == 5 else "deep") if i in [5, 6] and b == "forearm" and j == 1 else "skin"
                ),
                10,
                (j * Y, Z),
            )
        w = sh + j * 0.585 * X
        loft(
            "hand" + s,
            [
                (w + j * X * q, d, v)
                for q, d, v in [(-0.01, 0.027, 0.024), (0.048, 0.049, 0.021), (0.10, 0.048, 0.016)]
            ],
            "skin",
            8,
            (j * Y, Z),
        )
        for fi in ["f_index", "f_middle", "f_ring", "f_pinky", "thumb"]:
            for i in [1, 2, 3]:
                bn = fi + ".0" + str(i) + s
                b = rig.data.bones["DEF-" + bn]
                r = 0.0115 if fi == "thumb" else 0.0103
                loft(
                    bn,
                    [(b.head_local - j * 0.004 * X, r, r), (b.tail_local, r * 0.89, r * 0.89)],
                    "skin",
                    6,
                    (j * Y, Z),
                )
        x = j * 0.093
        column(
            "thigh" + s,
            [
                (z, w, w * 1.10, x, 0)
                for z, w in [
                    (0.513, 0.059),
                    (0.605, 0.066),
                    (0.70, 0.074),
                    (0.782, 0.084),
                    (0.876, 0.086),
                    (0.974, 0.083),
                ]
            ],
            "sock",
        )
        column(
            "thigh" + s,
            [
                (z, w, d, x * scale, 0)
                for z, w, d, scale in [
                    (0.646, 0.096, 0.105, 1.06),
                    (0.657, 0.097, 0.107, 1.06),
                    (0.668, 0.097, 0.107, 1.06),
                    (0.681, 0.096, 0.108, 1.06),
                    (0.745, 0.095, 0.107, 1.04),
                    (0.84, 0.095, 0.108, 1),
                    (0.94, 0.092, 0.106, 0.91),
                    (0.984, 0.091, 0.106, 0.88),
                    (1.042, 0.081, 0.098, 0.83),
                ]
            ],
            "blue",
            16,
            "Legs",
            False,
        )
        column(
            "shin" + s,
            [
                (z, w, d, x, y)
                for z, w, d, y in [
                    (0.052, 0.039, 0.037, 0),
                    (0.155, 0.036, 0.036, 0),
                    (0.22, 0.039, 0.041, 0.003),
                    (0.239, 0.038, 0.04, 0.004),
                    (0.254, 0.039, 0.04, 0.003),
                    (0.271, 0.042, 0.044, 0.006),
                    (0.335, 0.057, 0.057, 0.011),
                    (0.397, 0.06, 0.064, 0.012),
                    (0.47, 0.05, 0.052, 0),
                    (0.526, 0.055, 0.056, 0),
                    (0.556, 0.058, 0.06, 0),
                ]
            ],
            lambda i, j: "white" if i <= 3 else "deep" if i == 4 else "skin" if i <= 6 else "sock",
            10,
        )
        bulb("shin" + s, Vector((x, 0, 0.539)), (0.061, 0.06, 0.064), "sock")
        column(
            "foot" + s,
            [
                (z, w, d, x, y)
                for z, w, d, y in [
                    (-0.031, 0.056, 0.137, -0.054),
                    (-0.017, 0.06, 0.139, -0.055),
                    (0.0, 0.061, 0.139, -0.055),
                    (0.028, 0.059, 0.128, -0.055),
                    (0.043, 0.053, 0.112, -0.048),
                    (0.079, 0.048, 0.069, -0.011),
                    (0.113, 0.046, 0.05, 0.005),
                ]
            ],
            lambda i, j: ["", "ink", "white", "white", "deep", "ink", "deep"][i],
            14,
        )
        for i in range(3):
            bulb(
                "foot" + s,
                Vector((x, -0.105 + i * 0.016, 0.046 + i * 0.009)),
                (0.039, 0.007, 0.006),
                "white",
                6,
            )
    # Bring the medial seam in on each leg to leave clearance through flexion.
    for i in groups["Legs"]:
        p = vs[i]
        j = 1 if ws[i].endswith("L") else -1
        if j * p.x < 0.093:
            p.x = j * (0.093 + (0.62 if p.z > 0.845 else 0.78) * (abs(p.x) - 0.093))
    body = obj("Body", vs, fs, ms, ws)
    for group, ids in groups.items():
        body.vertex_groups.new(name=group).add(ids, 1, "REPLACE")
    for group, n in [("Top", "Jersey"), ("Legs", "Shorts")]:

        def col(p):
            if group == "Top":
                if p.z < 1.04:
                    return "deep"
                if p.z < 1.07:
                    return "stripe"
                if p.z < 1.10:
                    return "white"
                if p.z > 1.555:
                    return "stripe"
                if abs(p.x) > 0.124 and abs(p.y) < 0.041:
                    return "white"
                if abs(p.x) > 0.124 and abs(p.y) < 0.068:
                    return "deep"
                if abs(p.x) < 0.084 and p.z > 1.51 and p.y < 0:
                    return "skin"
            else:
                if p.z < 0.66:
                    return "stripe"
                if p.z < 0.67:
                    return "white"
                if abs(p.x) > 0.14 and abs(p.y) < 0.03:
                    return "white"
                if abs(p.x) > 0.14 and abs(p.y) < 0.055:
                    return "deep"
            return "blue"

        sk.garment(
            body,
            rig,
            group,
            n,
            0.008,
            0.008,
            mats=list(mats.values()),
            face_mat=lambda p: mats[col(p)].name,
            refine=0,
        )
    for m in body.modifiers:
        if m.type == "MASK":
            m.show_viewport = m.show_render = False
    sk.flat_eyes(
        body,
        rig,
        "DEF-spine.006",
        [(j * 0.037, -0.111, 1.761) for j in (-1, 1)],
        mats["white"],
        mats["ink"],
        iris=0.009,
    )
    # Athletic block lettering on a curved jersey back, outlined in white then red.
    vs = []
    fs = []
    ms = []
    ws = []

    def patch(x, z, w, d, m, offset, side=1):
        k = len(vs)
        for u, v in [(x - w, z - d), (x + w, z - d), (x + w, z + d), (x - w, z + d)]:
            dep = np.interp(v, [1.12, 1.23, 1.34, 1.44, 1.495, 1.54], [0.106, 0.107, 0.117, 0.123, 0.111, 0.09])
            width = np.interp(v, [1.12, 1.23, 1.34, 1.44, 1.54], [0.144, 0.149, 0.178, 0.197, 0.182])
            vs.append((u, side * (dep * np.sqrt(max(0.1, 1 - (u / width) ** 2)) + 0.012 + offset), v))
            ws.append("spine")
        fs.append([k, k + 1, k + 2, k + 3])
        ms.append(m)

    for side in [1, -1]:
        for width, m, off in [(0.017, "white", 0), (0.010, "stripe", 0.003)]:
            for num, c in [("3", 0.056 * side), ("0", -0.056 * side)]:
                for dz in [0, 0.078, -0.078] if num == "3" else [0.078, -0.078]:
                    for j in range(-2, 3):
                        patch(c + j * 0.014, 1.312 + dz, 0.0074, width, m, off, side)
                for x in [-0.034 * side] if num == "3" else [-0.034, 0.034]:
                    for j in range(-4, 5):
                        patch(c + x, 1.312 + j * 0.017, width, 0.009, m, off + 0.0006, side)
    glyphs = ["111100100100111", "101101101101111", "110101110101101", "110101110101101", "101101010010010"]
    for i, g in enumerate(glyphs):
        for k, v in enumerate(g):
            if v == "1":
                patch(
                    (9.0 - i * 4 - k % 3) * 0.009,
                    1.473 - k // 3 * 0.009 + (2 - abs(i - 2)) * 0.006,
                    0.0046,
                    0.0046,
                    "white",
                    0.002,
                )
    obj("Thirty", vs, fs, ms, ws)
