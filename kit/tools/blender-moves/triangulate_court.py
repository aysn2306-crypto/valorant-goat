"""triangulate_court.py: 3D joints (and ball) from 2+ video angles of the SAME rep, cameras calibrated from the court.

Why: one camera can't see depth, so MediaPipe's z is a guess and the ball drifts beside the head. Two or more angles
of the same shot, each calibrated from court lines (the court is a known-size ruler), give real 3D by triangulation.

Pip: opencv-python-headless numpy  (both Apache-2.0/BSD). Runs anywhere, no GPU, no Blender.

INPUT  shot.json
{
  "fps": 30,                                    # master timeline fps
  "events": ["pickup", "feet_off", "set", "release", "land"],
  "cameras": {
    "broadcast": {
      "size": [1920, 1080],
      "court_px": {"lane_base_L": [812, 640], "lane_base_R": [1104, 642], "lane_ft_L": [700, 820],
                   "lane_ft_R": [1230, 826], "rim": [960, 300], "ft_centre": [965, 823]},   # >= 6 points, click them
      "event_frames": {"pickup": 112, "feet_off": 115, "set": 118, "release": 123, "land": 136},
      "joints_2d": "broadcast_pose.json"        # {frame: {joint: [u, v, conf]}} from MediaPipe/RTMPose, + "ball"
    },
    "baseline_replay": { ... same keys ... }
  }
}
Court points (metres) are in COURT below: origin on the floor under the rim centre, +y toward half court, +z up.
Click only points you can see clearly; points off the floor (rim) make the calibration much stronger.

OUTPUT  shot_3d.json  {"fps":..., "frames": {master_frame: {joint: [x, y, z, reproj_px]}}, "cameras": {...}}
        Blender: z up already; put the rig's feet on the floor at the player's spot (or use the numbers as IK targets).
"""
import json, sys, math
import numpy as np
import cv2

FT = 0.3048
# NBA court, from the NBA rule book (Rule 1): lane 16 ft wide, FT line 15 ft from the backboard face, backboard 4 ft in
# from the baseline, rim 10 ft high, 18 in ring; 3-pt line 22 ft in the corners, 23 ft 9 in at the top.
# CHECK these against the current rule book before trusting a calibration (verify step in SKILL.md).
BB = 4 * FT                         # baseline -> backboard face (NBA rule 1)
RIM_Y = (4 + 0.5 + 0.75) * FT       # baseline -> rim centre: backboard 4 ft + 6 in gap + 9 in ring radius = 5 ft 3 in
def _c(xft, y_from_baseline_ft, zft=0.0):
    return [xft * FT, y_from_baseline_ft * FT - RIM_Y, zft * FT]

COURT = {
    "rim": [0.0, 0.0, 10 * FT],
    "lane_base_L": _c(-8, 0), "lane_base_R": _c(8, 0),
    "lane_ft_L": _c(-8, 19), "lane_ft_R": _c(8, 19), "ft_centre": _c(0, 19),
    "ft_circle_top": _c(0, 25),
    "corner3_base_L": _c(-22, 0), "corner3_base_R": _c(22, 0),
    "corner3_break_L": _c(-22, 14), "corner3_break_R": _c(22, 14),
    "arc_top": [0.0, 23.75 * FT, 0.0],          # 23 ft 9 in from the rim centre
    "baseline_centre": _c(0, 0),
    "backboard_bottom_centre": [0.0, -(RIM_Y - BB), 9.5 * FT],   # check on your arena; drop if unsure
}


def calibrate(cam):
    """Focal length + pose from clicked court points. Principal point fixed at the image centre, no distortion
    (broadcast lenses are close enough; add k1 if your reprojection error stays > 3 px)."""
    w, h = cam["size"]
    names = [n for n in cam["court_px"] if n in COURT]
    if len(names) < 6:
        raise ValueError(f"need >= 6 known court points, got {names}")
    obj = np.array([COURT[n] for n in names], np.float32)
    img = np.array([cam["court_px"][n] for n in names], np.float32)
    best = None
    for f in np.geomspace(0.5 * w, 8 * w, 40):       # sweep focal, keep the best fit (zoomed broadcast lenses vary)
        K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]], np.float64)
        ok, rvec, tvec = cv2.solvePnP(obj, img, K, None, flags=cv2.SOLVEPNP_SQPNP)  # SQPnP: fine with mostly-flat points
        if ok:
            rvec, tvec = cv2.solvePnPRefineLM(obj, img, K, None, rvec, tvec)
        if not ok:
            continue
        proj, _ = cv2.projectPoints(obj, rvec, tvec, K, None)
        err = float(np.sqrt(np.mean(np.sum((proj.reshape(-1, 2) - img) ** 2, 1))))
        if best is None or err < best[0]:
            best = (err, K, rvec, tvec)
    err, K, rvec, tvec = best
    # finer focal sweep around the best (cv2.calibrateCamera re-initialises the pose with DLT and can jump to a
    # wrong mirror pose on mostly-flat court points: seen in the 15 Dec synthetic test, so it is not used)
    f0 = K[0, 0]
    for f in np.linspace(0.85 * f0, 1.15 * f0, 61):
        K1 = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]], np.float64)
        ok, rv, tv = cv2.solvePnP(obj, img, K1, None, flags=cv2.SOLVEPNP_SQPNP)
        if not ok:
            continue
        rv, tv = cv2.solvePnPRefineLM(obj, img, K1, None, rv, tv)
        proj, _ = cv2.projectPoints(obj, rv, tv, K1, None)
        e = float(np.sqrt(np.mean(np.sum((proj.reshape(-1, 2) - img) ** 2, 1))))
        if e < err:
            err, K, rvec, tvec = e, K1, rv, tv
    R, _ = cv2.Rodrigues(rvec)
    P = K @ np.hstack([R, tvec.reshape(3, 1)])
    centre = (-R.T @ tvec.reshape(3, 1)).ravel()
    return dict(P=P, K=K, R=R, t=tvec.ravel(), err_px=err, focal_px=float(K[0, 0]), cam_pos=centre.tolist())


def warp(events, cam_frames, master_frames):
    """Piecewise-linear map from master time to this camera's frame, through the shared event marks
    (pickup, feet off, set, release, land). Replays are often slowed: this lines them up without guessing speed."""
    xs = [master_frames[e] for e in events if e in cam_frames]
    ys = [cam_frames[e] for e in events if e in cam_frames]
    return lambda m: float(np.interp(m, xs, ys, left=ys[0] + (m - xs[0]) * (ys[1] - ys[0]) / (xs[1] - xs[0]),
                                     right=ys[-1] + (m - xs[-1]) * (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])))


def sample(track, f):
    """2D point at fractional frame f (linear between the two nearest frames)."""
    f0, f1 = int(math.floor(f)), int(math.floor(f)) + 1
    a, b = track.get(str(f0)), track.get(str(f1))
    if a is None and b is None:
        return None
    if a is None or b is None:
        return np.array(a or b, float)
    t = f - f0
    return (1 - t) * np.array(a, float) + t * np.array(b, float)


def triangulate(Ps, uvs, ws):
    """Weighted DLT: each view adds 2 rows scaled by its confidence."""
    A = []
    for P, (u, v), w in zip(Ps, uvs, ws):
        A.append(w * (u * P[2] - P[0]))
        A.append(w * (v * P[2] - P[1]))
    _, _, Vt = np.linalg.svd(np.array(A))
    X = Vt[-1]
    X = X[:3] / X[3]
    err = np.mean([np.linalg.norm((P @ np.append(X, 1))[:2] / (P @ np.append(X, 1))[2] - np.array(uv))
                   for P, uv in zip(Ps, uvs)])
    return X, float(err)


def write_pose2sim_calib(spec_path, out_toml):
    """Court-line calibration of every angle -> a Pose2Sim/anipose-style Calib.toml, so Pose2Sim can do the rest
    (RTMPose, auto sync, person association, triangulation with camera exclusion, filtering) on broadcast angles that
    have no checkerboard. Put it in <project>/calibration/ and skip Pose2Sim.calibration()."""
    spec = json.load(open(spec_path))
    lines = []
    for name, cam in spec["cameras"].items():
        c = calibrate(cam)
        rvec, _ = cv2.Rodrigues(c["R"])
        K = c["K"]
        lines += [f"[{name}]", f'name = "{name}"', f"size = [ {float(cam['size'][0])}, {float(cam['size'][1])}]",
                  "matrix = [ [ %r, 0.0, %r], [ 0.0, %r, %r], [ 0.0, 0.0, 1.0]]" % tuple(float(x) for x in (K[0, 0], K[0, 2], K[1, 1], K[1, 2])),
                  "distortions = [ 0.0, 0.0, 0.0, 0.0]",
                  "rotation = [ %r, %r, %r]" % tuple(float(x) for x in rvec.ravel()),
                  "translation = [ %r, %r, %r]" % tuple(float(x) for x in c["t"]),
                  "fisheye = false", ""]
    lines += ["[metadata]", "adjusted = false", "error = 0.0", ""]
    open(out_toml, "w").write("\n".join(lines))
    return out_toml


def run(spec_path, out_path, min_conf=0.3):
    spec = json.load(open(spec_path))
    cams = {}
    for name, cam in spec["cameras"].items():
        c = calibrate(cam)
        print(f"[cal] {name}: reprojection {c['err_px']:.2f} px, focal {c['focal_px']:.0f} px, camera at "
              f"{np.round(c['cam_pos'], 2).tolist()} m" + ("   <-- re-click points" if c["err_px"] > 3 else ""))
        pose = cam["joints_2d"] if isinstance(cam["joints_2d"], dict) else json.load(open(cam["joints_2d"]))
        cams[name] = dict(cal=c, pose=pose, ev=cam["event_frames"])
    events = spec["events"]
    ref = next(iter(cams.values()))["ev"]                 # master timeline = first camera's event spacing
    fps = spec.get("fps", 30)
    m0, m1 = ref[events[0]] - 15, ref[events[-1]] + 15
    master = {e: ref[e] for e in events}
    warps = {n: warp(events, c["ev"], master) for n, c in cams.items()}
    joints = sorted({j for c in cams.values() for fr in c["pose"].values() for j in fr})
    out = {"fps": fps, "frames": {}, "cameras": {n: {k: (v.tolist() if hasattr(v, "tolist") else v)
           for k, v in c["cal"].items() if k in ("err_px", "focal_px", "cam_pos")} for n, c in cams.items()}}
    for m in range(m0, m1 + 1):
        row = {}
        for j in joints:
            Ps, uvs, ws = [], [], []
            for n, c in cams.items():
                fcam = warps[n](m)
                tr = {k: v[j] for k, v in c["pose"].items() if j in v}
                p = sample(tr, fcam)
                if p is None or (len(p) > 2 and p[2] < min_conf):
                    continue
                Ps.append(c["cal"]["P"]); uvs.append(p[:2]); ws.append(p[2] if len(p) > 2 else 1.0)
            if len(Ps) >= 2:
                X, e = triangulate(Ps, uvs, ws)
                row[j] = [round(float(x), 4) for x in X] + [round(e, 2)]
        out["frames"][m - m0] = row
    json.dump(out, open(out_path, "w"), indent=0)
    errs = [v[3] for r in out["frames"].values() for v in r.values()]
    print(f"[tri] {len(out['frames'])} frames, {len(joints)} joints, median reprojection "
          f"{np.median(errs) if errs else float('nan'):.2f} px -> {out_path}")
    return out


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "shot_3d.json")
