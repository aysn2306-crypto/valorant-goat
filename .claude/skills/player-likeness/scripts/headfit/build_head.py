"""Step 3: the fitted head as a clean clay model, with pictures at the same camera angles as chosen photos.
  python build_head.py PREFIX OUT.blend [PHOTO_NAME ...]
PREFIX is the fit's out_prefix. For each photo name (file name, no ending) it renders the head through that photo's own camera and puts it
beside the photo in OUT_<name>.jpg. Vertex numbers are MPFB's own, so the shape also drops onto an MPFB human (same order, same UVs)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import mathutils
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from head_mesh import Basis, fitted
prefix, out = sys.argv[1:3]
B = Basis()
co = fitted(B, prefix + "_fit.json")
body, eyes = set(B.body.tolist()), set(B.vg["helper-l-eye"].tolist()) | set(B.vg["helper-r-eye"].tolist())
eye_z = co[sorted(eyes), 2].mean()
faces, mat = [], []
for f in B.faces():
    f = f.tolist()
    if co[f, 2].min() < eye_z - 0.28:
        continue
    if set(f) <= body or set(f) <= eyes:
        faces.append(f)
        mat.append(int(f[0] in eyes))
used = np.unique(np.concatenate(faces))
new = {int(v): k for k, v in enumerate(used)}
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("head")
me.from_pydata(co[used].tolist(), [], [[new[v] for v in f] for f in faces])
at = me.attributes.new("mpfb_index", "INT", "POINT")
at.data.foreach_set("value", used.astype(np.int32))
ob = bpy.data.objects.new("head", me)
sc = bpy.context.scene
sc.collection.objects.link(ob)
for name, colour, rough in (("clay", (0.45, 0.33, 0.26, 1), 0.6), ("eye", (0.75, 0.75, 0.75, 1), 0.3)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = colour, rough
    me.materials.append(m)
me.polygons.foreach_set("material_index", mat)
me.polygons.foreach_set("use_smooth", [True] * len(faces))
w = bpy.data.worlds.new("w")
sc.world, w.use_nodes = w, True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.4, 0.41, 0.43, 1)
sc.render.engine, sc.cycles.samples, sc.cycles.device = "CYCLES", 24, "CPU"
sc.render.resolution_x = sc.render.resolution_y = 700
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle, sun.rotation_euler = 2.5, 0.4, (0.9, 0.0, 0.5)
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"                      # the fit uses a far-away camera for every photo
sc.collection.objects.link(cam)
sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
fit = json.load(open(prefix + "_fit.json"))
R0 = np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]], float)
mid = np.array([0, co[sorted(eyes), 1].mean() + 0.05, eye_z - 0.01])
for want in sys.argv[3:]:
    import cv2
    c = next(c for c in fit["cams"] if os.path.splitext(os.path.basename(c["file"]))[0] == want)
    v = np.array(c["cam"])
    R = Rot.from_rotvec(v[:3]).as_matrix() @ R0  # rows: right, up, into the picture
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = R[0], R[1], -R[2], mid - 2 * R[2]
    cam.matrix_world = mathutils.Matrix(M.tolist())
    span = 0.34
    cam.data.ortho_scale = span
    tmp = os.path.splitext(out)[0] + "_" + want
    sc.render.filepath = os.path.abspath(tmp + ".png")
    bpy.ops.render.render(write_still=True)
    X, half = R @ mid, span / 2 * v[3]
    cx, cy = v[3] * X[0] + v[4], -v[3] * X[1] + v[5]
    T = np.array([[350 / half, 0, 350 - cx * 350 / half], [0, 350 / half, 350 - cy * 350 / half]])
    photo = cv2.warpAffine(cv2.imread(c["file"]), T, (700, 700), flags=cv2.INTER_AREA)
    render = cv2.imread(tmp + ".png")
    cv2.imwrite(tmp + ".jpg", np.hstack([photo, render, cv2.addWeighted(photo, 0.5, render, 0.5, 0)]))
    os.remove(tmp + ".png")
print("SAVED", out)
