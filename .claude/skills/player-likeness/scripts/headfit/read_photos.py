"""Step 1 of the head fit: read every photo. Finds the 478 face points, cuts out skin and hair, and writes the photo list the fit needs.
  python read_photos.py PHOTO_DIR OUT_DIR
OUT_DIR gets points.json, seg/, faces/ (numbered faces, to look at) and photos.json. Then open faces/ and edit photos.json:
  "face": 1          when face 0 is somebody else (0 to 3)
  "use_mouth": false when he smiles or talks (set for you when the smile score is high)
  "beard"            "none", "thin" or "full"; a full beard is trusted least for the chin
  "silmin"           lowest part of the outline that is skin: "chin", "mouth" (goatee) or "nose" (full beard)
  "nosil": true      when a hand, ball or another player touches the outline
and take out blurred photos, game faces and other years. Tools: MediaPipe Face Landmarker and selfie segmenter (Apache 2.0)."""
import glob, json, os, sys
import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
MODELS = os.environ.get("LIKENESS_MODELS", "/tmp/pl/models")
src, out = sys.argv[1:3]
for d in ("seg", "faces"):
    os.makedirs(os.path.join(out, d), exist_ok=True)
FACE = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=mpt.BaseOptions(model_asset_path=MODELS + "/face_landmarker.task"), output_face_blendshapes=True, num_faces=6,
    min_face_detection_confidence=0.3, min_face_presence_confidence=0.3))
SEG = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=mpt.BaseOptions(model_asset_path=MODELS + "/selfie_multiclass.tflite"), output_category_mask=False, output_confidence_masks=True))


def to_mp(bgr):
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)))


def detect(bgr, x0, y0, x1, y1):
    c = bgr[y0:y1, x0:x1]
    h, w = c.shape[:2]
    if min(h, w) < 16:
        return []
    f = 640 / max(h, w)
    r = FACE.detect(to_mp(cv2.resize(c, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC)))
    return [(np.array([[p.x * w + x0, p.y * h + y0, p.z * w] for p in lm]), {b.category_name: float(b.score) for b in bs})
            for lm, bs in zip(r.face_landmarks, r.face_blendshapes)]


def find_faces(bgr):
    """Whole picture and overlapping tiles, so small faces are found; then each face again in a tight crop, so all are read at one size."""
    H, W = bgr.shape[:2]
    spots = []
    for div in (1, 2, 3.5, 6):
        t = int(max(H, W) / div)
        for y in range(0, max(1, H - t // 2), max(1, t // 2)):
            for x in range(0, max(1, W - t // 2), max(1, t // 2)):
                for P, _ in detect(bgr, x, y, min(W, x + t), min(H, y + t)):
                    a, b = P[:, :2].min(0), P[:, :2].max(0)
                    c, s = (a + b) / 2, (b - a).max()
                    if not any(np.linalg.norm(c - c2) < 0.4 * max(s, s2) for c2, s2 in spots):
                        spots.append((c, s))
    faces = []
    for c, s in spots:
        r = s * 1.05
        got = detect(bgr, int(max(0, c[0] - r)), int(max(0, c[1] - r)), int(min(W, c[0] + r)), int(min(H, c[1] + r)))
        if not got:
            continue
        P, bs = min(got, key=lambda g: np.linalg.norm(g[0][:, :2].mean(0) - c))
        if not any(np.linalg.norm(np.array(g["pts"])[:, :2].mean(0) - P[:, :2].mean(0)) < 0.25 * s for g in faces):
            faces.append(dict(pts=P.tolist(), blend=bs))
    return sorted(faces, key=lambda f: -np.prod(np.ptp(np.array(f["pts"])[:, :2], axis=0)))


def segment(bgr, pts, name):
    H, W = bgr.shape[:2]
    c, r = pts.mean(0), 1.6 * np.ptp(pts, axis=0).max()
    x0, y0, x1, y1 = int(max(0, c[0] - r)), int(max(0, c[1] - 1.1 * r)), int(min(W, c[0] + r)), int(min(H, c[1] + 0.9 * r))
    masks = SEG.segment(to_mp(bgr[y0:y1, x0:x1])).confidence_masks
    cls = np.argmax(np.stack([cv2.resize(np.ascontiguousarray(m.numpy_view()), (x1 - x0, y1 - y0)) for m in masks], -1), -1)
    full = np.zeros((H, W), np.uint8)
    full[y0:y1, x0:x1] = cls                     # 0 background, 1 hair, 2 body skin, 3 face skin, 4 clothes, 5 other
    cv2.imwrite(os.path.join(out, "seg", name + "_seg.png"), full)
    json.dump(dict(box=[x0, y0, x1, y1]), open(os.path.join(out, "seg", name + "_seg.json"), "w"))


points, listing = {}, []
for path in sorted(p for e in ("jpg", "jpeg", "png", "webp") for p in glob.glob(os.path.join(os.path.abspath(src), "*." + e))):
    name, bgr = os.path.splitext(os.path.basename(path))[0], cv2.imread(path)
    faces = find_faces(bgr)
    points[path] = dict(faces=faces)
    pic = bgr.copy()
    for k, f in enumerate(faces):
        P = np.array(f["pts"])[:, :2]
        a, b = P.min(0).astype(int), P.max(0).astype(int)
        cv2.rectangle(pic, a.tolist(), b.tolist(), (0, 255, 255), 2)
        cv2.putText(pic, str(k), (int(a[0]), int(a[1]) - 5), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    cv2.imwrite(os.path.join(out, "faces", name + ".jpg"), pic)
    if not faces:
        print(name, "NO FACE FOUND, left out")
        continue
    for k, f in enumerate(faces[:4]):
        segment(bgr, np.array(f["pts"])[:, :2], "%s_%d" % (name, k))
    P, bs = np.array(faces[0]["pts"])[:, :2], faces[0]["blend"]
    smile = (bs.get("mouthSmileLeft", 0) + bs.get("mouthSmileRight", 0)) / 2
    listing.append(dict(file=path, lm=os.path.join(os.path.abspath(out), "points.json"), face=0,
                        use_mouth=bool(smile < 0.3 and bs.get("jawOpen", 0) < 0.15), beard="thin", silmin="chin", w=1.0, nosil=False))
    print(name, len(faces), "face(s), height", round(float(np.ptp(P[:, 1]))), "px, smile %.2f" % smile, flush=True)
json.dump(points, open(os.path.join(out, "points.json"), "w"))
json.dump(listing, open(os.path.join(out, "photos.json"), "w"), indent=1)
print(len(listing), "photos listed. Look at", os.path.join(out, "faces"), "then edit photos.json")
