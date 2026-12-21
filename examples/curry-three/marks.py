"""Manual picks, in stabilized crops at native resolution. Paired rows are A1 then A4."""

import numpy as np
from scipy.optimize import least_squares

from survey import floor, matrix, project, raw, tc

events = dict(pickup=267, dip=277, set=290, feet_off=291, release=299, landing=326, hands_down=332)
replay = [138, 145, 157, 158, 167, 193, 199]
names = "Head Neck RHip RKnee RAnkle LHip LKnee LAnkle RShoulder RElbow RWrist LShoulder LElbow LWrist".split()
# Joints hidden behind torso, shorts and crossing defender are interpolated estimates.
# fmt: off
marks=[
[[255,248,258,266,269,350,269,395,277,450,238,347,210,390,178,440,278,277,276,309,238,282,235,276,211,313,207,283],
 [119,226,132,244,155,310,120,348,145,399,157,319,151,371,181,424,135,250,132,280,89,290,124,258,119,291,75,298]],
[[196,271,196,291,214,371,215,414,206,449,174,371,148,414,123,475,222,301,230,346,207,339,171,299,164,346,174,339],
 [138,239,147,262,172,327,150,377,208,431,187,345,171,397,203,451,150,268,146,310,108,322,148,283,151,325,111,333]],
[[152,236,155,254,179,350,177,409,172,470,147,350,141,410,124,469,180,261,208,263,193,225,135,266,133,269,160,226],
 [169,201,172,224,179,292,170,352,206,425,181,315,176,379,192,443,174,218,140,215,139,198,162,241,140,227,144,196]],
[[150,230,154,248,179,345,177,406,172,468,146,345,138,405,124,465,180,255,207,251,191,219,133,258,133,263,159,219],
 [169,196,172,219,178,288,171,349,206,420,181,311,177,374,192,439,173,212,139,209,139,192,161,235,141,221,143,191]],
[[141,199,147,214,172,307,172,367,170,427,140,307,138,366,138,423,170,218,196,174,189,137,128,222,145,175,167,144],
 [182,158,180,180,171,251,178,308,197,388,182,270,175,337,173,402,181,171,167,130,150,100,160,197,141,150,128,107]],
[[107,259,117,281,151,365,168,416,189,471,118,372,108,404,95,402,140,283,176,289,165,254,95,295,83,330,102,303],
 [178,234,178,256,185,315,169,365,181,429,163,333,130,366,87,393,186,256,165,286,141,253,163,275,146,300,134,266]],
[[87,283,101,300,142,385,174,422,188,471,112,393,82,429,64,444,128,306,155,334,178,348,81,318,66,345,88,334],
 [179,258,177,279,193,342,170,379,181,430,184,355,157,400,150,454,191,273,188,312,199,330,167,293,142,329,121,298]]]
# fmt: on
def ref(i, j):
    return dict(zip(names, np.array(marks[i][j]).reshape(-1, 2) + [550 + 800 * j, 350]))


Ps = [matrix(n) for n in raw]


def point(a, b):
    return tc.triangulate(Ps, [np.array(a) + [550, 350], np.array(b) + [1350, 350]], [1, 1])


def pose(i):
    a, b = ref(i, 0), ref(i, 1)
    m = {k: tc.triangulate(Ps, [a[k], b[k]], [1, 1])[0] for k in names}
    m["Hip"] = (m["RHip"] + m["LHip"]) / 2
    return m


def arc():
    # A1 299,304,309,... 334 then 364..384, stabilized proxy crop x=650, width=1000 -> 470.
    frames = [299, 304, 309, 314, 319, 324, 329, 334, 364, 369, 374, 379, 384]
    uv = np.array(
        [
            [49, 206],
            [72, 169],
            [95, 133],
            [118, 101],
            [139, 63],
            [160, 40],
            [182, 20],
            [203, 6],
            [321, 10],
            [340, 24],
            [358, 41],
            [375, 64],
            [394, 93],
        ]
    ) / 0.47 + [650, 0]

    def residual(X):
        x, y, z, T = X
        ps = []
        for f in frames:
            t = (f - 299) * 1.001 / 60
            p = np.array([x, y, z]) * (1 - t / T) + [0, 0, 3.048 * t / T + 4.905 * t * (T - t)]
            ps.append(project(Ps[0], p))
        return (np.array(ps) - uv).ravel()

    X = least_squares(residual, [-3.7, 6.55, 2.7, 1.44]).x
    x, y, z, T = X
    vh = np.hypot(x, y) / T
    vz = (3.048 - z) / T + 4.905 * T
    print("flight", X, np.degrees(np.arctan2(vz, vh)), np.hypot(vz, vh), np.sqrt(np.mean(residual(X) ** 2) * 2))
    return X


if __name__ == "__main__":
    arc()
    import jumpshot_kit as jk
    from mathutils import Vector

    for i, e in enumerate(events):
        p = pose(i)
        print(
            e,
            "hip",
            p["Hip"].round(3),
            "head",
            p["Head"].round(3),
            "ankles",
            p["RAnkle"].round(3),
            p["LAnkle"].round(3),
        )
        print(jk.joint_angles({k: Vector(x) for k, x in p.items()}))
        print(
            "lengths",
            np.round(
                [
                    np.linalg.norm(p[a] - p[b])
                    for a, b in [
                        ("RShoulder", "LShoulder"),
                        ("RHip", "RKnee"),
                        ("RKnee", "RAnkle"),
                        ("RShoulder", "RElbow"),
                        ("RElbow", "RWrist"),
                    ]
                ],
                3,
            ),
        )
    for a, b in [
        ((176, 212), (146, 185)),
        ((197, 128), (146, 77)),
        ((205, 90), (127, 36)),
        ((219, 269), (70, 290)),
    ]:
        print(a, point(a, b))
    for x, y in [
        (1475, 698),
        (1440, 636),
        (1350, 580),
        (1290, 645),
        (1260, 690),
        (1190, 730),
        (1100, 760),
        (1000, 750),
        (900, 780),
        (820, 820),
        (670, 846),
        (720, 846),
        (740, 844),
    ]:
        print((x, y), floor(Ps[0], [x, y]).round(3))


def anchored():
    # 299 is the first free sample. Use A4 as depth prior, minimize A1 reprojection over flight.
    # See arc() for samples
    x, y, z = -3.70, 6.52, 2.73
    frames = [299, 304, 309, 314, 319, 324, 329, 334, 364, 369, 374, 379, 384]
    uv = np.array(
        [
            [49, 206],
            [72, 169],
            [95, 133],
            [118, 101],
            [139, 63],
            [160, 40],
            [182, 20],
            [203, 6],
            [321, 10],
            [340, 24],
            [358, 41],
            [375, 64],
            [394, 93],
        ]
    ) / 0.47 + [650, 0]

    def err(v):
        T = v[0]
        t = (np.array(frames) - 299) * 1.001 / 60
        return (
            np.array(
                [
                    project(
                        Ps[0], np.array([x, y, z]) * (1 - a / T) + [0, 0, 3.048 * a / T + 4.905 * a * (T - a)]
                    )
                    for a in t
                ]
            )
            - uv
        ).ravel()

    T = least_squares(err, [1.44]).x[0]
    vh = np.hypot(x, y) / T
    vz = (3.048 - z) / T + 4.905 * T
    print("anchored", T, np.degrees(np.arctan2(vz, vh)), np.hypot(vz, vh), np.sqrt(np.mean(err([T]) ** 2) * 2))


if __name__ == "__main__":
    anchored()
