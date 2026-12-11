# python run_blender.py render_frames_noblur.py <blend> <outdir> <f,f,...> : re-render cut frames without motion blur
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
sc = bpy.context.scene
sc.render.use_motion_blur = False
for f in [int(x) for x in argv[2].split(",")]:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(argv[1], f"f_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", f)
