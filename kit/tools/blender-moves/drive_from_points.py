"""drive_from_points.py: put triangulated 3D joints (Pose2Sim .trc, anipose .csv-like arrays, or our
triangulate_court.py JSON) onto a Rigify rig in Blender, then hand over to jumpshot_kit for hands, ball, head, clothes.

  import drive_from_points as dp
  pts, fps = dp.load_trc("p2s_filt_butterworth.trc")          # Pose2Sim output (Y-up, converted to Blender Z-up)
  # or pts, fps = dp.load_court_json("shot_3d.json")          # triangulate_court.py output (already Z-up)
  emp = dp.make_empties(pts, fps, start_frame=1)
  dp.size_rig(rig, pts)                                        # scale the rig to the player's real size
  dp.drive_rig(rig, emp)                                       # IK hands/feet/poles + hips + head to the points
  dp.bake(rig, 1, len(pts))                                    # optional: bake to keys, drop the constraints

Joint names follow Pose2Sim's HALPE_26 / Body_with_feet (RWrist, LAnkle, Hip, Head, Neck, RElbow, RKnee ...).
Tested 15 Dec 2026 on bpy 5.2.6 with Pose2Sim's real 4-camera demo (recipes/test_drive.py)."""
import bpy
from mathutils import Vector

MAP = {  # Rigify control <- point (Copy Location); poles <- elbows/knees
    "hand_ik.R": "RWrist", "hand_ik.L": "LWrist", "foot_ik.R": "RAnkle", "foot_ik.L": "LAnkle", "torso": "Hip",
    "upper_arm_ik_target.R": "RElbow", "upper_arm_ik_target.L": "LElbow",
    "thigh_ik_target.R": "RKnee", "thigh_ik_target.L": "LKnee",
}


def load_trc(path, yup=True):
    """Pose2Sim .trc -> [{name: Vector}], fps. Pose2Sim writes Y-up (OpenSim); Blender is Z-up: (x, y, z) -> (x, -z, y)."""
    lines = open(path).read().splitlines()
    fps = float(lines[2].split("\t")[0])
    names = [n for n in lines[3].split("\t")[2:] if n.strip()]
    out = []
    for ln in lines[5:]:
        v = ln.split("\t")
        if len(v) < 3 or not v[0].strip():
            continue
        xs = [float(x) if x.strip() else float("nan") for x in v[2:2 + 3 * len(names)]]
        fr = {}
        for i, n in enumerate(names):
            x, y, z = xs[3 * i:3 * i + 3]
            fr[n] = Vector((x, -z, y)) if yup else Vector((x, y, z))
        out.append(fr)
    return out, fps


def load_court_json(path):
    import json
    d = json.load(open(path))
    frames = [d["frames"][k] for k in sorted(d["frames"], key=int)]
    return [{n: Vector(v[:3]) for n, v in f.items()} for f in frames], d["fps"]


def make_empties(pts, fps, start_frame=1, coll_name="mocap_points"):
    sc = bpy.context.scene
    sc.render.fps = int(round(fps))
    col = bpy.data.collections.get(coll_name) or bpy.data.collections.new(coll_name)
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    emp = {}
    for n in pts[0]:
        e = bpy.data.objects.new("pt_" + n, None)
        e.empty_display_size = 0.04
        col.objects.link(e)
        emp[n] = e
    for i, fr in enumerate(pts):
        for n, p in fr.items():
            if n in emp and p.x == p.x:   # skip NaN
                emp[n].location = p
                emp[n].keyframe_insert("location", frame=start_frame + i)
    return emp


def size_rig(rig, pts):
    """Uniform scale so the rig's rest hip-to-head height matches the median measured one (his real size)."""
    import statistics
    meas = statistics.median((f["Head"] - f["Hip"]).length for f in pts if "Head" in f and "Hip" in f
                             and f["Head"].x == f["Head"].x and f["Hip"].x == f["Hip"].x)
    b = rig.data.bones
    hip = (b["torso"].head_local if "torso" in b else b["hips"].head_local)
    head = b["head"].tail_local if "head" in b else b["ORG-spine.006"].tail_local
    rest = (head - hip).length * rig.scale.z
    rig.scale *= meas / rest
    bpy.context.view_layer.update()
    return meas / rest


def drive_rig(rig, emp, mapping=MAP, head_point="Head"):
    for pbn in rig.pose.bones.keys():           # IK on, pole vectors on
        pb = rig.pose.bones[pbn]
        if pb.get("IK_FK") is not None:
            pb["IK_FK"] = 0.0
        if pb.get("pole_vector") is not None:
            pb["pole_vector"] = True
    for ctrl, pt in mapping.items():
        if ctrl in rig.pose.bones and pt in emp:
            c = rig.pose.bones[ctrl].constraints.new("COPY_LOCATION")
            c.name, c.target = "mocap", emp[pt]
    if "head" in rig.pose.bones and head_point in emp:
        c = rig.pose.bones["head"].constraints.new("DAMPED_TRACK")   # rough head from the points; jumpshot_kit's
        c.name, c.target, c.influence = "mocap_head", emp[head_point], 0.0   # rim aim replaces it from the pickup
    bpy.context.view_layer.update()


def bake(rig, f0, f1):
    """Bake the constrained controls to keys (visual transform) and remove the mocap constraints."""
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    with bpy.context.temp_override(active_object=rig, object=rig, selected_objects=[rig]):
        bpy.ops.object.mode_set(mode="POSE")
        for pb in rig.pose.bones:
            want = any(c.name.startswith("mocap") for c in pb.constraints)
            if hasattr(pb, "select"):      # Blender 5: selection lives on the pose bone
                pb.select = want
            else:
                pb.bone.select = want
        bpy.ops.nla.bake(frame_start=f0, frame_end=f1, only_selected=True, visual_keying=True,
                         clear_constraints=True, bake_types={"POSE"})
        bpy.ops.object.mode_set(mode="OBJECT")


def follow_error_cm(rig, emp, frames, pairs=(("DEF-hand.R", "RWrist"), ("DEF-hand.L", "LWrist"),
                                              ("DEF-foot.R", "RAnkle"), ("DEF-foot.L", "LAnkle"))):
    """How far the rig's wrists/ankles sit from the measured points (head of the bone), worst over frames."""
    sc, worst = bpy.context.scene, 0.0
    for f in frames:
        sc.frame_set(f)
        for b, p in pairs:
            if b in rig.pose.bones and p in emp:
                w = rig.matrix_world @ rig.pose.bones[b].head
                worst = max(worst, (w - emp[p].matrix_world.translation).length)
    return round(worst * 100, 1)
