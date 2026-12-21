import sys
import time
from pathlib import Path

import bpy

out = Path(sys.argv[1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(out / "curry_three.blend"))
sc = bpy.context.scene
for request in sys.argv[2:]:
    cam, subset = request.split("=")
    sc.camera = bpy.data.objects[cam]
    w, h = (768, 432) if cam == "Broadcast" else (464, 522)
    sc.render.resolution_x = w
    sc.render.resolution_y = h
    folder = out / "frames" / cam
    folder.mkdir(exist_ok=True, parents=True)
    frames = range(*map(int, subset.split(":"))) if ":" in subset else list(map(int, subset.split(",")))
    for f in frames:
        dest = folder / f"{f:04d}.png"
        if dest.exists():
            continue
        ts = time.time()
        sc.frame_set(f)
        sc.render.filepath = str(dest)
        bpy.ops.render.render(write_still=True)
        print("FRAME", cam, f, round(time.time() - ts, 3), flush=True)
