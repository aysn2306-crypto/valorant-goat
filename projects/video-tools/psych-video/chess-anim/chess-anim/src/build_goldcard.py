# Option B: the knight "throws a gold card" that flies into the lens (match cut into game 4 footage).
# python run_blender.py build_goldcard.py <in.blend> <out.blend>
# Original design: a plain gold playing card with a diamond pip (no Riot art or logos).
import bpy, bmesh, math, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
sc = bpy.context.scene
FPS = sc.render.fps
def sec(s):
    return int(round(s * FPS)) + 1
T0, T_HOVER, T_HIT = 22.0, 23.0, 24.0
sc.frame_end = sec(24.6)
cam = sc.camera
kn = bpy.data.objects["OCTOPUS_KNIGHT"]
sc.frame_set(sec(T0))
kpos = kn.matrix_world.translation.copy()

# card: rounded rectangle, thin slab
W, H, R, T = 0.42, 0.62, 0.06, 0.012
bm = bmesh.new()
pts = []
for cx, cy, a0 in ((W / 2 - R, H / 2 - R, 0), (-W / 2 + R, H / 2 - R, 90), (-W / 2 + R, -H / 2 + R, 180), (W / 2 - R, -H / 2 + R, 270)):
    for i in range(7):
        a = math.radians(a0 + i * 15)
        pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
vs = [bm.verts.new((x, y, -T / 2)) for x, y in pts]
f = bm.faces.new(vs)
ext = bmesh.ops.extrude_face_region(bm, geom=[f])
bmesh.ops.translate(bm, verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, T))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("card"); bm.to_mesh(me); bm.free()
card = bpy.data.objects.new("gold_card", me)
sc.collection.objects.link(card)
m = bpy.data.materials.new("card_gold"); m.use_nodes = True
b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (1.0, 0.68, 0.22, 1)
b.inputs["Metallic"].default_value = 1.0
b.inputs["Roughness"].default_value = 0.22
b.inputs["Emission Color"].default_value = (1.0, 0.42, 0.04, 1)
es = b.inputs["Emission Strength"]
me.materials.append(m)
# pips: a diamond on each face + thin inner border, slightly raised, glowing
def diamond(z, s=0.11):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((0, s * 1.35, z), (s, 0, z), (0, -s * 1.35, z), (-s, 0, z))]
    bm.faces.new(v if z > 0 else list(reversed(v)))
    me = bpy.data.meshes.new("pip"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("pip", me); sc.collection.objects.link(o); o.parent = card
    return o
pm = bpy.data.materials.new("pip_glow"); pm.use_nodes = True
pb = next(n for n in pm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
pb.inputs["Base Color"].default_value = (1, 0.9, 0.6, 1)
pb.inputs["Emission Color"].default_value = (1, 0.62, 0.15, 1)
pb.inputs["Emission Strength"].default_value = 3
for z in (T / 2 + 0.002, -T / 2 - 0.002):
    d = diamond(z); d.data.materials.append(pm)

# light that travels with the card
ld = bpy.data.lights.new("card_light", "POINT"); ld.color = (1, 0.6, 0.2); ld.shadow_soft_size = 0.2
lo = bpy.data.objects.new("card_light", ld); sc.collection.objects.link(lo); lo.parent = card

def kl(f, loc, rot, scale=1.0, glow=1.0, light=20):
    card.location = loc; card.keyframe_insert("location", frame=f)
    card.rotation_euler = rot; card.keyframe_insert("rotation_euler", frame=f)
    card.scale = (scale,) * 3; card.keyframe_insert("scale", frame=f)
    es.default_value = glow; es.keyframe_insert("default_value", frame=f)
    ld.energy = light; ld.keyframe_insert("energy", frame=f)

sc.frame_set(sec(T_HIT))
cpos = cam.matrix_world.translation.copy()
fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
hit = cpos + fwd * 0.35
# card spawns inside the knight, pops up spinning, hovers, then is thrown into the lens
kl(sec(T0) - 1, kpos + Vector((0, 0, 0.5)), (math.radians(90), 0, 0), 0.0, 0.0, 0)
kl(sec(T0 + .25), kpos + Vector((0, 0.15, 1.1)), (math.radians(80), 0, math.radians(360)), 1.0, 0.5, 40)
kl(sec(T_HOVER), kpos + Vector((0, 0.3, 1.35)), (math.radians(70), 0, math.radians(900)), 1.0, 0.7, 60)
cam_rot = cam.matrix_world.to_euler()
kl(sec(T_HIT), hit, (cam_rot.x, cam_rot.y, cam_rot.z + math.radians(1080)), 1.0, 1.2, 120)
kl(sec(T_HIT) + 4, hit + fwd * 0.12, (cam_rot.x, cam_rot.y, cam_rot.z + math.radians(1080)), 1.2, 12.0, 400)
# ease-in on the throw
for fc in (card.animation_data.action.fcurves if hasattr(card.animation_data.action, "fcurves") else []):
    for k in fc.keyframe_points:
        k.interpolation = "BEZIER"

# the label + d3 glow drop away as the card goes
for o in bpy.data.objects:
    if o.name.startswith("t_+1.2K"):
        o.keyframe_insert("scale", frame=sec(T_HOVER))
        o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=sec(T_HOVER + .25))

bpy.ops.wm.save_as_mainfile(filepath=argv[1])
print("SAVED", argv[1], sc.frame_end)
