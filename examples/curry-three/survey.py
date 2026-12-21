"""Court marks on the 1280 by 720 review proxies. Source pixels are 1.5x."""

import json
from pathlib import Path

import cv2 as cv
import numpy as np
import triangulate_court as tc

tc.COURT.update(
    far=[7.62, -1.6002, 0],
    ft1=[1.8288, 4.191, 0],
    ft2=[-1.8288, 4.191, 0],
    board1=[0.9144, -0.381, 3.9624],
    board2=[-0.9144, -0.381, 3.9624],
    near=[-7.62, -1.6002, 0],
)
for k in ["corner3_break_L", "corner3_break_R"]:
    tc.COURT[k][1] = (7.239**2 - 6.7056**2) ** 0.5
raw = {
    "A1": dict(
        rim=[1001, 144],
        lane_base_L=[1196, 445],
        lane_base_R=[1056, 330],
        lane_ft_L=[695, 487],
        lane_ft_R=[606, 365],
        far=[928, 226],
        corner3_base_R=[946, 244],
        ft2=[684, 470],
        ft1=[617, 378],
    ),
    "A4": dict(
        rim=[638, 182],
        lane_base_L=[798, 370],
        lane_base_R=[480, 369],
        lane_ft_L=[836, 469],
        lane_ft_R=[438, 467],
        corner3_base_L=[1087, 373],
        corner3_base_R=[192, 369],
        far=[125, 368],
        near=[1155, 374],
        corner3_break_L=[1169, 443],
        corner3_break_R=[108, 438],
        arc_top=[636, 541],
        board1=[574, 114],
        board2=[701, 115],
    ),
}


def spec(n):
    return dict(size=[1920, 1080], court_px={k: (np.array(v) * 1.5).tolist() for k, v in raw[n].items()})


def project(P, X):
    a = P @ np.r_[X, 1]
    return a[:2] / a[2]


def floor(P, uv, z=0):
    M = P[:, [0, 1, 3]].copy()
    M[:, 2] += P[:, 2] * z
    p = np.linalg.solve(M, np.r_[uv, 1])
    return p[:2] / p[2]


if __name__ == "__main__":
    for n in raw:
        c = tc.calibrate(spec(n))
        P = c["P"]
        print(n, c["err_px"], c["cam_pos"], c["focal_px"])
        for k, uv in raw[n].items():
            print(k, np.round(project(P, tc.COURT[k]) / 1.5 - uv, 1))
        print(floor(P, np.array([465, 561] if n == "A1" else [1030, 542]) * 1.5))


def stabilize(n, path, out):
    anchor, lo, hi = (290, 145, 385) if n == "A1" else (157, 112, 206)
    v = cv.VideoCapture(str(path))
    v.set(1, lo)
    frames = {}
    for f in range(lo, hi + 1):
        x = v.read()[1]
        frames[f] = cv.cvtColor(cv.resize(x, (960, 540)), cv.COLOR_BGR2GRAY)
    hom = {anchor: np.eye(3)}
    for d, stop in ((-1, lo), (1, hi)):
        a = anchor
        for f in range(anchor + d, stop + d, d):
            x, y = frames[a], frames[f]
            if np.mean(y) > 155:
                hom[f] = hom[f - d]
                continue
            mask = np.full_like(x, 255)
            if n == "A1":
                mask[180:450, 100:880] = 0
                mask[385:, 560:] = 0
            else:
                mask[150:420, 100:880] = 0
            p = cv.goodFeaturesToTrack(x, 750, 0.006, 7, mask=mask)
            q, ok, e = cv.calcOpticalFlowPyrLK(x, y, p, None, winSize=(23, 23), maxLevel=3)
            k = (ok[:, 0] > 0) & (e[:, 0] < 22)
            H, inl = cv.findHomography(p[k], q[k], cv.RANSAC, 1.35)
            S = np.diag([2, 2, 1])
            hom[f] = S @ H @ np.linalg.inv(S) @ hom[a]
            if abs(f - a) >= 6:
                a = f
    np.savez(out / (n + ".npz"), **{str(f): h for f, h in hom.items()})


def matrix(n):
    return tc.calibrate(spec(n))["P"]


def export(folder, out):
    out.mkdir(exist_ok=True, parents=True)
    with open(out / "court.json", "w") as h:
        json.dump({"cameras": {n: spec(n) for n in raw}}, h)
    tc.write_pose2sim_calib(out / "court.json", out / "Calib.toml")
    for n in raw:
        stabilize(n, next(folder.glob(n + "*.mp4")), out)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        export(Path(sys.argv[1]), Path(sys.argv[2]))
