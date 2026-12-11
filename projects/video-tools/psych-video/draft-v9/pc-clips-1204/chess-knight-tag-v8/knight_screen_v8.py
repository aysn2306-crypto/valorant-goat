# Like knight_screen.py, but "y" = highest on-screen point of the knight AND its visible children (TF hat etc.),
# taken from all 8 projected bounding-box corners, so a tag above it clears the hat.
# python run_blender.py knight_screen_v8.py <in.blend> <out.json>
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
sc = bpy.context.scene
cam = sc.camera
kn = bpy.data.objects["OCTOPUS_KNIGHT"]
parts = [kn] + [c for c in kn.children_recursive if c.type in ("MESH", "CURVE") and not c.name.startswith(("badge", "band", "tf_piping"))]
out = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    ys, hat = [], 0
    for o in parts:
        oe = o.evaluated_get(dg)
        if oe.hide_render or oe.matrix_world.to_scale().length < 1e-3:
            continue
        wp = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        top = Vector((sum(v.x for v in wp) / 8, sum(v.y for v in wp) / 8, max(v.z for v in wp)))
        p = world_to_camera_view(sc, cam, top)
        if p.z > 0:
            ys.append(1 - p.y)
        if o is not kn:
            hat = 1
    ke = kn.evaluated_get(dg)
    c = ke.matrix_world.translation
    pts = [ke.matrix_world @ Vector(v) for v in ke.bound_box]
    h = world_to_camera_view(sc, cam, Vector((c.x, c.y, max(p.z for p in pts))))
    out[f] = {"x": h.x, "y": min(ys) if ys else 1 - h.y, "z": h.z, "hat": hat}
json.dump({"fps": sc.render.fps, "frames": out}, open(argv[1], "w"))
print("WROTE", argv[1], len(out))
