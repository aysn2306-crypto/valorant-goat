"""Fit the head shape to many photos of one person: MediaPipe landmarks (visible ones) + the photo's skin outline (silhouette).
Landmark weights by surface facing, silhouette term from the segmentation masks (read_photos.py) so
profiles and three-quarter views shape the nose, lips, chin and jaw, robust camera solve, photo quality weights,
held-out photos to choose the prior strength.
  python fit_head.py photos.json segdir out_prefix refine=3 [holdout=5] [lam=0.02] [silw=1.0] [mu=3000] [warm=old_fit.json]
photos.json entries: {"file","lm","face":0,"use_mouth":true,"w":1.0,"nosil":false}"""
import sys, json, os, numpy as np, cv2
from scipy.optimize import least_squares, lsq_linear
from scipy.ndimage import distance_transform_edt
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head_mesh import Basis, HEIGHT
A = dict(a.split("=") for a in sys.argv[4:]) if len(sys.argv) > 4 else {}
cfg = json.load(open(sys.argv[1])); segdir, outp = sys.argv[2], sys.argv[3]
LAM = float(A.get("lam", 0.02)); SILW = float(A.get("silw", 1.0)); HOLD = int(A.get("holdout", 0)); ITERS = int(A.get("iters", 8))
B = Basis(); C = B.z
s0 = HEIGHT / B.h0; z0 = (s0 * B.basis)[B.body, 2].min()
IOD_M = 0.063
OVAL = set(C["oval"].tolist()); spread = C["spread"]
VIEWDEP = sorted(set(i for i in range(468) if spread[i] > 0.012) | OVAL)
INNER = np.array([i for i in range(468) if i not in VIEWDEP])
per_view = [dict(yaw=float(y), pitch=float(p), corr={i: (T[i].astype(int).tolist(), b[i].tolist()) for i in range(478) if T[i, 0] >= 0})
            for y, p, T, b in zip(C["pv_yaw"], C["pv_pitch"], C["pv_tri"], C["pv_bary"])]
GROUPS = ("head", "forehead", "eyebrows", "eyes", "nose", "mouth", "chin", "cheek")
SKIP = ("head-age", "head-trans", "head-scale-vert", "head-angle", "eye-bag", "eyefold", "epicanthus", "mouth-dimples",
        "mouth-laugh", "chin-cleft", "head-fat")
params = {}
for n in B.names:
    g, t = n.split("/")
    if g not in GROUPS or any(s in t for s in SKIP): continue
    params.setdefault(t[2:] if t.startswith(("l-", "r-")) else t, []).append(t)
PN = sorted(params); K = len(PN)
# ---------- head mesh (dense deltas) for silhouettes ----------
full0 = s0 * B.basis; full0[:, 2] -= z0
bodyset = np.zeros(len(full0), bool); bodyset[B.body] = True
Hmask = bodyset & (full0[:, 2] > 1.56)
H = np.nonzero(Hmask)[0]; loc = -np.ones(len(full0), int); loc[H] = np.arange(len(H))
tris = []; off = 0
for l in B.flen:
    f = B.fidx[off:off + l]; off += l
    if Hmask[f].all():
        for k in range(1, l - 1): tris.append((f[0], f[k], f[k + 1]))
TR = loc[np.array(tris)]
PH0 = full0[H].copy()
DH = np.zeros((len(H), 3, K))
for k, p in enumerate(PN):
    for t in params[p]:
        idx, dl = B.delta(t); m = Hmask[idx]
        np.add.at(DH[:, :, k], loc[idx[m]], s0 * dl[m])
def tri_normals(P):
    n = np.cross(P[TR[:, 1]] - P[TR[:, 0]], P[TR[:, 2]] - P[TR[:, 0]]); L = np.linalg.norm(n, axis=1); return n / np.maximum(L, 1e-12)[:, None]
_nose = (s0 * B.basis[C["tri"][1]] * C["bary"][1][:, None]).sum(0) - [0, 0, z0]
_near = np.linalg.norm(PH0[TR].mean(1) - _nose, axis=1) < 0.012
ORI = -1.0 if (tri_normals(PH0)[_near] @ np.array([0, -1, 0])).mean() < 0 else 1.0
edges = {}
for ti, (a, b, c) in enumerate(TR):
    for u, v in ((a, b), (b, c), (c, a)): edges.setdefault((min(u, v), max(u, v)), []).append(ti)
E2 = np.array([e for e, t in edges.items() if len(t) == 2]); ET = np.array([t for t in edges.values() if len(t) == 2])
HAIRV = B.hair_area()[H]
eyes_z = float(np.mean([full0[B.vg[h], 2].mean() for h in ("helper-l-eye", "helper-r-eye")])); chin = (s0 * B.basis[C["tri"][152]] * C["bary"][152][:, None]).sum(0) - [0, 0, z0]
# ---------- landmark models ----------
def lm_model(table):
    ids = sorted(table); V = np.array([table[i][0] for i in ids]); W = np.array([table[i][1] for i in ids])
    P0 = (s0 * B.basis[V] * W[..., None]).sum(1); P0[:, 2] -= z0
    D = np.zeros((len(ids), 3, K)); uv = np.unique(V); pos = {v: k for k, v in enumerate(uv)}
    for k, p in enumerate(PN):
        dense = np.zeros((len(uv), 3))
        for t in params[p]:
            idx, dl = B.delta(t); m = np.isin(idx, uv)
            for vi, d in zip(idx[m], dl[m]): dense[pos[vi]] += d
        D[:, :, k] = s0 * (dense[[[pos[v] for v in row] for row in V]] * W[..., None]).sum(1)
    n = np.cross(full0[V[:, 1]] - full0[V[:, 0]], full0[V[:, 2]] - full0[V[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    return ids, P0, D, ORI * n
ids_in, P0_in, D_in, N_in = lm_model({i: (C["tri"][i].tolist(), C["bary"][i].tolist()) for i in INNER})
view_models = []
for pv in per_view:
    tab = {int(i): v for i, v in pv["corr"].items() if int(i) in VIEWDEP}
    view_models.append((pv["yaw"], pv["pitch"]) + lm_model(tab))
def lm_point(i): return (s0 * B.basis[C["tri"][i]] * C["bary"][i][:, None]).sum(0) - np.array([0, 0, z0])
Pall = np.array([lm_point(i) for i in range(478)])
UPPER_IN = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]; LOWER_IN = [324, 318, 402, 317, 14, 87, 178, 88, 95]
z_mouth = Pall[[13, 14]].mean(0)[2]; z_up = Pall[[0, 37, 267]].mean(0)[2]
JAWB = np.clip((z_mouth + 0.004 - Pall[:, 2]) / 0.012, 0, 1)
JAWB[LOWER_IN] = 0.9; JAWB[[17, 84, 314, 181, 405, 91, 321, 146, 375]] = 0.95; JAWB[UPPER_IN] = 0.0; JAWB[[61, 291, 78, 308]] = 0.35
JAWB[Pall[:, 2] > z_up] = 0.0
PIV = np.array([0.0, (Pall[234, 1] + Pall[454, 1]) / 2 + 0.01, (Pall[234, 2] + Pall[454, 2]) / 2])
JH = np.clip((z_mouth + 0.004 - PH0[:, 2]) / 0.012, 0, 1) * np.clip((PIV[1] - PH0[:, 1]) / 0.02, 0, 1) * (PH0[:, 2] > chin[2] - 0.03)
Z_NOSE = float(Pall[2, 2]) - 0.002; Z_LIPB = float(Pall[17, 2]) - 0.002
def jaw_apply(P, b, th):
    if abs(th) < 1e-9: return P
    c, s_ = np.cos(th), np.sin(th); Rx = np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])
    return (1 - b)[:, None] * P + b[:, None] * ((P - PIV) @ Rx.T + PIV)
def jaw_lin(b, th):
    c, s_ = np.cos(th), np.sin(th); Rx = np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])
    return (1 - b)[:, None, None] * np.eye(3)[None] + b[:, None, None] * Rx[None], b[:, None] * (PIV - Rx @ PIV)[None]
JSIGN = 1.0 if jaw_apply(Pall[[152]], np.ones(1), 0.2)[0, 2] < Pall[152, 2] else -1.0
R0 = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
def Rmat(rv): return Rot.from_rotvec(rv).as_matrix() @ R0
def yaw_pitch(R):
    d = -R[2]; return float(np.degrees(np.arctan2(d[0], -d[1]))), float(np.degrees(np.arcsin(np.clip(d[2], -1, 1))))
def proj(P, cam):
    X = P @ Rmat(cam[:3]).T; return np.stack([cam[3] * X[:, 0] + cam[4], -cam[3] * X[:, 1] + cam[5]], 1)
LIPS = set([0, 13, 14, 17, 37, 39, 40, 61, 78, 80, 81, 82, 84, 87, 88, 91, 95, 146, 178, 181, 185, 191, 267, 269, 270, 291,
            308, 310, 311, 312, 314, 317, 318, 321, 324, 375, 402, 405, 409, 415])
BROWS = set([46, 52, 53, 55, 63, 65, 66, 70, 105, 107, 276, 282, 283, 285, 293, 295, 296, 300, 334, 336])
OVALA = np.array(sorted(OVAL))
def silhouette_data(p):
    """Photo skin outline (skin next to background) with outward normals and a nearest-pixel lookup, on the crop box."""
    name = os.path.splitext(os.path.basename(p["file"]))[0]; sp = os.path.join(segdir, "%s_%d_seg.png" % (name, p.get("face", 0)))
    if p.get("nosil") or not os.path.exists(sp): return None
    seg = cv2.imread(sp, 0); x0, y0, x1, y1 = json.load(open(sp.replace(".png", ".json")))["box"]
    cls = seg[y0:y1, x0:x1]; k = min(1.0, 900 / max(cls.shape))
    if k < 1: cls = cv2.resize(cls, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)
    skin = np.isin(cls, (2, 3)).astype(np.uint8); bg = (cls == 0).astype(np.uint8)
    edge = (skin > 0) & (cv2.dilate(bg, np.ones((3, 3), np.uint8)) > 0)
    m = 3; edge[:m] = False; edge[-m:] = False; edge[:, :m] = False; edge[:, -m:] = False
    if edge.sum() < 40: return None
    g = cv2.GaussianBlur(skin.astype(np.float32), (0, 0), 2.0)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1); L = np.sqrt(gx * gx + gy * gy) + 1e-9
    dist, idx = distance_transform_edt(~edge, return_indices=True)
    return dict(k=k, x0=x0, y0=y0, dist=dist, idx=idx, nx=-gx / L, ny=-gy / L, shape=cls.shape)
photos = []
for p in cfg:
    r = json.load(open(p["lm"]))[p["file"]]; f = r["faces"][p.get("face", 0)]
    pts = np.array(f["pts"])[:, :2]; bs = f["blend"]; jaw = bs.get("jawOpen", 0); w = np.ones(478)
    for i in LIPS: w[i] = 0.0 if not p.get("use_mouth", True) else 0.6
    if jaw > 0.25:
        for i in UPPER_IN + LOWER_IN: w[i] = 0.0
    for i in BROWS: w[i] = 0.6
    bw = dict(full=0.3, thin=0.7, none=1.0)[p.get("beard", "thin")]   # chin and jaw landmarks sit somewhere inside the beard
    for i in range(478):
        if JAWB[i] > 0.5 and i not in LIPS: w[i] *= bw
    sc = np.ptp(pts[:, 1]) / 0.165                                 # rough px per metre, replaced after the camera solve
    iod = float(np.linalg.norm(pts[33] - pts[263])); lipgap = float(np.linalg.norm(pts[13] - pts[14]) / (sc * IOD_M))
    q = float(p.get("w", 1.0)) * float(np.clip(sc * IOD_M / 60.0, 0.3, 1.0))
    photos.append(dict(cfg=p, pts=pts, w=w, iod=iod, jaw=jaw, cam=None, lipgap=lipgap, sc=sc, q=q, sil=silhouette_data(p), hold=False))
if HOLD:
    rng = np.random.default_rng(7); order = rng.permutation(len(photos))
    for i in order[:HOLD]: photos[i]["hold"] = True
def nearest_view(cam):
    y, pt = yaw_pitch(Rmat(cam[:3])); return min(view_models, key=lambda m: (m[0] - y) ** 2 + (m[1] - pt) ** 2)
def model_pts(wt, ph):
    """landmark ids, 3D points (no jaw), weights by visibility for the current camera."""
    P = P0_in + D_in @ wt; ids = np.array(ids_in); wv = np.ones(len(ids))
    if ph["cam"] is not None:
        R = Rmat(ph["cam"][:3]); y, _ = yaw_pitch(R)
        wv = np.clip((-(N_in @ R[2]) - 0.05) / 0.25, 0, 1)
        if abs(y) < 52:
            vm = nearest_view(ph["cam"]); vi = np.array(vm[2]); wo = np.where(np.isin(vi, OVALA), 0.5, 1.0)
            P = np.vstack([P, vm[3] + vm[4] @ wt]); ids = np.concatenate([ids, vi]); wv = np.concatenate([wv, wo])
    return ids, P, wv
def lm_D(ph):
    R = Rmat(ph["cam"][:3]); y, _ = yaw_pitch(R)
    return np.concatenate([D_in, nearest_view(ph["cam"])[4]], 0) if abs(y) < 52 else D_in
def contour(wt, ph):
    """model silhouette vertices on the outer outline (hair, ears' hidden parts and the neck below the chin left out),
    matched to the photo outline: (vertex local index, photo point px, outward normal)."""
    if ph["sil"] is None or ph["cam"] is None: return None
    S = ph["sil"]; cam = ph["cam"]; R = Rmat(cam[:3])
    P = jaw_apply(PH0 + DH @ wt, JH, JSIGN * cam[6]); X = P @ R.T
    px = np.stack([cam[3] * X[:, 0] + cam[4], -cam[3] * X[:, 1] + cam[5]], 1)
    n = np.cross(P[TR[:, 1]] - P[TR[:, 0]], P[TR[:, 2]] - P[TR[:, 0]]) * ORI; front = (n @ R[2]) < 0
    ce = E2[front[ET[:, 0]] != front[ET[:, 1]]]; cv = np.unique(ce)
    # keep outline vertices only: on the edge of the projected head mask
    pc = (px - [S["x0"], S["y0"]]) * S["k"]; h, w_ = S["shape"]
    mask = np.zeros((h, w_), np.uint8); poly = np.round(pc[TR] * 8).astype(np.int32)
    for q_ in poly: cv2.fillConvexPoly(mask, q_, 1, shift=3)
    er = cv2.erode(mask, np.ones((3, 3), np.uint8)); edge = (mask > 0) & (er == 0)
    d_edge = distance_transform_edt(~edge); tol = max(2.0, 0.0025 * cam[3] * S["k"])
    zc = PH0[cv, 2]; sm = ph["cfg"].get("silmin", "chin")             # which part of the outline is skin, not beard
    if sm == "chin": zok = zc > chin[2] - 0.03
    elif sm == "mouth": zok = (zc > Z_NOSE) | ((zc > Z_LIPB) & (np.abs(PH0[cv, 0]) < 0.02))
    else: zok = zc > Z_NOSE
    ok = (HAIRV[cv] < 0.3) & zok & (zc < eyes_z + 0.065)
    cv = cv[ok]; q = pc[cv]; ij = np.round(q).astype(int)
    inb = (ij[:, 0] >= 0) & (ij[:, 0] < w_) & (ij[:, 1] >= 0) & (ij[:, 1] < h); cv, q, ij = cv[inb], q[inb], ij[inb]
    keep = d_edge[ij[:, 1], ij[:, 0]] <= tol; cv, q, ij = cv[keep], q[keep], ij[keep]
    if len(cv) == 0: return None
    dphoto = S["dist"][ij[:, 1], ij[:, 0]]; thr = 0.014 * cam[3] * S["k"]
    k2 = dphoto < thr; cv, q, ij = cv[k2], q[k2], ij[k2]
    if len(cv) < 6: return None
    iy, ix = S["idx"][:, ij[:, 1], ij[:, 0]]; qpx = np.stack([ix, iy], 1) / S["k"] + [S["x0"], S["y0"]]
    nn = np.stack([S["nx"][iy, ix], S["ny"][iy, ix]], 1)
    if ph["cfg"].get("beard") == "thin":                              # short beard: the skin is about 2 mm inside the outline
        qpx = qpx - nn * (0.002 * cam[3] * (PH0[cv, 2] < Z_NOSE))[:, None]
    return cv, qpx, nn
def lw(ph, ids, wv): return ph["w"][ids] * wv * ph["q"] / (IOD_M * (ph["cam"][3] if ph["cam"] is not None else ph["sc"]))
def sw(ph, n): return SILW * ph["q"] * np.sqrt(300.0 / max(n, 30)) / (IOD_M * ph["cam"][3]) * 0.6
def solve_cam(ph, wt, sil=None):
    ids, P, wv = model_pts(wt, ph); obs = ph["pts"][ids]; ww = lw(ph, ids, wv); b = JAWB[ids]
    def res(c):
        r = ((proj(jaw_apply(P, b, JSIGN * c[6]), c[:6]) - obs) * ww[:, None]).ravel()
        r = np.sign(r) * np.sqrt(np.log1p((r / 0.15) ** 2)) * 0.15   # robust (Cauchy-like), 0.15 eye-spacing scale
        out = [r, [0.02 * c[6]]]
        if sil is not None:
            cv, qpx, nn = sil; Pc = jaw_apply(PH0[cv] + DH[cv] @ wt, JH[cv], JSIGN * c[6])
            e = ((qpx - proj(Pc, c[:6])) * nn).sum(1) * sw(ph, len(cv))
            out.append(np.sign(e) * np.sqrt(np.log1p((e / 0.3) ** 2)) * 0.3)
        return np.concatenate(out)
    best = None
    inits = [ph["cam"]] if ph["cam"] is not None else [np.r_[Rot.from_euler("z", a, degrees=True).as_rotvec(), 1.0, 0, 0, 0.05] for a in (-80, -50, -25, 0, 25, 50, 80)]
    for c0 in inits:
        c0 = np.array(c0, float).copy()
        if ph["cam"] is None:
            Pc = P @ Rmat(c0[:3]).T; sc = np.ptp(obs[:, 1]) / max(np.ptp(Pc[:, 1]), 1e-6)
            c0[3] = sc; c0[4] = np.median(obs[:, 0] - sc * Pc[:, 0]); c0[5] = np.median(obs[:, 1] + sc * Pc[:, 1])
        c0[6] = np.clip(c0[6], 0, 0.45)
        r = least_squares(res, c0, bounds=(np.r_[[-np.inf] * 6, 0.0], np.r_[[np.inf] * 6, 0.45]), method="trf", x_scale=np.r_[1, 1, 1, abs(c0[3]) + 1, 10, 10, 1])
        if best is None or r.cost < best.cost: best = r
    ph["cam"] = best.x; return best.cost
def solve_shape(lam, sils):
    rows, rhs = [], []
    for ph, sil in zip(photos, sils):
        if ph["hold"]: continue
        cam = ph["cam"]; R = Rmat(cam[:3]); s = cam[3]; J2 = np.stack([s * R[0], -s * R[1]])
        ids, P, wv = model_pts(np.zeros(K), ph); D = lm_D(ph); ww = lw(ph, ids, wv)
        A_, d_ = jaw_lin(JAWB[ids], JSIGN * cam[6]); P = np.einsum("nij,nj->ni", A_, P) + d_; D = np.einsum("nij,njk->nik", A_, D)
        J = np.einsum("aj,njk->nak", J2, D)
        rows.append((J * ww[:, None, None]).reshape(-1, K)); rhs.append(((ph["pts"][ids] - proj(P, cam[:6])) * ww[:, None]).ravel())
        if sil is not None:
            cv, qpx, nn = sil; A_, d_ = jaw_lin(JH[cv], JSIGN * cam[6])
            P = np.einsum("nij,nj->ni", A_, PH0[cv]) + d_; D = np.einsum("nij,njk->nik", A_, DH[cv])
            J = np.einsum("na,aj,njk->nk", nn, J2, D); e = ((qpx - proj(P, cam[:6])) * nn).sum(1); wsl = sw(ph, len(cv))
            rows.append(J * wsl); rhs.append(e * wsl)
    A_ = np.vstack(rows + [np.sqrt(lam) * np.eye(K)]); b_ = np.concatenate(rhs + [np.zeros(K)])
    q_, r_ = np.linalg.qr(np.column_stack([A_, b_]))                 # same solution, K x K system instead of 25000 rows
    return lsq_linear(r_[:K, :K], r_[:K, K], bounds=(0.0, 1.0), method="bvls").x
def report(wt, tag):
    lmE, silE, holdE = [], [], []
    for ph in photos:
        ids, P, wv = model_pts(wt, ph); e = np.linalg.norm(proj(jaw_apply(P, JAWB[ids], JSIGN * ph["cam"][6]), ph["cam"][:6]) - ph["pts"][ids], axis=1) / (IOD_M * ph["cam"][3])
        m = np.isin(ids, INNER) & (wv > 0.5) & (ph["w"][ids] > 0); med = float(np.median(e[m]))
        (holdE if ph["hold"] else lmE).append(med); ph["lm_err"] = med
        s = contour(wt, ph)
        if s is not None:
            cv, qpx, nn = s; Pc = jaw_apply(PH0[cv] + DH[cv] @ wt, JH[cv], JSIGN * ph["cam"][6])
            es = np.abs(((qpx - proj(Pc, ph["cam"][:6])) * nn).sum(1)) / (IOD_M * ph["cam"][3]); ph["sil_err"] = float(np.median(es)); ph["sil_n"] = len(cv)
            if not ph["hold"]: silE.append(ph["sil_err"])
        else: ph["sil_err"], ph["sil_n"] = None, 0
    f = lambda v: "%.4f" % np.mean(v) if len(v) else "-"
    print("%-8s median err/eye spacing: train lm %s, holdout lm %s, silhouette %s" % (tag, f(lmE), f(holdE), f(silE)), flush=True)
    return np.mean(lmE), (np.mean(holdE) if holdE else None), (np.mean(silE) if silE else None)
wt = np.zeros(K)
if A.get("warm"):                                                    # start from an earlier fit's weights and cameras
    old = json.load(open(A["warm"])); wt = np.array([max(old["weights"].get(t, 0) for t in params[p]) for p in PN]); oc = {c["file"]: c for c in old["cams"]}
    for ph in photos:
        c = oc.get(ph["cfg"]["file"]);
        if c: ph["cam"] = np.r_[c["cam"], np.radians(c["jaw_deg"])]
for ph in photos: solve_cam(ph, wt)
report(wt, "base")
for it in range(ITERS):
    sils = []
    for ph in photos:
        solve_cam(ph, wt)
        s = contour(wt, ph); solve_cam(ph, wt, s); sils.append(contour(wt, ph))
    wt = solve_shape(LAM, sils)
    if it in (0, 3, ITERS - 1): stats = report(wt, "iter %d" % it)
# ---------- refinement beyond the MakeHuman sliders: a smooth, left-right symmetric displacement field (kernel ridge
# regression) that explains what is still off in ALL photos at once ----------
REF = int(A.get("refine", 0)); MU = float(A.get("mu", 3000)); UALL = None
if REF:
    X0 = PH0 + DH @ wt                                              # head vertices after the slider fit
    def lm_base(ph):
        ids, P, wv = model_pts(wt, ph); return ids, P, wv
    cent_ids = [k for k, i in enumerate(ids_in)]
    CP = P0_in + D_in @ wt; CP = CP[CP[:, 0] >= -0.002]
    rng = np.random.default_rng(3); cand = np.nonzero((HAIRV < 0.3) & (X0[:, 0] >= 0) & (X0[:, 2] > chin[2] - 0.02) & (X0[:, 2] < eyes_z + 0.065) & (X0[:, 1] < PIV[1] + 0.01))[0]
    pick = [cand[0]]                                                 # farthest-point samples so outline-only areas get centres too
    dmin = np.linalg.norm(X0[cand] - X0[pick[0]], axis=1)
    for _ in range(140): j = int(np.argmax(dmin)); pick.append(cand[j]); dmin = np.minimum(dmin, np.linalg.norm(X0[cand] - X0[cand[j]], axis=1))
    CEN = np.vstack([CP, X0[pick]]); CEN[:, 0] = np.maximum(CEN[:, 0], 0); CM = CEN * [-1, 1, 1]
    def phi(X, Cn):
        d2 = ((X[:, None] - Cn[None]) ** 2).sum(-1); return np.exp(-d2 / (2 * 0.020 ** 2)) + 0.2 * np.exp(-d2 / (2 * 0.010 ** 2))
    def basis(X): a_, b_ = phi(X, CEN), phi(X, CM); return a_ - b_, a_ + b_
    KO, KE = basis(CEN); nc = len(CEN); print("refine: centres", nc, "mu", MU)
    REG = np.zeros((3 * nc, 3 * nc)); REG[:nc, :nc] = KO; REG[nc:2 * nc, nc:2 * nc] = KE; REG[2 * nc:, 2 * nc:] = KE
    REG += 1e-3 * np.eye(3 * nc)
    a = np.zeros(3 * nc); BH = basis(X0)
    def disp(Bs, a): return np.stack([Bs[0] @ a[:nc], Bs[1] @ a[nc:2 * nc], Bs[1] @ a[2 * nc:]], 1)
    DH_keep, PH0_keep = DH, PH0; P0_in_k, D_in_k = P0_in, D_in; vm_keep = view_models
    def install(a):                                                  # bake the field into the point models so every function above sees it
        global PH0, P0_in, view_models
        PH0 = PH0_keep + disp(BH, a); P0_in = P0_in_k + disp(basis(P0_in_k + D_in_k @ wt), a)
        view_models = [(m[0], m[1], m[2], m[3] + disp(basis(m[3] + m[4] @ wt), a), m[4], m[5]) for m in vm_keep]
    for rd in range(REF):
        sils = []
        for ph in photos: solve_cam(ph, wt); s_ = contour(wt, ph); solve_cam(ph, wt, s_); sils.append(contour(wt, ph))
        N_ = MU * REG; rhs_ = np.zeros(3 * nc)
        for ph, sil in zip(photos, sils):
            if ph["hold"]: continue
            cam = ph["cam"]; R = Rmat(cam[:3]); J2 = np.stack([cam[3] * R[0], -cam[3] * R[1]])
            ids, P, wv = model_pts(wt, ph); ww = lw(ph, ids, wv)
            # positions of these points before the field (for the basis) = current minus field: rebuild from the kept models
            vm = nearest_view(cam); y_, _ = yaw_pitch(R)
            Pb = P0_in_k + D_in_k @ wt
            if abs(y_) < 52:
                k_ = [i for i, m in enumerate(view_models) if m is vm][0]; Pb = np.vstack([Pb, vm_keep[k_][3] + vm_keep[k_][4] @ wt])
            Bs = basis(Pb); A_, d_ = jaw_lin(JAWB[ids], JSIGN * cam[6])
            e = ph["pts"][ids] - proj(np.einsum("nij,nj->ni", A_, Pb) + d_, cam[:6])
            ecur = np.linalg.norm(ph["pts"][ids] - proj(np.einsum("nij,nj->ni", A_, P) + d_, cam[:6]), axis=1) / (IOD_M * cam[3])
            rw = ww / np.sqrt(1 + (ecur / 0.06) ** 2)                 # robust: smiles and guesses pull less
            Hr = np.einsum("aj,njk->nak", J2, A_).reshape(-1, 3); w2 = np.repeat(rw, 2)
            G = np.hstack([Hr[:, :1] * np.repeat(Bs[0], 2, 0), Hr[:, 1:2] * np.repeat(Bs[1], 2, 0), Hr[:, 2:3] * np.repeat(Bs[1], 2, 0)]) * w2[:, None]
            N_ += G.T @ G; rhs_ += G.T @ (e.ravel() * w2)
            if sil is not None:
                cv, qpx, nn = sil; Bs = (BH[0][cv], BH[1][cv]); A_, d_ = jaw_lin(JH[cv], JSIGN * cam[6])
                e = ((qpx - proj(np.einsum("nij,nj->ni", A_, X0[cv]) + d_, cam[:6])) * nn).sum(1); Hr = np.einsum("na,aj,njk->nk", nn, J2, A_)
                ws_ = sw(ph, len(cv)); G = np.hstack([Hr[:, :1] * Bs[0], Hr[:, 1:2] * Bs[1], Hr[:, 2:3] * Bs[1]]) * ws_
                N_ += G.T @ G; rhs_ += G.T @ (e * ws_)
        a = np.linalg.solve(N_, rhs_); install(a); stats = report(wt, "refine %d" % rd)
    UALL = np.zeros_like(full0); far = np.linalg.norm(full0 - np.array([0, chin[1], eyes_z]), axis=1) < 0.35
    dn = full0.copy(); dn[H] = X0
    for t_, w_t in [(t, wt[k]) for k, p in enumerate(PN) for t in params[p] if wt[k] > 1e-3]:
        idx, dl = B.delta(t_); nb = ~Hmask[idx]; dn[idx[nb]] += s0 * w_t * dl[nb]
    UALL[far] = disp(basis(dn[far]), a)
    print("refine: displacement mm: face p50 %.2f p95 %.2f max %.2f" % tuple(1000 * np.percentile(np.linalg.norm(UALL[H][(HAIRV < .3) & (X0[:, 1] < PIV[1])], axis=1), [50, 95, 100])))
    np.savez_compressed(outp + "_shape.npz", u=UALL.astype(np.float32))
out = {"weights": {}, "cams": [], "lam": LAM, "silw": SILW, "stats": stats}
for k, p in enumerate(PN):
    if wt[k] > 1e-3:
        for t in params[p]: out["weights"][t] = round(float(wt[k]), 4)
for ph in photos:
    y, pt = yaw_pitch(Rmat(ph["cam"][:3]))
    out["cams"].append(dict(file=ph["cfg"]["file"], cam=ph["cam"][:6].tolist(), jaw_deg=float(np.degrees(ph["cam"][6])), yaw=y, pitch=pt,
                            iod=ph["iod"], jaw=ph["jaw"], lipgap=ph["lipgap"], q=ph["q"], hold=ph["hold"], lm_err=ph["lm_err"], sil_err=ph["sil_err"], sil_n=ph["sil_n"]))
json.dump(out, open(outp + "_fit.json", "w"), indent=1)
top = sorted([(wt[k], PN[k]) for k in range(K)], reverse=True)[:25]
print("TOP", [(p, round(float(v), 3)) for v, p in top])
for c in out["cams"]:
    print("CAM %-42s yaw %6.1f pitch %6.1f jaw %4.1f lm %.4f sil %s n %d%s" % (os.path.basename(c["file"])[:42], c["yaw"], c["pitch"], c["jaw_deg"], c["lm_err"],
          "%.4f" % c["sil_err"] if c["sil_err"] is not None else "  -   ", c["sil_n"], " HOLD" if c["hold"] else ""))
if A.get("overlay", "1") == "1":
    for ph in photos:
        im = cv2.imread(ph["cfg"]["file"]); cam = ph["cam"]
        ids, P, wv = model_pts(wt, ph); pr = proj(jaw_apply(P, JAWB[ids], JSIGN * cam[6]), cam[:6])
        x0, y0 = ph["pts"].min(0); x1, y1 = ph["pts"].max(0); pad = 0.45 * (y1 - y0)
        X0, Y0 = int(max(0, x0 - pad)), int(max(0, y0 - pad)); X1, Y1 = int(min(im.shape[1], x1 + pad)), int(min(im.shape[0], y1 + pad))
        crop = im[Y0:Y1, X0:X1].copy(); f = 700 / max(crop.shape[:2]); crop = cv2.resize(crop, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)
        t = lambda a: tuple(int(v) for v in ((np.asarray(a) - [X0, Y0]) * f))
        Pv = jaw_apply(PH0 + DH @ wt, JH, JSIGN * cam[6]); pv = proj(Pv, cam[:6])
        R = Rmat(cam[:3]); n = np.cross(Pv[TR[:, 1]] - Pv[TR[:, 0]], Pv[TR[:, 2]] - Pv[TR[:, 0]]) * ORI; fr = (n @ R[2]) < 0
        for a, b in E2[fr[ET[:, 0]] != fr[ET[:, 1]]]: cv2.line(crop, t(pv[a]), t(pv[b]), (255, 0, 255), 1, cv2.LINE_AA)
        for (x, y), v in zip(ph["pts"][ids], wv):
            if v > 0.5: cv2.circle(crop, t((x, y)), 2, (0, 255, 0), -1, cv2.LINE_AA)
        for (x, y), v in zip(pr, wv):
            if v > 0.5: cv2.circle(crop, t((x, y)), 1, (255, 128, 0), -1, cv2.LINE_AA)
        cv2.imwrite("%s_ov_%s.jpg" % (outp, os.path.splitext(os.path.basename(ph["cfg"]["file"]))[0]), crop)
