import sys
from pathlib import Path

import bpy  # Initialize embedded Blender before scene_kit imports bmesh.
import scene_kit as sk

from rig import animate, ball_keys, configure, create, jk

out = Path(sys.argv[1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end, sc.render.fps = 145, 444, 60
configure()
rig = create()
pts = animate(rig, out)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=jk.BALL_R)
ball = bpy.context.object
ball.name = "ball"
ball.data.materials.append(sk.ball_mat(hexcol="#df6221"))
rim = bpy.data.objects.new("Target", None)
sc.collection.objects.link(rim)
rim.location = (0, 0, 3.048)
bpy.context.view_layer.update()
ball_keys(rig, ball, rim, pts)
if len(sys.argv) > 2:
    from audit import inspect_take

    inspect_take(rig, ball, rim, out, False)
else:
    from design import finish

    finish(sc, rig, pts)
    sc.frame_set(290)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "curry_three.blend"), compress=True)
