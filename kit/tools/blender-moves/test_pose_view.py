"""Proof that pose_match_view sees a wrong pose through one camera: a posed Rigify rig is marked through a side-on
camera (those marks stand in for the real frame), the same pose passes, and the pose with the legs straightened and
one arm left out fails on the knees and that arm. Run: python test_pose_view.py  (exit 1 if a fault is missed)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, addon_utils
from mathutils import Vector
addon_utils.enable("rigify", default_set=True)
import jumpshot_kit as jk

bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("rigify", default_set=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 3
bpy.ops.object.armature_human_metarig_add()
meta = bpy.context.active_object
jk.fit_metarig(meta, 1.98, 2.12)
bpy.context.view_layer.objects.active = meta
bpy.ops.pose.rigify_generate()
rig = bpy.data.objects["rig"]
for pb in rig.pose.bones:
    if pb.get("IK_FK") is not None:
        pb["IK_FK"] = 0.0


def key(name, frame, offset):
    pb = rig.pose.bones[name]
    sc.frame_set(frame)
    pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    m = pb.matrix.copy()
    m.translation = rig.data.bones[name].matrix_local.translation + Vector(offset)
    pb.matrix = m
    pb.keyframe_insert("location", frame=frame)


for f in (1, 2):                                    # 1 = the "real" pose, 2 = the same pose again
    key("torso", f, (0, 0, -0.22))
    key("hand_ik.R", f, (0.3, -0.25, 0.2))
key("torso", 3, (0, 0, 0))                          # 3 = a wrong pose: standing straight, right arm left out
key("hand_ik.R", 3, (0, 0, 0))

# a camera 20 m to his side, 3 m up, looking at his hips: x right in the picture = his forward (-y)
f_px, cam = 2000.0, Vector((-20.0, 0.0, 3.0))
z = (Vector((0, 0, 1.0)) - cam).normalized()
x = Vector((0, -1, 0)); x = (x - x.dot(z) * z).normalized()
y = z.cross(x)
P = []
for r, (a, c0) in enumerate(((x, 960.0), (y, 540.0), (z, 0.0))):
    row = [(f_px * a[i] if r < 2 else 0.0) + c0 * z[i] if r < 2 else z[i] for i in range(3)]
    t = -sum(row[i] * cam[i] for i in range(3))
    P.append(row + [t])

sc.frame_set(1)
real = {"shot": jk.project_points(jk.rig_points(rig), P)}
same = jk.pose_match_view(rig, real, {"shot": 2}, P)
wrong = jk.pose_match_view(rig, real, {"shot": 3}, P)
missing = jk.pose_match_view(rig, real, {}, P)
ok = True
if same["fail"]:
    ok = False; print("the same pose should pass:", same["fail"])
for need in ("R_elbow", "L_knee"):
    if not any(need in line for line in wrong["fail"]):
        ok = False; print("the wrong pose should fail on", need, wrong["fail"])
if not missing["fail"]:
    ok = False; print("an event with no animation frame should fail")
prop = jk.rig_proportions(rig)
if not (2.3 < prop["reach_up_m"] < 2.8):
    ok = False; print("reach_up_m looks wrong:", prop)
print("angles in the picture, real pose:", jk.picture_angles(real["shot"]))
print("POSE_VIEW_TEST", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
