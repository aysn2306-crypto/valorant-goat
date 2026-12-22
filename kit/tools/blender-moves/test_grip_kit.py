"""Self-test for grip_kit.py (bpy 5.2.6 module or blender -b -P test_grip_kit.py).

Builds a Rigify human, puts a ball in front of the chest, puts both hands on its sides the way a shooter catches
it (fingers up), closes both hands, and checks that no finger segment is inside the ball and that the finger pads
end on it. Then a second hold with the shooting hand under and behind the ball (set point). Prints
GRIP_TEST PASS or exits 1."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, addon_utils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("rigify", default_set=True)
import jumpshot_kit as jk
import grip_kit as gk

bpy.ops.object.armature_human_metarig_add()
meta = bpy.context.active_object
jk.fit_metarig(meta, 1.88, 1.92)
bpy.context.view_layer.objects.active = meta
bpy.ops.pose.rigify_generate()
rig = bpy.data.objects["rig"]
meta.hide_set(True)
for s in "LR":
    rig.pose.bones["upper_arm_parent." + s]["IK_Stretch"] = 0.0     # arms never stretch to reach the ball
radii = {f: [0.009, 0.008, 0.007] for f in gk.FINGERS}               # no mesh here: typical finger thickness
fails = []


def check(tag, gaps, touching):
    ok, notes = gk.check_grip(gaps, touching=touching, tol=0.003)
    print(tag, "ok" if ok else "FAIL", notes)
    for f, g in gaps.items():
        print("   ", tag, f, " ".join("%.1f" % (v * 1000) for v in g), "mm")
    if not ok:
        fails.append(tag)


# 1. catch: hands on the sides, fingers up
C = Vector((0.0, -0.38, 1.20))
gk.hand_on_ball(rig, "R", C, Vector((-1, 0.15, -0.3)), Vector((0, -0.3, 1)), 1)
gk.hand_on_ball(rig, "L", C, Vector((1, 0.1, 0.0)), Vector((0, -0.2, 1)), 1)
gR = gk.grip(rig, "R", C, 1, radii, spread={"index": -12, "ring": 6, "pinky": 14}, thumb_base=(10, 25))
gL = gk.grip(rig, "L", C, 1, radii, spread={"index": 12, "ring": -6, "pinky": -14}, thumb_base=(10, -25))
check("catch R", gR, ("index", "middle", "ring"))
check("catch L", gL, ("index", "middle", "ring"))

# 2. set point: shooting hand under and behind the ball, fingers up toward the rim; guide hand on the left side
C2 = Vector((-0.08, -0.22, 1.95))
gk.hand_on_ball(rig, "R", C2, Vector((-0.2, 0.75, -0.65)), Vector((0, -0.5, 1)), 2)
gk.hand_on_ball(rig, "L", C2, Vector((1, 0.05, 0.1)), Vector((0, -0.1, 1)), 2)
gR2 = gk.grip(rig, "R", C2, 2, radii, spread={"index": -10, "ring": 5, "pinky": 12}, thumb_base=(10, 30))
gL2 = gk.grip(rig, "L", C2, 2, radii, spread={"index": 10, "ring": -5, "pinky": -12}, free=("thumb",))
check("set R", gR2, ("index", "middle", "ring"))
check("set L", gL2, ("index", "middle"))

# 2b. the thumb's pad, not its edge, on the ball
a, g = gk.flat_thumb(rig, "R", C2, 2, radii)
print("flat thumb R: pad off the ball", [round(x) for x in a], "deg, gaps", [round(x * 1000, 1) for x in g], "mm")
if a[2] > 15 or g[2] > .003 or min(g) < -.001:
    fails.append("flat thumb R")

# 3. keys landed on the FK controls (the grip is animation, not a one-off pose)
def fcurve_paths(obj):
    act = obj.animation_data.action if obj.animation_data else None
    if act is None:
        return set()
    if hasattr(act, "fcurves"):
        return {f.data_path for f in act.fcurves}
    paths = set()                       # Blender 5 layered actions
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                paths |= {f.data_path for f in bag.fcurves}
    return paths


if not any("f_index.02.R" in p for p in fcurve_paths(rig)):
    fails.append("no finger keys")
    print("FAIL: no keys on the finger controls")

if fails:
    print("GRIP_TEST FAIL", fails)
    sys.exit(1)
print("GRIP_TEST PASS")
