# python run_blender.py render_stills.py <blend> <outdir> <sec,sec,...>
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
blend, outdir, secs = argv[0], argv[1], [float(s) for s in argv[2].split(",")]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
os.makedirs(outdir, exist_ok=True)
for s in secs:
    f = int(round(s * sc.render.fps)) + 1
    sc.frame_set(f)
    sc.render.filepath = os.path.join(outdir, f"still_{s:05.1f}s.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", sc.render.filepath)
