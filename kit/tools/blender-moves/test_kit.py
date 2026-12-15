"""Self-test for jumpshot_kit.py (bpy 5.2.6 module or blender -b -P test_kit.py). Builds a Rigify human, a ball, a
rim empty and a crude skinned torso, runs every function and prints the QA dict."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, addon_utils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("rigify", default_set=True)
import jumpshot_kit as jk

sc = bpy.context.scene
sc.render.fps, sc.frame_start, sc.frame_end = 30, 1, 40
bpy.ops.object.armature_human_metarig_add()
meta = bpy.context.active_object
print("arm scale:", round(jk.fit_metarig(meta, 1.98, 2.12), 3))      # example player: 1.98 m tall, 2.12 m wingspan
bpy.context.view_layer.objects.active = meta
bpy.ops.pose.rigify_generate()
rig = bpy.data.objects["rig"]
meta.hide_set(True)

rim = bpy.data.objects.new("Rim", None); sc.collection.objects.link(rim)
rim.location = (0, -4.5, jk.RIM_H)                       # 4.5 m in front of the shooter (-Y = his front)
bpy.ops.mesh.primitive_uv_sphere_add(radius=jk.BALL_R); ball = bpy.context.active_object; ball.name = "Ball"

# crude torso skinned to the spine so garment + shrinkwrap + clip check have something to bend
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.16, depth=0.6, location=(0, 0.02, 1.25))
body = bpy.context.active_object; body.name = "Body"
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode="OBJECT")
spine = [b for b in ("DEF-spine", "DEF-spine.001", "DEF-spine.002", "DEF-spine.003") if b in rig.pose.bones]
for b in spine:
    body.vertex_groups.new(name=b)
jersey = body.vertex_groups.new(name="jersey")
for v in body.data.vertices:
    z = (body.matrix_world @ v.co).z
    u = max(0.0, min(len(spine) - 1.0, (z - 0.95) / 0.6 * len(spine) - 0.5))   # smooth weights, like real skin
    i = int(u); t = u - i
    body.vertex_groups[spine[i]].add([v.index], 1.0 - t, "REPLACE")
    if i + 1 < len(spine):
        body.vertex_groups[spine[i + 1]].add([v.index], t, "REPLACE")
    jersey.add([v.index], 1.0 if z > 1.05 else 0.0, "REPLACE")
body.modifiers.new("Armature", "ARMATURE").object = rig

# a crude shot: spine leans, shooting hand rises, wrist ready
bpy.context.view_layer.objects.active = rig
pbs = rig.pose.bones
for f, lean, up in ((1, 0, 0.0), (15, 12, 0.35), (25, -8, 0.7), (40, 0, 0.7)):
    for name in ("torso", "chest"):
        if name in pbs:
            pbs[name].rotation_mode = "XYZ"; pbs[name].rotation_euler = (math.radians(lean), 0, 0)
            pbs[name].keyframe_insert("rotation_euler", frame=f)
    pbs["hand_ik.R"].location = (0, 0, 0)
    pbs["hand_ik.R"].location = (-0.15 * up, 0, up)
    pbs["hand_ik.R"].keyframe_insert("location", frame=f)

print("aim:", jk.aim_at_target(rig, rim, keys=[(1, 0.0), (8, 1.0), (40, 1.0)]))
print("curl sign:", jk.finger_peel(rig, "R", f_release=25))
sc.frame_set(22)
c, n, y = jk.palm_frame(rig, "R")
side = (Vector((1, 0, 0)))                                # guide palm faces the shooter's right (toward ball side)
for fk in (15, 22, 26):   # keys either side so the guide arm doesn't snap
    sc.frame_set(fk); c, n, y = jk.palm_frame(rig, "R")
    jk.place_hand(rig, "L", c + n * jk.BALL_R - side * jk.BALL_R, side, Vector((0, 0, 1)), frame=fk)
jk.ball_from_hand(rig, ball, "R", 10, 25, rim, launch_deg=50, roll=[(10, 0.0), (25, 0.08)])
sc.frame_set(25); c, n, y = jk.palm_frame(rig, "R")
rolled = (ball.matrix_world.translation - (c + n * jk.BALL_R)).dot(y)
assert abs(rolled - 0.08) < 1e-3, rolled               # the ball sits 8 cm toward the fingers at the last touch
print("roll at release:", round(rolled, 3))
print("ball:", jk.ball_from_hand(rig, ball, "R", 10, 25, rim, launch_deg=50))
jk.guide_hand_release(rig, 25)
sc.frame_set(22); print("ball vs head at set:", [round(x, 3) for x in jk.ball_in_head_frame(rig, ball)])
g = jk.make_garment(body, rig, "jersey", "Jersey")
sc.frame_set(25); sw = g.modifiers["KeepOutside"]
sw.show_viewport = False; off = jk.inside_fraction(body, g); sw.show_viewport = True
print("jersey inside at f25 without/with Shrinkwrap:", round(off, 3), round(jk.inside_fraction(body, g), 3))
qa = jk.qa_report(rig, ball, rim, f_from=10, f_release=25, body=body, garments=["Jersey"], frames=range(1, 41),
                  ref_ball_head={22: (0.05, 0.15, 0.25)}, ref_frames={"pickup": 0, "release": 21})
prop = jk.check_proportions(rig, {"height_m": 1.98, "wingspan_m": 2.12})
print("proportions:", prop)
mc = jk.move_checks(rig, ball, dict(pickup=10, set=22, feet_off=20, release=25, landing=35),
                    dict(set_up_cm=(10, 40), set_forward_cm=(0, 30), knee_locked_s=(None, 0.1),
                         feet_width_release_cm=(10, 40), feet_stagger_release_cm=(None, 15),
                         follow_hold_s=(0.2, 0.6)))
print("move_checks:", mc)   # the test legs never bend, so knee_locked_s fails on purpose
os.makedirs("/tmp/bt/work", exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath="/tmp/bt/work/test_kit.blend")
print("TEST_DONE", "FAILS:", qa["fail"])
