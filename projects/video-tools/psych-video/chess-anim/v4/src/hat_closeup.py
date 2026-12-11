# python run_blender.py hat_closeup.py <blend> <outdir>  - 3 close views of the knight + hat at 18 s
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
sc = bpy.context.scene
sc.frame_set(int(18 * 30) + 1)
kn = bpy.data.objects["OCTOPUS_KNIGHT"]
c = kn.matrix_world.translation + Vector((0, 0, 1.15))
cd = bpy.data.cameras.new("cc"); cd.lens = 70
cc = bpy.data.objects.new("cc", cd); sc.collection.objects.link(cc)
sc.camera = cc
sc.render.use_motion_blur = False
os.makedirs(argv[1], exist_ok=True)
for name, d in (("side", (1, 0.35, 0.35)), ("front", (0.25, -1, 0.3)), ("back3q", (-0.7, 0.8, 0.5))):
    v = Vector(d).normalized() * 3.2
    cc.location = c + v
    cc.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(argv[1], f"hat_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", name)
