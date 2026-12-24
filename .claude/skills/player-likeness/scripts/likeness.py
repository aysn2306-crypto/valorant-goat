#!/usr/bin/env python3
"""Measure a real player on photos and the same things on a render of his 3D model, with the same tool.

  likeness.py face  --photo a.jpg [b.jpg ...] --model front.png [--out DIR]   face ratios, photo against model
  likeness.py body  --photo a.jpg --model same_pose.png [--face-cm 12.4]      shoulders, slope, shirt width by height
  likeness.py sheet --photo a.jpg --model front.png --out sheet.jpg [--ruler]  both at one scale, eyes on one line
  likeness.py picks --file picks.json                                          widths picked by eye off that sheet

Models (Apache-2.0, from storage.googleapis.com/mediapipe-models) are looked up in $LIKENESS_MODELS, default ./models:
face_landmarker.task and selfie_multiclass.tflite. Pictures are read with their EXIF turn applied.
Exit code: 0 all rows inside the limits, 1 a row outside, 2 a picture could not be measured."""
import argparse, json, os, sys
import cv2, numpy as np
from PIL import Image, ImageOps

MODELS = os.environ.get("LIKENESS_MODELS", "models")
# Allowed difference. Measured 24 Dec 2026 on 5 front photos of one player: big ratios wander 0 to 1.5 percent from photo to photo, small parts
# 1 to 4, hair and hairline about 6, mouth width and eye opening about 10 because they follow the expression.
BIG, SMALL, HAIR, FACE = 0.03, 0.06, 0.10, 0.15
_det = _seg = None


def load(path):
    """RGB uint8, EXIF turn applied, transparent renders put on mid grey."""
    im = ImageOps.exif_transpose(Image.open(path))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); bg = Image.new("RGB", im.size, (120, 125, 130)); bg.paste(im, mask=im.getchannel("A")); im = bg
    return np.asarray(im.convert("RGB")).copy()


def detector():
    global _det
    if _det is None:
        from mediapipe.tasks import python as mpt
        from mediapipe.tasks.python import vision
        _det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=mpt.BaseOptions(model_asset_path=os.path.join(MODELS, "face_landmarker.task")), output_face_blendshapes=True,
            output_facial_transformation_matrixes=True, num_faces=4, min_face_detection_confidence=0.3, min_face_presence_confidence=0.3))
    return _det


def segmenter():
    global _seg
    if _seg is None:
        from mediapipe.tasks import python as mpt
        from mediapipe.tasks.python import vision
        _seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=mpt.BaseOptions(model_asset_path=os.path.join(MODELS, "selfie_multiclass.tflite")), output_category_mask=False,
            output_confidence_masks=True))
    return _seg


def mpimg(a):
    import mediapipe as mp
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(a))


def landmarks(img):
    """The biggest face: 478 points in pixels, yaw and pitch in degrees, how far the mouth is open. Whole picture, then tiles, then a tight re-run."""
    H, W = img.shape[:2]; L = max(H, W); best = None

    def run(x0, y0, x1, y1):
        c = img[y0:y1, x0:x1]; h, w = c.shape[:2]
        if min(h, w) < 24: return []
        f = 640 / max(h, w); r = detector().detect(mpimg(cv2.resize(c, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)))
        out = []
        for k, lm in enumerate(r.face_landmarks):
            M = np.array(r.facial_transformation_matrixes[k])[:3, :3]; bs = {b.category_name: b.score for b in r.face_blendshapes[k]}
            out.append((np.array([[p.x * w + x0, p.y * h + y0] for p in lm]), M, bs.get("jawOpen", 0.0)))
        return out
    for div in (1, 2, 4, 8):
        T = int(L / div)
        for y in range(0, max(1, H - T // 2), max(1, T // 2)):
            for x in range(0, max(1, W - T // 2), max(1, T // 2)):
                for f in run(x, y, min(W, x + T), min(H, y + T)):
                    if best is None or np.ptp(f[0][:, 1]) > np.ptp(best[0][:, 1]): best = f
        if best is not None: break
    if best is None: return None
    c = best[0].mean(0); r = 1.05 * np.ptp(best[0], axis=0).max()
    again = run(int(max(0, c[0] - r)), int(max(0, c[1] - r)), int(min(W, c[0] + r)), int(min(H, c[1] + r)))
    P, M, jaw = again[0] if again else best
    fwd = M[:, 2]; yaw = float(np.degrees(np.arctan2(fwd[0], fwd[2]))); pitch = float(np.degrees(np.arcsin(np.clip(-fwd[1] / np.linalg.norm(fwd), -1, 1))))
    return dict(P=P, yaw=yaw, pitch=pitch, jaw=float(jaw))


def classes(img, box):
    """0 background, 1 hair, 2 body skin, 3 face skin, 4 clothes, 5 other, inside box, at the picture's own size."""
    x0, y0, x1, y1 = box; c = img[y0:y1, x0:x1]
    conf = [cv2.resize(np.ascontiguousarray(m.numpy_view()).squeeze(), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR) for m in segmenter().segment(mpimg(c)).confidence_masks]
    return np.argmax(np.stack(conf, -1), -1).astype(np.uint8)


def plain(im):
    """The background colour when the picture is a render on one flat colour, else None."""
    k = max(4, im.shape[0] // 60); c = np.concatenate([im[:k, :k].reshape(-1, 3), im[:k, -k:].reshape(-1, 3)]).astype(np.float32)
    return c.mean(0) if c.std(0).max() < 4 else None


def dark_hair(im, box, P, chin):
    """Hair on a render: the segmenter often misses modelled hair, so take what is much darker than his cheeks and not the background."""
    x0, y0, x1, y1 = box; c = im[y0:y1, x0:x1].astype(np.float32); bg = plain(im); lum = c.mean(2)
    cheek = np.median([im[int(P[i, 1]), int(P[i, 0])].mean() for i in (50, 280, 205, 425, 151, 9)])
    m = lum < .5 * cheek; m[int(chin - y0):] = False
    if bg is not None: m &= np.abs(c - bg).max(2) > 14
    return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0


def level(img, L):
    """Turn picture and points so the pupils are level, and return them."""
    a, b = L["P"][468], L["P"][473]; ang = float(np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0])))
    c = tuple(float(v) for v in (a + b) / 2); M = cv2.getRotationMatrix2D(c, ang, 1.0)
    im = cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return im, dict(L, P=L["P"] @ M[:, :2].T + M[:, 2], roll=ang)


def face_values(img, name, hairline=None):
    L = landmarks(img)
    if L is None: return None
    im, L = level(img, L); P = L["P"]; d = lambda i, j: float(np.linalg.norm(P[i] - P[j])); y = lambda *i: float(P[list(i), 1].mean()); x = P[:, 0]
    eye = y(468, 473); chin = y(152); base = y(2); brow = y(105, 334, 66, 296); fw = float(np.ptp(x)); ln = chin - eye
    H, W = im.shape[:2]; r = 1.9 * ln; cx = float(P[[468, 473], 0].mean())
    box = [int(max(0, cx - r)), int(max(0, eye - r)), int(min(W, cx + r)), int(min(H, eye + r))]; cls = classes(im, box)
    hair = cls == 1; band0 = hair[: int(brow - box[1]), int(cx - .12 * fw - box[0]):int(cx + .12 * fw - box[0])]
    if not band0.any(1).any() or plain(im) is not None: hair = dark_hair(im, box, P, chin)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hair.astype(np.uint8)); hv = {}
    if n > 1:
        k = 1 + int(np.argmax(st[1:, 4])); hair = lab == k; band = hair[: int(brow - box[1]), int(max(0, cx - .12 * fw - box[0])):int(cx + .12 * fw - box[0])]
        if band.any():
            hy = np.array([np.nonzero(c)[0].max() for c in band.T if c.any()]); hv["line"] = float(np.median(hy)) + box[1]
            hv["top"] = float(np.nonzero(hair.any(1))[0].min()) + box[1]; hv["wide"] = float(np.max([np.ptp(np.nonzero(r_)[0]) for r_ in hair if r_.any()]))
    if hairline is not None: hv["line"] = float(hairline)
    nose = float(np.ptp(x[[48, 278, 64, 294, 102, 331, 49, 279]])); inner = d(133, 362); lidh = (d(159, 145) + d(386, 374)) / 2; lidw = (d(33, 133) + d(263, 362)) / 2
    cheek = float(abs(x[454] - x[234])); jaw = float(abs(x[397] - x[172])); temple = float(abs(x[251] - x[21]))
    v = {"cheekbone width / eye line to chin": (cheek / ln, BIG), "jaw width / cheekbone width": (jaw / cheek, BIG), "temple width / cheekbone width": (temple / cheek, BIG),
         "brow to nose base / nose base to chin": ((base - brow) / (chin - base), BIG), "pupil distance / cheekbone width": (d(468, 473) / cheek, BIG),
         "inner eye gap / cheekbone width": (inner / cheek, SMALL), "eye length / cheekbone width": (lidw / cheek, SMALL), "eye length / eye height": (lidw / max(lidh, 1e-6), FACE),
         "brow length / cheekbone width": ((d(70, 107) + d(300, 336)) / 2 / cheek, SMALL), "brow above pupil / eye line to chin": ((eye - brow) / ln, SMALL),
         "nose width / inner eye gap": (nose / inner, SMALL), "nose width / cheekbone width": (nose / cheek, SMALL), "mouth width / cheekbone width": (d(61, 291) / cheek, FACE),
         "philtrum / eye line to chin": ((y(0) - base) / ln, SMALL), "chin below lip / philtrum": ((chin - y(17)) / max(y(0) - base, 1e-6), 2 * SMALL),
         "lips (top to bottom) / eye line to chin": ((y(17) - y(0)) / ln, SMALL)}
    if "line" in hv: v["hairline to brow / brow to nose base"] = ((brow - hv["line"]) / (base - brow), HAIR)
    if "top" in hv: v["hair height above hairline / eye line to chin"] = ((hv["line"] - hv["top"]) / ln, HAIR); v["hair width / cheekbone width"] = (hv["wide"] / cheek, HAIR)
    if L["jaw"] > .15:                              # an open mouth moves the chin, so rows that use it are not comparable
        for k in list(v):
            if "chin" in k or "lips" in k: v[k] = (v[k][0], None)
    return dict(name=name, v=v, L=L, im=im, hv=hv, eye=eye, chin=chin, cx=cx, box=box, cls=cls, open=L["jaw"] > .15)


def overlay(R, path):
    im = R["im"].copy(); P = R["L"]["P"]; t = max(1, int((R["chin"] - R["eye"]) / 160))
    for p in P[:468]: cv2.circle(im, tuple(int(v) for v in p), t, (0, 255, 0), -1, cv2.LINE_AA)
    w = np.ptp(P[:, 0]); lines = [R["eye"], R["chin"], P[2, 1]] + [R["hv"][k] for k in ("line", "top") if k in R["hv"]]
    for yy in lines: cv2.line(im, (int(R["cx"] - w), int(yy)), (int(R["cx"] + w), int(yy)), (255, 60, 60), t)
    x0, y0, x1, y1 = R["box"]; c = im[y0:y1, x0:x1]; k = 900 / max(c.shape[:2]); Image.fromarray(cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)).save(path, quality=92)


def cmd_face(a):
    rows = []
    for f in a.photo + [a.model]:
        R = face_values(load(f), os.path.basename(f), a.hairline if f != a.model else None)
        if R is None: print("NO FACE FOUND in", f); return 2
        if a.out: os.makedirs(a.out, exist_ok=True); overlay(R, os.path.join(a.out, "points_" + os.path.splitext(R["name"])[0] + ".jpg"))
        print("%-34s yaw %5.1f  pitch %5.1f  mouth %s" % (R["name"][:34], R["L"]["yaw"], R["L"]["pitch"], "OPEN" if R["open"] else "shut")); rows.append(R)
    byhand = 0; M = rows[-1]; ph = [r for r in rows[:-1] if abs(r["L"]["yaw"]) <= a.maxyaw]; bad = 0
    if not ph: print("No photo is front-on (yaw over %g). Render the model at the photo's angle and pass --maxyaw." % a.maxyaw); return 2
    for r in ph:
        for k, n in (("yaw", "turned"), ("pitch", "tilted")):
            if abs(r["L"][k] - M["L"][k]) > 5: print("WARN %s is %s %.0f degrees differently from the model: render the model at the photo's angle" % (r["name"], n, abs(r["L"][k] - M["L"][k])))
    print("\n%-46s %8s %8s %7s" % ("ratio", "real", "model", "diff"))
    for k, (m, lim) in M["v"].items():
        q = [(r["v"][k][0], r["v"][k][1]) for r in ph if k in r["v"]]; ok = [x for x, l in q if l is not None]
        if not q: print("%-46s        - %8.3f       -  not seen on a photo" % (k, m)); continue
        real = float(np.median(ok or [x for x, _ in q])); df = m / real - 1; use = bool(ok) and lim is not None; f = use and abs(df) > lim; bad += f; byhand += k.startswith("nose")
        print("%-46s %8.3f %8.3f %+6.1f%%  %s" % (k, real, m, 100 * df, "FAIL" if f else "BY HAND: use sheet and picks" if k.startswith("nose") else "ok" if use else "info only, a mouth is open"))
    print("\n%d outside the limit, %d to measure by hand (the finder pulls every nose toward an average one)" % (bad, byhand)); return int(bad > 0)


def body_values(img):
    """Outline of head and torso, in units of eye line to chin. Only for arms-down or arms-away poses seen from the front or back."""
    L = landmarks(img)
    if L is None: return None
    im, L = level(img, L); P = L["P"]; eye = float(P[[468, 473], 1].mean()); u = float(P[152, 1]) - eye; cx = float(P[[468, 473], 0].mean()); H, W = im.shape[:2]
    b = [int(max(0, cx - 4.2 * u)), int(max(0, eye - 2 * u)), int(min(W, cx + 4.2 * u)), int(min(H, eye + 6.4 * u))]; c = classes(im, b)
    body = np.isin(c, (1, 2, 3, 4)).astype(np.uint8); n, lab = cv2.connectedComponents(body); lx, ly = int(P[1, 0]) - b[0], int(P[1, 1]) - b[1]; body = lab == lab[ly, lx]; cloth = (c == 4) & body
    row = lambda t: int(eye + t * u) - b[1]; mid = None

    def run(mask, t, x):
        r = row(t)
        if r >= mask.shape[0]: return None
        m = mask[r]; x = int(np.clip(x, 0, len(m) - 1))
        if not m[x]: return None
        l = x - int(np.argmin(m[x::-1])) if not m[: x + 1].all() else 0; rr = x + int(np.argmin(m[x:])) if not m[x:].all() else len(m) - 1
        return l, rr, l == 0 or rr == len(m) - 1
    neck = [q for q in (run(body, t, lx) for t in np.arange(1.05, 1.9, .05)) if q]; nk = min(neck, key=lambda q: q[1] - q[0]); mid = (nk[0] + nk[1]) / 2
    out = dict(neck=(nk[1] - nk[0]) / u, body={}, shirt={}, slope={})
    for t in np.arange(1.6, 3.61, .2):
        q = run(body, t, mid)
        if q: out["body"][round(float(t), 1)] = ((q[1] - q[0]) / u, q[2])
    for t in np.arange(2.0, 6.01, .4):
        q = run(cloth, t, mid)
        if q: out["shirt"][round(float(t), 1)] = (q[1] - q[0]) / u
    top = {}                                                  # how far below the eyes the outline starts, going out from the neck; mean of both sides
    for w in np.arange(.6, 2.41, .2):
        ys = []
        for s in (-1, 1):
            xx = int(mid + s * w * u)
            if 0 <= xx < body.shape[1]:
                col = body[row(.9):, xx]
                if col.any(): ys.append(float(np.argmax(col)) / u + .9)
        if len(ys) == 2: top[round(float(w), 1)] = (float(np.mean(ys)), abs(ys[0] - ys[1]))
    out["slope"] = top; out.update(im=im, box=b, u=u, eye=eye, mask=body, cloth=cloth, yaw=L["yaw"]); return out


def cmd_body(a):
    A, B = body_values(load(a.photo[0])), body_values(load(a.model)); k = a.face_cm; bad = 0
    if A is None or B is None: print("NO FACE FOUND"); return 2
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        for R, n in ((A, "photo"), (B, "model")):
            x0, y0, x1, y1 = R["box"]; c = R["im"][y0:y1, x0:x1].copy(); c[R["mask"]] = (c[R["mask"]] * .6 + np.array([0, 100, 0])).astype(np.uint8); c[R["cloth"]] = (c[R["cloth"]] * .7 + np.array([70, 0, 0])).astype(np.uint8)
            f = 900 / max(c.shape[:2]); Image.fromarray(cv2.resize(c, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)).save(os.path.join(a.out, "outline_%s.jpg" % n), quality=92)
    print("scale: eye line to chin = %.1f cm on both. LOOK at the outline pictures first: a wrong mask makes wrong numbers.\n" % k)

    def line(n, r, m, lim, note=""):
        nonlocal bad
        f = abs(r - m) * k > lim; bad += f; print("%-52s %6.1f %6.1f %+6.1f cm  %s %s" % (n, r * k, m * k, (m - r) * k, "FAIL" if f else "ok", note))
    print("%-52s %6s %6s" % ("", "real", "model")); line("neck, narrowest", A["neck"], B["neck"], a.limit_cm)
    for t in A["body"]:
        if t in B["body"]: line("body with arms, %.0f cm below the eyes" % (t * k), A["body"][t][0], B["body"][t][0], 1.5 * a.limit_cm, "(cut by the picture edge)" if A["body"][t][1] or B["body"][t][1] else "")
    for w in A["slope"]:
        if w in B["slope"]: line("shoulder line height, %.0f cm out from the neck" % (w * k), A["slope"][w][0], B["slope"][w][0], a.limit_cm, "(sides differ on the photo: he leans)" if A["slope"][w][1] * k > 2.5 else "")
    for t in A["shirt"]:
        if t in B["shirt"]: line("shirt, %.0f cm below the eyes" % (t * k), A["shirt"][t], B["shirt"][t], 1.5 * a.limit_cm)
    print("\n%d outside the limit" % bad); return int(bad > 0)


def cmd_sheet(a):
    T = []
    for f in (a.photo[0], a.model):
        im = load(f); L = landmarks(im)
        if L is None: print("NO FACE FOUND in", f); return 2
        im, L = level(im, L); P = L["P"]; eye = P[[468, 473]].mean(0); u = P[152, 1] - eye[1]; s = a.size / (a.span * u)
        M = np.float32([[s, 0, a.size / 2 - s * eye[0]], [0, s, a.size * a.eyes - s * eye[1]]]); T.append(cv2.warpAffine(im, M, (a.size, int(a.size * 1.25)), flags=cv2.INTER_AREA, borderValue=(20, 20, 22)))
    S = np.hstack(T); h = S.shape[0]
    for t in np.arange(-1, 6, .5):
        yy = int(a.size * a.eyes + t * a.size / a.span)
        if 0 <= yy < h: cv2.line(S, (0, yy), (S.shape[1], yy), (255, 210, 60) if t == 0 else (150, 150, 150), 2 if t == 0 else 1)
    if a.ruler:
        for x in range(0, S.shape[1], 50):
            cv2.line(S, (x, 0), (x, 14 if x % 100 else 26), (255, 255, 255), 1); cv2.line(S, (x, h - 1), (x, h - (14 if x % 100 else 26)), (255, 255, 255), 1)
            if x % 100 == 0: cv2.putText(S, str(x), (x + 2, 40), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 1, cv2.LINE_AA)
        for yy in range(100, h, 100): cv2.putText(S, str(yy), (2, yy), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 1, cv2.LINE_AA)
    Image.fromarray(S).save(a.out, quality=93); print("wrote", a.out); return 0


def cmd_picks(a):
    """{"nose width": {"real": [[335, 440], [433, 440]], "model": [[1085, 440], [1207, 440]], "limit": 0.06}} read off one sheet, so both sides are at one scale."""
    bad = 0; print("%-40s %8s %8s %7s" % ("picked by eye on the sheet", "real", "model", "diff"))
    for k, q in json.load(open(a.file)).items():
        r, m = (float(np.linalg.norm(np.subtract(*q[s]))) for s in ("real", "model")); f = abs(m / r - 1) > q.get("limit", SMALL); bad += f
        print("%-40s %8.1f %8.1f %+6.1f%%  %s" % (k, r, m, 100 * (m / r - 1), "FAIL" if f else "ok"))
    print("\n%d outside the limit" % bad); return int(bad > 0)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("cmd", choices=("face", "body", "sheet", "picks")); p.add_argument("--photo", nargs="+")
    p.add_argument("--model"); p.add_argument("--out"); p.add_argument("--hairline", type=float, help="hairline height in photo pixels (after levelling) when the finder gets it wrong")
    p.add_argument("--maxyaw", type=float, default=10); p.add_argument("--face-cm", type=float, default=12.0, help="his real eye line to chin, cm"); p.add_argument("--limit-cm", type=float, default=1.0)
    p.add_argument("--span", type=float, default=4.0, help="sheet: panel width in eye-to-chin units (4 face, 9 torso)"); p.add_argument("--size", type=int, default=900); p.add_argument("--eyes", type=float, default=.4)
    p.add_argument("--ruler", action="store_true", help="sheet: pixel numbers along the edges, for picks"); p.add_argument("--file", help="picks: the json"); a = p.parse_args()
    if a.cmd != "picks" and not (a.photo and a.model): p.error("--photo and --model are needed")
    sys.exit(dict(face=cmd_face, body=cmd_body, sheet=cmd_sheet, picks=cmd_picks)[a.cmd](a))
