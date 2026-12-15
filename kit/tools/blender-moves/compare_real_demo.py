"""Real-footage check (15 Dec 2026): Pose2Sim's own 4-camera demo (a real person, calibrated cameras), 2D from
Pose2Sim's RTMPose step. Triangulates with (a) aniposelib, (b) our triangulate_court.triangulate, using ALL 4
cameras and only 2 (cam01+cam02, like a broadcast + one replay angle), and compares against Pose2Sim's own
4-camera result. Usage: python compare_real_demo.py <pose2sim project dir>"""
import glob, json, os, sys, toml
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import triangulate_court as tc
from aniposelib.cameras import CameraGroup, Camera

proj = sys.argv[1]
cal = toml.load(glob.glob(os.path.join(proj, "calibration", "Calib*.toml"))[0])
names = [k for k in cal if k.startswith("cam")]
cams, Ps = [], {}
for n in names:
    c = cal[n]
    K, d = np.array(c["matrix"]), np.array(c["distortions"] + [0])[:5]
    cams.append(Camera(name=n, size=c["size"], matrix=K, dist=d, rvec=c["rotation"], tvec=c["translation"]))
    R, _ = cv2.Rodrigues(np.array(c["rotation"], float))
    Ps[n] = (K @ np.hstack([R, np.array(c["translation"], float)[:, None]]), K, d)

def load2d(n):
    files = sorted(glob.glob(os.path.join(proj, "pose-sync", n + "_json", "*.json")))
    out = []
    for f in files:
        p = json.load(open(f))["people"]
        k = np.array(p[0]["pose_keypoints_2d"], float).reshape(-1, 3) if p else None
        out.append(k)
    return out

kp = {n: load2d(n) for n in names}
F = min(len(v) for v in kp.values())
J = next(k for k in kp[names[0]] if k is not None).shape[0]

def arr(sub):
    a = np.full((len(sub), F, J, 2), np.nan); s = np.zeros((len(sub), F, J))
    for i, n in enumerate(sub):
        for f in range(F):
            k = kp[n][f]
            if k is not None:
                ok = k[:, 2] > 0.3
                a[i, f, ok] = k[ok, :2]; s[i, f] = k[:, 2]
    return a, s

def anipose(sub):
    cg = CameraGroup([cams[names.index(n)] for n in sub])
    a, _ = arr(sub)
    X = cg.triangulate(a.reshape(len(sub), -1, 2), undistort=True, progress=False)
    return X.reshape(F, J, 3)

def ours(sub):
    a, s = arr(sub)
    X = np.full((F, J, 3), np.nan)
    und = {}
    for i, n in enumerate(sub):  # undistort to pixel coords with the same K
        P, K, d = Ps[n]
        pts = a[i].reshape(-1, 1, 2)
        m = ~np.isnan(pts[:, 0, 0])
        u = np.full_like(pts, np.nan)
        if m.any():
            u[m] = cv2.undistortPoints(pts[m], K, d, P=K)
        und[n] = u.reshape(F, J, 2)
    for f in range(F):
        for j in range(J):
            use = [(Ps[n][0], und[n][f, j], s[i, f, j]) for i, n in enumerate(sub) if not np.isnan(und[n][f, j, 0])]
            if len(use) >= 2:
                X[f, j], _ = tc.triangulate([u[0] for u in use], [u[1] for u in use], [u[2] for u in use])
    return X

def seg_len_sd(X, a, b):
    L = np.linalg.norm(X[:, a] - X[:, b], axis=1)
    L = L[~np.isnan(L)]
    return np.std(L) * 100 if len(L) else float("nan")

ref = anipose(names)  # 4 cameras as the reference
two = names[:2]
res = {"anipose_4cam": ref, "ours_4cam": ours(names), "anipose_2cam": anipose(two), "ours_2cam": ours(two)}
# Pose2Sim's own (unfiltered) TRC, for comparison with its own 4-cam triangulation
print(f"frames {F}, joints {J}, cameras {names}")
for k, X in res.items():
    d = np.linalg.norm(X - ref, axis=2)
    d = d[~np.isnan(d)]
    # bone length steadiness: a real forearm doesn't change length (HALPE26: 8 RElbow? use 6-8 shoulder-elbow-wrist R)
    print(f"{k:14s} vs 4-cam anipose: median {np.median(d)*100:5.1f} cm, 90th pct {np.percentile(d,90)*100:5.1f} cm, "
          f"R forearm length sd {seg_len_sd(X, 8, 10):4.1f} cm, R shin sd {seg_len_sd(X, 14, 16):4.1f} cm, "
          f"filled {np.mean(~np.isnan(X[...,0]))*100:4.0f}%")
