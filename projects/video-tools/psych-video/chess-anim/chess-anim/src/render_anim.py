# python run_blender.py render_anim.py <blend> <outdir>
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
sc = bpy.context.scene
sc.render.filepath = os.path.join(argv[1], "f_")
bpy.ops.render.render(animation=True)
print("DONE", sc.frame_start, sc.frame_end)
