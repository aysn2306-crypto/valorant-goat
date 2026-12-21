"""Metric keys in the kit court frame. Analytic two-link IK, contact intervals and hand frames."""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares

from marks import events, pose

norm = np.linalg.norm
U = np.array([0.0, 0.0, 1.0])


def unit(a):
    return a / max(norm(a), 1e-8)


def direction(yaw):
    a = np.radians(yaw)
    return np.array([np.sin(a), -np.cos(a), 0]), np.array([np.cos(a), np.sin(a), 0])


def track(data):
    a = np.array(data, float)
    return PchipInterpolator(a[:, 0], a[:, 1:], extrapolate=False)


def at(c, t):
    return c(np.clip(t, c.x[0], c.x[-1]))


def ik(A, B, pole, l, m):
    v = unit(B - A)
    d = min(norm(B - A), l + m - 0.0006)
    q = (l * l - m * m + d * d) / (2 * d)
    return A + v * q + unit(pole - v * (pole @ v)) * np.sqrt(max(0, l * l - q * q)), A + d * v


# Pelvis x,y,z, chest yaw, forward and lateral displacement of neck, shrug.
core = track(
    [
        [145, -2.44, 0.95, 0.94, 73, 0.09, 0.02, 0],
        [153, -1.64, 0.72, 0.97, 72, 0.08, 0.03, 0],
        [162, -0.99, 0.72, 0.87, 91, 0.10, 0.02, 0],
        [171, -1.02, 0.95, 0.93, 128, 0.07, 0.08, 0],
        [182, -1.51, 1.29, 0.91, 165, 0.12, 0.04, 0],
        [195, -2.02, 1.85, 0.86, 182, 0.16, 0.01, 0],
        [207, -2.35, 2.64, 0.94, 185, 0.13, -0.01, 0],
        [218, -2.64, 3.38, 0.90, 174, 0.16, 0.04, 0],
        [230, -2.88, 4.2, 0.94, 164, 0.13, 0.03, 0],
        [241, -3.08, 4.97, 0.89, 146, 0.12, 0.06, 0],
        [251, -3.48, 5.69, 0.87, 109, 0.08, 0.06, 0],
        [259, -3.78, 6.00, 0.96, 89, 0.12, -0.03, 0],
        [267, -3.97, 6.29, 0.899, 77, 0.205, -0.018, 0],
        [274, -4.05, 6.59, 0.83, 74, 0.257, -0.015, 0],
        [277, -4.072, 6.711, 0.835, 73, 0.257, -0.02, 0],
        [280, -4.1, 6.81, 0.807, 71, 0.242, -0.035, 0],
        [284, -4.11, 6.87, 0.84, 69, 0.198, -0.005, 0.01],
        [290, -4.082, 6.966, 1.035, 67, 0.081, 0.056, 0.022],
        [291, -4.073, 6.97, 1.08, 66, 0.078, 0.060, 0.025],
        [295, -4.046, 6.994, 1.226, 62, 0.028, 0.064, 0.048],
        [299, -4.017, 7.012, 1.34, 55, -0.018, 0.049, 0.075],
        [307, -3.988, 7.032, 1.423, 51, -0.043, 0.01, 0.068],
        [314, -3.957, 7.052, 1.353, 51, -0.036, 0.047, 0.055],
        [320, -3.943, 7.07, 1.19, 54, -0.043, 0.112, 0.038],
        [326, -3.99, 7.099, 0.91, 60, -0.024, 0.121, 0.017],
        [332, -4.074, 7.17, 0.79, 66, 0.06, 0.184, 0],
        [337, -4.03, 7.41, 0.81, 68, 0.11, 0.13, 0],
        [345, -3.94, 7.78, 0.946, 74, 0.08, 0.104, 0],
        [357, -3.70, 7.75, 0.97, 84, 0.04, 0.12, 0],
        [371, -3.56, 9.66, 0.94, 110, 0.06, 0.08, 0],
        [386, -3.4, 10.55, 0.946, 124, 0.05, 0.04, 0],
        [401, -3.31, 11.59, 0.91, 142, 0.134, 0.02, 0],
        [415, -3.19, 12.53, 0.94, 161, 0.098, 0.04, 0],
        [432, -3.02, 13.51, 0.92, 175, 0.122, 0.00, 0],
        [445, -2.86, 14.2, 0.90, 179, 0.085, 0.04, 0],
    ]
)
# Foot anchors at ankle projection. Start/end inclusive, heading, swing height on exit.
steps = {
    "R": [
        (134, 144, -2.84, 0.61, 71, 0.17),
        (158, 168, -0.84, 0.54, 90, 0.12),
        (183, 192, -1.37, 1.61, 168, 0.19),
        (209, 216, -2.31, 3.11, 185, 0.21),
        (234, 240, -2.93, 4.91, 144, 0.2),
        (262, 270, -3.93, 6.12, 80, 0.116),
        (282, 290, -4.194, 6.92, 66, 0),
        (326, 336, -4.126, 6.782, 50, 0.21),
        (350, 356, -3.57, 7.55, 51, 0.185),
        (376, 382, -3.67, 10.27, 127, 0.207),
        (403, 409, -3.44, 12.14, 155, 0.18),
        (431, 438, -3.18, 13.95, 176, 0.18),
        (458, 464, -2.87, 15.35, 179, 0),
    ],
    "L": [
        (145, 152, -1.94, 1.01, 73, 0.16),
        (170, 179, -1.56, 1.02, 145, 0.16),
        (196, 203, -2.39, 2.22, 185, 0.17),
        (222, 227, -3.04, 3.85, 170, 0.19),
        (248, 256, -3.62, 6.07, 116, 0.132),
        (274, 290, -4.067, 7.236, 75, 0),
        (335, 359, -3.83, 7.836, 89, 0.19),
        (363, 370, -3.49, 9.39, 108, 0.20),
        (390, 397, -3.21, 11.19, 126, 0.21),
        (417, 423, -3.06, 13.08, 165, 0.19),
        (445, 451, -2.66, 14.56, 180, 0),
    ],
}
# Shoe pitch positive = toes down. Heights measure the lowest part of the sole.
air = {
    "R": track(
        [
            [290, -4.194, 6.92, 0, 66, 26],
            [291, -4.19, 6.92, 0.038, 65, 27],
            [299, -4.165, 6.915, 0.241, 59, 29],
            [307, -4.087, 6.928, 0.366, 54, 30],
            [315, -4.02, 6.876, 0.282, 53, 25],
            [323, -4.10, 6.787, 0.097, 50, 12],
            [325, -4.126, 6.782, 0.036, 50, 6],
            [326, -4.126, 6.782, 0, 50, 3],
        ]
    ),
    "L": track(
        [
            [290, -4.067, 7.236, 0, 75, 24],
            [291, -4.063, 7.235, 0.04, 74, 26],
            [299, -3.961, 7.109, 0.242, 62, 29],
            [307, -3.835, 7.038, 0.37, 55, 23],
            [314, -3.668, 7.079, 0.315, 54, 10],
            [321, -3.478, 7.215, 0.278, 55, -12],
            [326, -3.343, 7.333, 0.222, 59, -14],
            [331, -3.585, 7.646, 0.115, 80, 1],
            [334, -3.826, 7.826, 0.042, 88, 5],
            [335, -3.83, 7.836, 0, 89, 2],
        ]
    ),
}


def ankle(s, t):
    a = air[s]
    if a.x[0] <= t <= a.x[-1]:
        x, y, h, yaw, p = at(a, t)
    else:
        for i, (start, end, x, y, yaw, lift) in enumerate(steps[s]):
            if t <= end:
                if t >= start or not i:
                    h = 0
                    p = 0 if 270 <= t <= 290 else max(0, t - end + 3) * 4
                else:
                    _, last, X, Y, A, M = steps[s][i - 1]
                    u = (t - last) / (start - last)
                    w = (1 - np.cos(np.pi * u)) / 2
                    x, y, yaw = np.array([X, Y, A]) * (1 - w) + np.array([x, y, yaw]) * w
                    h = M * np.sin(np.pi * u) ** 0.86
                    p = 12 * (1 - u) + 17 * np.sin(2 * np.pi * u)
                break
        if 286 < t < 290:
            p = (t - 286) * (6.5 if s == "R" else 6)
        if 326 < t < 330:
            p = 0
    F, L = direction(yaw)
    z = np.radians(p)
    # Rotation of a shoe with toe 19 cm ahead of ankle.
    return (
        np.array([x, y, h + 0.111 * np.cos(z) + (0.19 if p > 0 else -0.081) * np.sin(z)]),
        F * np.cos(z) - U * np.sin(z),
        L,
    )


# Ball coordinates in court metres, wrist roll in degrees, forward component of palm bias,
# roll in metres, and guide separation measured in the shot plane.
grip = track(
    [
        [263, -3.01, 6.29, 1.39, 118, 0.68, 0, 0],
        [267, -3.36, 6.388, 1.283, 116, 3.0, 0, 0],
        [271, -3.454, 6.559, 1.04, 110, 2.6, 0, 0],
        [277, -3.546, 6.683, 0.895, 102, 2.4, 0, 0],
        [280, -3.65, 6.716, 0.994, 82, 1.25, 0, 0],
        [284, -3.731, 6.574, 1.402, 52, 0.6, 0, 0],
        [287, -3.834, 6.585, 1.723, 34, 0.30, 0, 0],
        [290, -3.79, 6.728, 1.906, 26, 0.17, 0, 0],
        [292, -3.824, 6.742, 2.05, 27, 0.12, 0.008, 0],
        [295, -3.822, 6.686, 2.318, 35, 0.08, 0.022, 0],
        [296, -3.813, 6.666, 2.416, 44, 0.06, 0.031, 0.012],
        [297, -3.804, 6.656, 2.519, 54, 0.04, 0.043, 0.065],
        [298, -3.80, 6.596, 2.596, 64, 0.02, 0.067, 0.135],
    ]
)


def hands(t, H, S, s):
    sign = 1 if s == "L" else -1
    F, L = direction(30)
    if 267 <= t <= 298:
        x, y, z, a, l, r, d = at(grip, t)
        B = np.array([x, y, z])
        if s == "R":
            # Catch across the body, roll from behind to under the rising ball.
            b = unit(F + l * L)
            q = np.radians(a)
            N = b * np.sin(q) + U * np.cos(q)
            Y = U * np.sin(q) - b * np.cos(q)
            return B - N * 0.1394 - Y * (0.05 + r), N, Y
        u = np.clip((t - 267) / 12, 0, 1)
        N = unit(-L + (0.6 - 0.53 * u) * F)
        Y = unit(U + (0.25 + 0.5 * (1 - u)) * np.cross(U, N))
        return B - N * (0.1394 + d * 0.47) - Y * 0.05 - U * d * 0.76 - F * d * 0.65, N, Y
    if t < 267:
        # Counter swing while running. Ease into the incoming pass.
        fw, lf = direction(at(core, t)[3])
        phase = np.cos((t - 146) * np.pi / 13) * (-sign)
        w = S + fw * (0.173 + 0.24 * phase) + sign * lf * 0.09 - U * (0.354 - 0.139 * phase)
        a = np.clip((t - 255) / 12, 0, 1)
        a = a * a * (3 - 2 * a)
        wr, nr, yr = hands(267, H, S, s)
        return (
            w * (1 - a) + a * (wr + (267 - t) * np.array([0.015, -0.028, 0])),
            unit(-sign * lf * (1 - a) + nr * a),
            unit((fw - 0.4 * U) * (1 - a) + yr * a),
        )
    # Release and recovery. Wrist relative to shoulder, in shot coordinates.
    q = at(relax[s], t)
    x, y, z, a, b = q
    w = S + F * x + L * y + U * z
    a, b = np.radians([a, b])
    N = (F * np.sin(a) + U * np.cos(a)) * np.cos(b) - sign * L * np.sin(b)
    Y = U * np.sin(a) - F * np.cos(a)
    if t >= 330:
        fw, lf = direction(at(core, t)[3])
        phase = np.cos((t - 338) * np.pi / 13) * (-sign)
        g = np.clip((t - 330) / 21, 0, 1)
        g = g * g * (3 - 2 * g)
        w = w * (1 - g) + g * (
            S + fw * (0.128 + 0.228 * phase) + sign * lf * 0.119 - U * (0.437 - 0.093 * phase)
        )
        N = unit(N * (1 - g) - sign * lf * g)
        Y = unit(Y * (1 - g) + (fw - 0.83 * U) * g)
    return w, N, Y


relax = {
    "R": track(
        [
            [298, 0.277, 0.135, 0.469, 65, 2],
            [300, 0.306, 0.135, 0.467, 111, 1],
            [303, 0.303, 0.143, 0.476, 167, 2],
            [307, 0.292, 0.146, 0.474, 201, 4],
            [312, 0.32, 0.13, 0.428, 201, 6],
            [316, 0.32, 0.101, 0.322, 170, 18],
            [321, 0.337, 0.047, 0.21, 146, 32],
            [326, 0.298, 0.012, 0.087, 124, 41],
            [329, 0.242, -0.13, -0.037, 123, 57],
            [332, 0.157, -0.262, -0.383, 142, 67],
            [340, 0.142, -0.16, -0.459, 170, 74],
        ]
    ),
    "L": track(
        [
            [298, 0.333, 0.005, 0.425, 96, 84],
            [303, 0.353, 0.013, 0.425, 98, 88],
            [307, 0.374, 0.045, 0.371, 108, 90],
            [311, 0.402, 0.02, 0.245, 120, 90],
            [316, 0.38, -0.065, 0.074, 115, 91],
            [321, 0.34, -0.006, -0.039, 101, 88],
            [326, 0.224, -0.111, -0.083, 88, 82],
            [332, 0.205, -0.046, -0.179, 123, 64],
            [340, 0.146, 0.11, -0.397, 147, 77],
        ]
    ),
}


def solve(t, c=None):
    if c is None:
        c = np.zeros(31)
    # corrections: pelvis, lean, both airborne shoes, arm poles, free wrists, ball, shoulders and knees

    x, y, z, yaw, pitch, lean, shrug = at(core, t)
    F, L = direction(yaw)
    tf, tl = direction(30)
    H = np.array([x, y, z]) + c[:3]
    pitch += c[3]
    lean += c[4]
    shoes = {s: ankle(s, t) for s in "RL"}
    for i, s in enumerate("RL"):
        A, u, l = shoes[s]
        shoes[s] = (A + c[5 + 3 * i : 8 + 3 * i], u, l)
    for s, side in zip("RL", [-1, 1]):
        A = shoes[s][0]
        r = H + 0.093 * L * side - A
        H[2] = min(H[2], A[2] + np.sqrt(max(0.01, 0.904**2 - r[0] ** 2 - r[1] ** 2)))
    axis = unit(F * pitch + L * lean + U * np.sqrt(0.596**2 - pitch**2 - lean**2))
    left = unit(L - axis * (axis @ L))
    front = np.cross(axis, left) * -1
    neck = H + 0.596 * axis
    aim = unit(np.r_[-neck[:2], 0])
    weight = np.interp(
        t, [145, 186, 232, 258, 267, 332, 372, 390, 427], [0.62, 0.4, 0.2, 0.5, 1, 1, 0.9, 0.63, 0]
    )
    look = unit(F * (1 - weight) + aim * weight)
    head = neck + 0.166 * U + 0.039 * look
    m = dict(Hip=H, Neck=neck, Head=head, axis=axis, left=left, look=look)
    for s, side in zip("RL", [-1, 1]):
        i = int(s == "L")
        hip = H + 0.093 * L * side
        A, shoe, l = shoes[s]
        k, A = ik(hip, A, shoe + (0.16 * side + c[29 + i]) * l, 0.445, 0.46)
        S = H + axis * (0.547 + shrug) + left * 0.175 * side + front * (shrug * 0.83 + c[26 + i]) + c[28] * axis
        W, N, Y = hands(t, H, S, s)
        W += c[23:26] if 267 <= t <= 298 else c[17 + 3 * i : 20 + 3 * i]
        g = np.interp(t, [250, 276, 287, 294, 301, 315, 327, 340], [0, 0, 0.1, 0.5, 1, 1, 0.16, 0])
        pole = side * left * (0.42 + g * 0.4) - front * (0.52 + 0.14 * g) - U * (1 - 0.36 * g)
        if 278 < t < 308 and s == "R":
            pole += -tl * 0.37 * np.sin((t - 278) * np.pi / 30)
        pole += c[11 + 3 * i : 14 + 3 * i]
        E, W = ik(S, W, pole, 0.31, 0.275)
        for n, v in zip(
            ["Hip", "Knee", "Ankle", "Shoulder", "Elbow", "Wrist", "Normal", "Finger", "Shoe", "Left"],
            [hip, k, A, S, E, W, N, unit(Y - N * (N @ Y)), shoe, l],
        ):
            m[s + n] = v
    return m


def angles(p):
    def ang(a, b):
        return np.degrees(np.arccos(np.clip(unit(a) @ unit(b), -1, 1)))

    z = p["Neck"] - p["Hip"]
    out = [ang(z, U)]
    for s in "RL":
        h, k, a, w, e, b = [p[s + x] for x in ["Hip", "Knee", "Ankle", "Wrist", "Elbow", "Shoulder"]]
        out.extend([ang(h - k, a - k), ang(z, k - h), ang(w - e, b - e), ang(-z, e - b)])
    return np.array(out)


def fit():
    rows = [[255] + [0] * 31]
    for i, t in enumerate(events.values()):
        target = pose(i)
        real = angles(target)
        w = np.array(
            [0.052, 0.046, 0.05, 0.045, 0.045]
            + [0.075] * 6
            + [0.46] * 6
            + [0.095] * 6
            + [0.042] * 3
            + [0.045] * 3
            + [0.46] * 2
        )
        if t < 299:
            w[17:23] = 0
        else:
            w[23:26] = 0
        if t in [267, 277, 326, 332]:
            if t == 277:
                w[8:11] = 0
            else:
                w[5:8] = 0
        if t in [290, 291]:
            w[5:11] = 0
        if t == 299:
            w[17:23] = 0.036
        if t == 277:
            w[23:26] = 0.08

        def loss(x):
            p = solve(t, x * w)
            res = (angles(p) - real) / 2.5
            dist = np.hstack([(p[k] - target[k]) / (0.066 if k == "Head" else 0.12) for k in target])
            extra = []
            if t in [290, 291]:
                F, L = direction(30)
                D = at(grip, t)[:3] + x[23:26] * w[23:26] - p["Head"]
                extra = [(D @ L + 0.018) / 0.012, (D @ F - 0.24) / 0.016, (D[2] - 0.10) / 0.018]
            if t == 299:
                extra = [(p["Head"][1] - 7.04) / 0.016]
            return np.r_[res, dist, x, extra]

        q = least_squares(loss, np.zeros(len(w)), max_nfev=55, ftol=1e-5)
        c = q.x * w
        rows.append([t, *c])
        print(t, "angle delta", (angles(solve(t, c)) - real).round(1), "offsets", c.round(3))
    rows.append([345] + [0] * 31)
    # Zero contact corrections at the plant. Avoid carrying free hand offsets through the catch.
    interp = track(rows)
    poses = {}
    for t in range(145, 445):
        c = at(interp, t)
        for j, s in enumerate("RL"):
            if t < 290:
                a, b, d = (270, 277, 282) if j == 0 else (256, 267, 274)
                c[5 + 3 * j : 8 + 3 * j] = at(interp, b)[5 + 3 * j : 8 + 3 * j] * np.interp(
                    t, [a, b, d], [0, 1, 0]
                )
            if t >= 326 and j == 0:
                c[5:8] = 0
            if t >= 332 and j == 1:
                c[8:11] *= np.clip((335 - t) / 3, 0, 1)
        if 290 <= t <= 298:
            c[23:26] *= np.interp(t, [291, 296], [1, 0])
        if t < 299:
            c[17:23] = 0
        poses[t] = solve(t, c)
    return poses


def sample():
    p = fit()
    # Filter isolated pole rotations and runner height changes, then recover fixed limb lengths.
    for k in [
        "Hip",
        "RShoulder",
        "RElbow",
        "RWrist",
        "LShoulder",
        "LElbow",
        "LWrist",
        "RNormal",
        "RFinger",
        "LNormal",
        "LFinger",
        "Neck",
        "Head",
        "RKnee",
        "LKnee",
    ]:
        v = np.array([a[k] for a in p.values()])
        vf = gaussian_filter1d(v, 1.45, axis=0)
        for j, t in enumerate(p):
            r = np.interp(
                t,
                [260, 266, 291, 295, 300, 304, 318, 326, 332, 341],
                [1, 0.12, 0.15, 0.43, 0.44, 0.8, 1, 0.18, 0.18, 1],
            )
            p[t][k] = v[j] * (1 - r) + vf[j] * r
    for t, a in p.items():
        for s, side in zip("RL", [-1, 1]):
            a[s + "Hip"] = a["Hip"] + side * 0.093 * direction(at(core, t)[3])[1]
            for A, B, C, l, m in [
                ("Hip", "Knee", "Ankle", 0.445, 0.46),
                ("Shoulder", "Elbow", "Wrist", 0.31, 0.275),
            ]:
                start = a[s + A]
                a[s + B], a[s + C] = ik(start, a[s + C], a[s + B] - start, l, m)
            N = unit(a[s + "Normal"])
            Y = a[s + "Finger"]
            a[s + "Normal"] = N
            a[s + "Finger"] = unit(Y - N * (N @ Y))
    # The camera pans away. End the off-screen action with weight back on both feet.
    for f in range(353, 445):
        p[f] = p[352]
    return polish(p)


def polish(p):
    # Small, locally supported smoothing windows. Preserve length and event anchors while
    # choosing an elbow swivel through the near-singular part of the reach.
    from scipy.sparse import lil_matrix

    for lo, hi, s, limb in [
        (267, 283, "L", "leg"),
        (239, 258, "L", "leg"),
        (339, 357, "R", "leg"),
        (281, 303, "L", "arm"),
        (317, 343, "R", "arm"),
    ]:
        arm = limb == "arm"
        names = [s + n for n in (["Shoulder", "Elbow", "Wrist"] if arm else ["Hip", "Knee", "Ankle"])]
        base = np.array([[p[t][k] for k in names] for t in range(lo, hi + 1)])
        n = len(base)
        a, b = (0.31, 0.275) if arm else (0.445, 0.46)
        w = np.full((n, 3, 1), 0.06)
        w[:, 0] = 0.001
        w[:, 2] = 0.045 if arm else 0.0004
        if hi == 303:
            w[:, 2] = 0.002
        for f in events.values():
            if lo <= f <= hi:
                w[f - lo, 1:] = np.minimum(w[f - lo, 1:], 0.002)
        w[:2] = w[-2:] = 0.0005

        def loss(X):
            x = X.reshape(n, 3, 3)
            d = np.diff(x, axis=1)
            return np.r_[
                ((x - base) / w).ravel(),
                ((norm(d, axis=2) - [a, b]) / 0.00045).ravel(),
                (np.diff(x, n=2, axis=0)[:, 1:] / 0.006).ravel(),
            ]

        mask = lil_matrix((len(loss(base)), 9 * n), dtype=int)
        for i in range(n):
            mask[i * 9 : i * 9 + 9, i * 9 : i * 9 + 9] = 1
            mask[9 * n + i * 2 : 9 * n + i * 2 + 2, i * 9 : i * 9 + 9] = 1
            if i < n - 2:
                mask[11 * n + i * 6 : 11 * n + i * 6 + 6, i * 9 : i * 9 + 27] = 1
        opt = least_squares(loss, base.ravel(), jac_sparsity=mask.tocsr(), max_nfev=45, ftol=1e-5)
        for i, x in enumerate(opt.x.reshape(n, 3, 3)):
            for key, v in zip(names, x):
                p[lo + i][key] = v
    # Delay the palm crossing during the follow-through. Rotate the whole
    # chain about the shoulder to preserve its elbow bend and bone lengths.
    from scipy.spatial.transform import Rotation

    for f, degrees in enumerate([2, 5, 9, 13, 16, 18, 8, 3, 1], 326):
        row = p[f]
        pivot = row["RShoulder"]
        axis = unit(np.cross(row["RWrist"] - pivot, U))
        rot = Rotation.from_rotvec(axis * np.radians(degrees))
        for k in ["RElbow", "RWrist"]:
            row[k] = pivot + rot.apply(row[k] - pivot)
    return p


if __name__ == "__main__":
    p = sample()
    for i, t in enumerate(events.values()):
        print("fit", t, (angles(p[t]) - angles(pose(i))).round(1))
    for t in range(267, 301):
        a = p[t]
        B = a["RWrist"] + a["RNormal"] * 0.1394 + a["RFinger"] * (0.05 + at(grip, t)[5])
        print(
            t,
            B.round(3),
            "guide cm",
            round((norm(B - a["LWrist"] - 0.02 * a["LNormal"] - 0.05 * a["LFinger"]) - 0.1194) * 100, 2),
            "head",
            np.round(B - a["Head"], 2),
        )
    dest = Path(sys.argv[1])
    json.dump(
        {"fps": 60, "frames": {t: {k: v.tolist() for k, v in row.items()} for t, row in p.items()}},
        open(dest, "w"),
    )
