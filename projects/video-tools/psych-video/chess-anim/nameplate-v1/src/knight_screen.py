# Where the knight's head is on screen, every frame (for 2D overlays such as the "BLG Knight" nameplate).
# python run_blender.py knight_screen.py <in.blend> <out.json>
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
sc = bpy.context.scene
cam = sc.camera
kn = bpy.data.objects["OCTOPUS_KNIGHT"]
dg = bpy.context.evaluated_depsgraph_get()
out = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    ke = kn.evaluated_get(dg)
    pts = [ke.matrix_world @ Vector(c) for c in ke.bound_box]
    top = max(p.z for p in pts)
    c = ke.matrix_world.translation
    head = Vector((c.x, c.y, top))
    base = Vector((c.x, c.y, min(p.z for p in pts)))
    h = world_to_camera_view(sc, cam, head)
    b = world_to_camera_view(sc, cam, base)
    out[f] = {"x": h.x, "y": 1 - h.y, "by": 1 - b.y, "z": h.z}
json.dump({"fps": sc.render.fps, "frames": out}, open(argv[1], "w"))
print("WROTE", argv[1], len(out))
