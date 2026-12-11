# python run_blender.py hat_lab.py <outdir> : the knight + TF hat alone, cameras set to each ref's angle
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
OUTD = argv[0]
src = open(r"C:\Users\<user>\Documents\psych-chess-anim\build_scene.py", encoding="utf-8").read()
cut = src.index("PROTO = {k: make_proto")
exec(compile(src[:cut], "bs", "exec"))
exec(compile(open(r"C:\Users\<user>\Documents\psych-chess-anim\tf_hat.py", encoding="utf-8").read(), "tf_hat", "exec"))
sc = bpy.context.scene
kn_proto = make_proto("N")
kn = bpy.data.objects.new("kn", kn_proto.data); sc.collection.objects.link(kn)
kn.material_slots[0].link = "OBJECT"; kn.material_slots[0].material = pmat("cy", (0.02, 0.42, 0.72), rough=0.2, coat=0.8)
hat = tf_hat(); hat.parent = kn; hat.location = (0, 0, 0.985 * S)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs["Color"].default_value = (0.02, 0.02, 0.022, 1)
def L(name, loc, power, size):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = power; ld.size = size
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (-Vector(loc) + Vector((0, 0, 1.2))).to_track_quat("-Z", "Y").to_euler()
L("key", (-3, 3, 4), 400, 3); L("fill", (3, 2, 1.5), 120, 3); L("rim", (0, -4, 3), 300, 3)
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = eng; break
    except TypeError:
        pass
sc.render.resolution_x = sc.render.resolution_y = 600
sc.view_settings.view_transform = "AgX"
cd = bpy.data.cameras.new("c"); cd.lens = 85
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
C = Vector((0, 0, 1.22))
# (name, azimuth from the hat's front toward +x in degrees, elevation in degrees)  front = +y
VIEWS = [("fig_front", 0, 6), ("fig_back", 180, 22), ("statue_side", 90, -4), ("icon_3q", -35, 24)]
os.makedirs(OUTD, exist_ok=True)
for name, az, el in VIEWS:
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * 2.7
    cam.location = C + d
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUTD, f"lab_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", name)
