"""Test: Pose2Sim's real 4-camera demo result (data/pose2sim_demo_filt.trc, made 15 Dec by running Pose2Sim on its
Demo_SinglePerson, BSD-3) onto a Rigify rig. Usage: python test_drive.py data/pose2sim_demo_filt.trc"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, addon_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("rigify", default_set=True)
import drive_from_points as dp
bpy.ops.object.armature_human_metarig_add()
bpy.ops.pose.rigify_generate()
rig = bpy.data.objects["rig"]
pts, fps = dp.load_trc(sys.argv[1])
emp = dp.make_empties(pts, fps)
print("scale:", round(dp.size_rig(rig, pts), 3))
dp.drive_rig(rig, emp)
print("follow error before bake (cm):", dp.follow_error_cm(rig, emp, range(1, len(pts) + 1, 4)))
dp.bake(rig, 1, len(pts))
print("follow error after bake (cm):", dp.follow_error_cm(rig, emp, range(1, len(pts) + 1, 4)))
print("DRIVE_DONE")
sc = bpy.context.scene
for f in (1, 48, 96):
    sc.frame_set(f)
    print("frame", f, "R wrist", [round(x, 2) for x in rig.matrix_world @ rig.pose.bones["DEF-hand.R"].head],
          "point", [round(x, 2) for x in emp["RWrist"].matrix_world.translation])
