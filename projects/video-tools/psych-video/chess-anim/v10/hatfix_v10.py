# v10 hat fix: crown reaches lower + wider at the bottom, plus a dark filler disc inside the brim, so no blue shows.
# python run_blender.py hatfix_v10.py <in.blend> <out.blend> [r0 z0 r1]
import bpy, bmesh, math, sys
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
S = 1.12
r0, z0, r1 = (float(argv[2]), float(argv[3]), float(argv[4])) if len(argv) > 4 else (0.145, -0.07, 0.140)
def lathe_mesh(name, prof, seg=96):
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * S * math.cos(2 * math.pi * i / seg), r * S * math.sin(2 * math.pi * i / seg), z * S)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    for v in me.vertices: v.co.x *= 1.12
    return me
crown = bpy.data.objects["tf_crown"]
HAT = crown.data.materials[0]
me = lathe_mesh("tf_crown_v10", [(r0, z0), (r1, 0.03), (0.13, 0.16), (0.123, 0.26), (0.115, 0.285), (0.098, 0.293), (0.05, 0.29), (0.001, 0.288)])
me.materials.append(HAT)
crown.data = me
FILL = len(argv) > 5 and argv[5] == "1"
fme = lathe_mesh("tf_filler", [(0.15, -0.07), (0.15, 0.02)], seg=96)
fme.materials.append(HAT)
fill = bpy.data.objects.new("tf_filler", fme)
if FILL: bpy.context.collection.objects.link(fill)
fill.parent = crown.parent; fill.matrix_parent_inverse = crown.matrix_parent_inverse.copy()
fill.location = crown.location; fill.rotation_euler = crown.rotation_euler; fill.scale = crown.scale
bpy.ops.wm.save_as_mainfile(filepath=argv[1])
print("SAVED", argv[1], r0, z0, r1)
