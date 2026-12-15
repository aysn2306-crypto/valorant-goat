"""Synthetic test for triangulate_court.py: two fake broadcast cameras (one slowed replay), 1 px click noise and
2 px pose noise. Passes if the 3D error is a few cm (prints it)."""
import json, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import triangulate_court as tc
rng = np.random.default_rng(1)

def cam(pos, look, f, w=1920, h=1080):
    z = np.array(look, float) - pos; z /= np.linalg.norm(z)
    x = np.cross(z, [0, 0, 1]); x /= np.linalg.norm(x); y = np.cross(z, x)
    R = np.vstack([x, y, z]); t = -R @ pos
    K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]])
    return K @ np.hstack([R, t[:, None]])

def proj(P, X):
    p = P @ np.append(X, 1); return p[:2] / p[2]

cams = {"broadcast": (cam(np.array([0.0, 14.0, 6.0]), [0, 4, 1.5], 2600), 1.0, 0),
        "replay_side": (cam(np.array([-11.0, 5.0, 3.0]), [0, 4.5, 1.5], 2200), 2.0, 40)}   # replay at half speed
# fake shooter: joints moving up through a jump at the elbow, 4.5 m from the rim
truth = {}
for f in range(0, 41):
    z = 0.25 * np.sin(np.pi * min(max((f - 10) / 20, 0), 1))
    truth[f] = {"wrist_r": np.array([0.25, 4.6, 1.9 + z + 0.02 * f]), "head": np.array([0.0, 4.75, 1.85 + z]),
                "ankle_l": np.array([-0.15, 4.8, 0.08 + z]), "ball": np.array([0.2, 4.55, 2.05 + z + 0.02 * f])}
ev_master = {"pickup": 5, "feet_off": 10, "set": 16, "release": 20, "land": 30}
spec = {"fps": 30, "events": list(ev_master), "cameras": {}}
for name, (P, slow, off) in cams.items():
    court = {n: (proj(P, np.array(X)) + rng.normal(0, 1, 2)).tolist() for n, X in tc.COURT.items()
             if n in ("rim", "lane_base_L", "lane_base_R", "lane_ft_L", "lane_ft_R", "ft_centre", "ft_circle_top",
                      "corner3_break_L", "corner3_break_R")}
    pose = {}
    for f, J in truth.items():
        for k in range(int(slow)):                       # slowed replay has more frames per master frame
            cf = off + int(f * slow) + k
            fm = f + k / slow
            Jf = {j: truth[min(40, int(fm))][j] * (1 - (fm % 1)) + truth[min(40, int(fm) + 1)][j] * (fm % 1) for j in J}
            pose[str(cf)] = {j: (proj(P, X) + rng.normal(0, 2, 2)).tolist() + [0.9] for j, X in Jf.items()}
    spec["cameras"][name] = {"size": [1920, 1080], "court_px": court, "joints_2d": pose,
                             "event_frames": {e: off + int(v * slow) for e, v in ev_master.items()}}
json.dump(spec, open("synthetic_shot.json", "w"))
out = tc.run("synthetic_shot.json", "synthetic_3d.json")
m0 = ev_master["pickup"] - 15
errs = []
for k, row in out["frames"].items():
    f = int(k) + m0
    if f in truth:
        for j, v in row.items():
            errs.append(np.linalg.norm(np.array(v[:3]) - truth[f][j]))
print(f"[test] 3D error vs truth: median {np.median(errs)*100:.1f} cm, max {np.max(errs)*100:.1f} cm over {len(errs)} points")

# Pose2Sim/anipose calibration export: reload with aniposelib and check it projects like our own P
try:
    import toml
    from aniposelib.cameras import Camera
    tc.write_pose2sim_calib("synthetic_shot.json", "Calib_court.toml")
    c = toml.load("Calib_court.toml")["broadcast"]
    cam_a = Camera(matrix=np.array(c["matrix"]), dist=np.zeros(5), rvec=c["rotation"], tvec=c["translation"])
    X = truth[20]["head"]
    pa = cam_a.project(X[None, None, :]).ravel()
    po = proj(cams["broadcast"][0], X)
    print(f"[test] Calib.toml export: aniposelib projects the head {np.linalg.norm(pa - po):.2f} px from the true camera")
except ImportError:
    print("[test] aniposelib/toml not installed: skipped the Calib.toml check")
