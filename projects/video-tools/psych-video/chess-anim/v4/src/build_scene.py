# Karpov vs Kasparov, World Championship 1985, game 16 - "octopus knight" beat (psych video T1-T1e).
# Headless: python run_blender.py build_scene.py <out.blend>
# Board: White (Karpov) = Gen.G gold, Black (Kasparov) = BLG blue. Camera sits on Black's side.
# Position after 12...O-O (verified chess.com + GameKnot), then 13.Bf3 Bf5 14.Bg5 Re8 15.Qd2 b5 16.Rad1 Nd3.
import bpy, bmesh, math, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else r"C:\Users\<user>\Documents\psych-chess-anim\chess.blend"
FPS = 30
S = 1.12  # piece scale vs one square

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, 750

def sq(name):  # 'd3' -> (x, y)
    return (ord(name[0]) - ord('a') - 3.5, int(name[1]) - 1 - 3.5)

# ---------------- materials ----------------
def pmat(name, base, metal=0.0, rough=0.4, coat=0.0, emis=None, estr=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    for k in ("Coat Weight", "Clearcoat"):
        if k in b.inputs:
            b.inputs[k].default_value = coat
            break
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1)
        b.inputs["Emission Strength"].default_value = estr
    return m

def glow_mat(name, col):
    """Additive glow: Transparent + Emission, strength driven by a Value node we keyframe."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    add = nt.nodes.new("ShaderNodeAddShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = 0.0
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs[0])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m.use_backface_culling = False
    return m

def key_glow(m, frames_vals):
    em = next(n for n in m.node_tree.nodes if n.type == "EMISSION")
    s = em.inputs["Strength"]
    for f, v in frames_vals:
        s.default_value = v
        s.keyframe_insert("default_value", frame=f)

# v3 (ay 3 Dec 01:10): team colours from the logos in psych-video/assets/logos.
# Gen.G = the logo's gold (#D3B884) + black; BLG = the logo's cyan (#35CFF2, a touch deeper) + pink (#F7769A).
GOLD = pmat("gold", (0.651, 0.479, 0.231), metal=1.0, rough=0.26)
BLUE = pmat("blg_cyan", (0.02, 0.42, 0.72), metal=0.0, rough=0.2, coat=0.8)
KNIGHT_BLUE = pmat("knight_cyan", (0.02, 0.42, 0.72), metal=0.0, rough=0.2, coat=0.8,
                   emis=(0.05, 0.6, 1.0), estr=0.0)
GENG_BLACK = pmat("geng_black", (0.012, 0.012, 0.013), metal=0.3, rough=0.3, coat=0.6)
BLG_PINK = pmat("blg_pink", (0.93, 0.18, 0.32), rough=0.3, coat=0.6)
DARK_SQ = pmat("dark_sq", (0.028, 0.028, 0.030), rough=0.5)
LIGHT_SQ = pmat("light_sq", (0.095, 0.093, 0.092), rough=0.45)
FRAME = pmat("frame", (0.018, 0.017, 0.017), rough=0.35)
TABLE = pmat("table", (0.012, 0.010, 0.009), rough=0.65)
COORD = pmat("coord", (0.10, 0.10, 0.10), rough=0.5)

# ---------------- meshes ----------------
def lathe(name, prof, seg=72):
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        ring = [bm.verts.new((r * S * math.cos(2 * math.pi * i / seg), r * S * math.sin(2 * math.pi * i / seg), z * S)) for i in range(seg)]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob

def box(name, size, loc):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.scale = size
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    return ob

def sphere(name, r, loc):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    return ob

def apply_all(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = me

def boolean(ob, cutter, op="DIFFERENCE"):
    m = ob.modifiers.new("b", "BOOLEAN")
    m.operation = op
    m.object = cutter
    try:
        m.solver = "EXACT"
    except Exception:
        pass
    apply_all(ob)
    bpy.data.objects.remove(cutter, do_unlink=True)

def join(obs, name):
    bm = bmesh.new()
    for o in obs:
        t = o.data.copy()
        t.transform(o.matrix_basis)
        bm.from_mesh(t)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for o in obs:
        bpy.data.objects.remove(o, do_unlink=True)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob

BASE = [(0.36, 0), (0.36, 0.05), (0.32, 0.085), (0.33, 0.115), (0.27, 0.15)]
PROF = {
    "P": BASE[:-1] + [(0.26, 0.14), (0.20, 0.17), (0.15, 0.22), (0.12, 0.38), (0.19, 0.41), (0.19, 0.44), (0.11, 0.47),
                      (0.15, 0.52), (0.17, 0.58), (0.16, 0.64), (0.12, 0.69), (0.06, 0.72), (0.001, 0.73)],
    "R": BASE + [(0.22, 0.20), (0.19, 0.30), (0.18, 0.55), (0.22, 0.62), (0.255, 0.66), (0.255, 0.86), (0.20, 0.86),
                 (0.20, 0.74), (0.001, 0.74)],
    "B": BASE + [(0.19, 0.22), (0.13, 0.52), (0.20, 0.56), (0.20, 0.59), (0.12, 0.62), (0.15, 0.68), (0.18, 0.78),
                 (0.16, 0.90), (0.10, 0.99), (0.05, 1.03), (0.075, 1.06), (0.06, 1.10), (0.001, 1.115)],
    "Q": BASE + [(0.21, 0.25), (0.14, 0.72), (0.22, 0.76), (0.22, 0.79), (0.14, 0.82), (0.17, 0.88), (0.25, 1.06),
                 (0.23, 1.10), (0.15, 1.12), (0.10, 1.15), (0.001, 1.16)],
    "K": BASE + [(0.21, 0.25), (0.15, 0.76), (0.23, 0.80), (0.23, 0.83), (0.15, 0.86), (0.18, 0.92), (0.24, 1.10),
                 (0.22, 1.14), (0.14, 1.16), (0.10, 1.20), (0.001, 1.21)],
    "N": BASE + [(0.25, 0.20), (0.25, 0.25), (0.001, 0.25)],
}

def make_proto(kind):
    ob = lathe("proto_" + kind, PROF[kind])
    if kind == "R":
        # v3 fix: the boolean crenels left the rook as a 0.15-unit scrap since v1 (no rooks were on the board).
        # Crenels are now made by lowering the top rim in 4 notches (no boolean).
        for v in ob.data.vertices:
            if v.co.z > 0.85 * S:
                a = math.degrees(math.atan2(v.co.y, v.co.x)) % 90
                if 30 <= a <= 60:
                    v.co.z = 0.76 * S
    elif kind == "B":
        c = box("c", (0.5 * S, 0.035 * S, 0.22 * S), (0.05 * S, 0, 0.93 * S))
        c.rotation_euler = (0, math.radians(-40), 0)
        boolean(ob, c)
    elif kind == "Q":
        parts = [ob, sphere("t", 0.065 * S, (0, 0, 1.2 * S))]
        for i in range(10):
            a = 2 * math.pi * i / 10
            parts.append(sphere("c", 0.045 * S, (0.235 * S * math.cos(a), 0.235 * S * math.sin(a), 1.10 * S)))
        ob = join(parts, "proto_Q")
    elif kind == "K":
        ob = join([ob, box("v", (0.065 * S, 0.065 * S, 0.26 * S), (0, 0, 1.31 * S)),
                   box("h", (0.20 * S, 0.065 * S, 0.065 * S), (0, 0, 1.34 * S))], "proto_K")
    elif kind == "N":
        pts = [(-0.25, 0.22), (0.22, 0.22), (0.20, 0.30), (0.12, 0.40), (0.10, 0.47), (0.16, 0.52), (0.27, 0.56),
               (0.37, 0.59), (0.42, 0.64), (0.41, 0.70), (0.33, 0.72), (0.37, 0.76), (0.33, 0.81), (0.22, 0.84),
               (0.15, 0.90), (0.10, 0.99), (0.06, 1.06), (0.02, 1.00), (-0.03, 1.05), (-0.07, 0.98), (-0.16, 0.92),
               (-0.24, 0.82), (-0.29, 0.68), (-0.31, 0.52), (-0.29, 0.36)]
        T = 0.30
        bm = bmesh.new()
        vs = [bm.verts.new((-T / 2, x, z)) for x, z in pts]  # facing +Y, unscaled units
        f = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        nv = [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=nv, vec=(T, 0, 0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("head")
        bm.to_mesh(me)
        bm.free()
        head = bpy.data.objects.new("head", me)
        bpy.context.collection.objects.link(head)
        rm = head.modifiers.new("rm", "REMESH")
        rm.mode = "VOXEL"
        rm.voxel_size = 0.012
        apply_all(head)
        def sm(t):
            t = max(0.0, min(1.0, t))
            return t * t * (3 - 2 * t)
        sm1 = head.modifiers.new("sm", "SMOOTH")
        sm1.factor = 0.8
        sm1.iterations = 12
        apply_all(head)
        for v in head.data.vertices:
            y, z = v.co.y, v.co.z
            k = 1.0 - 0.38 * sm((y - 0.05) / 0.35) - 0.32 * sm((z - 0.86) / 0.18) - 0.12 * sm((0.42 - z) / 0.18)
            k += 0.10 * sm(1 - abs(z - 0.66) / 0.12) * sm(1 - abs(y - 0.0) / 0.2)  # cheeks
            v.co.x *= k
            v.co *= S
        sm2 = head.modifiers.new("sm", "SMOOTH")
        sm2.factor = 0.6
        sm2.iterations = 6
        dec = head.modifiers.new("dec", "DECIMATE")
        dec.ratio = 0.35
        apply_all(head)
        for p in head.data.polygons:
            p.use_smooth = True
        # eyes
        eyes = [sphere("eye", 0.028 * S, (sx * 0.112 * S, 0.12 * S, 0.80 * S)) for sx in (-1, 1)]
        head = join([head] + eyes, "head")
        ob = join([ob, head], "proto_N")
        for p in ob.data.polygons:
            p.use_smooth = True
    if kind != "N":
        sub = ob.modifiers.new("sub", "SUBSURF")
        sub.levels = 1
        sub.render_levels = 2
        apply_all(ob)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.materials.append(GOLD)
    ob.hide_render = True
    ob.hide_viewport = True
    return ob

PROTO = {k: make_proto(k) for k in "PRBQKN"}

pieces = {}
def place(code, sqn, white):
    kind = code
    ob = bpy.data.objects.new(f"{'W' if white else 'B'}{kind}_{sqn}", PROTO[kind].data)
    bpy.context.collection.objects.link(ob)
    x, y = sq(sqn)
    ob.location = (x, y, 0)
    if kind == "N":
        ob.rotation_euler = (0, 0, 0 if white else math.pi)
    ob.material_slots[0].link = "OBJECT"
    ob.material_slots[0].material = GOLD if white else BLUE
    pieces[sqn] = ob
    return ob

WHITE = {"Kg1": "K", "Qd1": "Q", "Ra1": "R", "Rf1": "R", "Bc1": "B", "Be2": "B", "Na3": "N", "Nc3": "N",
         "Pa2": "P", "Pb2": "P", "Pd5": "P", "Pf2": "P", "Pg2": "P", "Ph2": "P"}
BLACK = {"Kg8": "K", "Qd8": "Q", "Ra8": "R", "Rf8": "R", "Bc8": "B", "Bc5": "B", "Nb4": "N", "Nf6": "N",
         "Pa6": "P", "Pb7": "P", "Pf7": "P", "Pg7": "P", "Ph7": "P"}
for k, v in WHITE.items():
    place(v, k[1:], True)
for k, v in BLACK.items():
    place(v, k[1:], False)
# the octopus knight gets its own glowing material
KN = pieces["b4"]
KN.material_slots[0].material = KNIGHT_BLUE
KN.name = "OCTOPUS_KNIGHT"
CHOVY = pieces["e2"]
CHOVY.name = "CHOVY_BISHOP"

# ---------------- v3: team badges (logo discs) + accent bands ----------------
ASSETS = r"C:\Users\<user>\Documents\psych-chess-anim\assets"
def badge_mat(name, logo_file, logo_scale, disc, rim, rim_metal):
    """Disc decal: dark enamel disc, the real team logo (alpha) on it, a thin rim. UV circle mask = alpha."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (logo_scale, logo_scale, 1)
    mp.inputs["Location"].default_value = (0.5 - 0.5 * logo_scale, 0.5 - 0.5 * logo_scale, 0)
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(ASSETS + "\\" + logo_file)
    im.extension = "CLIP"
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    dist = nt.nodes.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"
    dist.inputs[1].default_value = (0.5, 0.5, 0)
    nt.links.new(uv.outputs["UV"], dist.inputs[0])
    inside = nt.nodes.new("ShaderNodeMath"); inside.operation = "LESS_THAN"; inside.inputs[1].default_value = 0.5
    nt.links.new(dist.outputs["Value"], inside.inputs[0])
    isrim = nt.nodes.new("ShaderNodeMath"); isrim.operation = "GREATER_THAN"; isrim.inputs[1].default_value = 0.435
    nt.links.new(dist.outputs["Value"], isrim.inputs[0])
    mix1 = nt.nodes.new("ShaderNodeMix"); mix1.data_type = "RGBA"
    mix1.inputs["A"].default_value = (*disc, 1)
    nt.links.new(im.outputs["Alpha"], mix1.inputs["Factor"])
    nt.links.new(im.outputs["Color"], mix1.inputs["B"])
    mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"
    mix2.inputs["B"].default_value = (*rim, 1)
    nt.links.new(isrim.outputs["Value"], mix2.inputs["Factor"])
    nt.links.new(mix1.outputs["Result"], mix2.inputs["A"])
    nt.links.new(mix2.outputs["Result"], b.inputs["Base Color"])
    # logo glows a little so it reads in the low-key light
    nt.links.new(mix1.outputs["Result"], b.inputs["Emission Color"])
    sem = nt.nodes.new("ShaderNodeMath"); sem.operation = "MULTIPLY"; sem.inputs[1].default_value = 0.35
    nt.links.new(im.outputs["Alpha"], sem.inputs[0])
    nt.links.new(sem.outputs["Value"], b.inputs["Emission Strength"])
    met = nt.nodes.new("ShaderNodeMath"); met.operation = "MULTIPLY"; met.inputs[1].default_value = rim_metal
    nt.links.new(isrim.outputs["Value"], met.inputs[0])
    nt.links.new(met.outputs["Value"], b.inputs["Metallic"])
    b.inputs["Roughness"].default_value = 0.28
    nt.links.new(inside.outputs["Value"], b.inputs["Alpha"])
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    return m

GENG_BADGE = badge_mat("badge_geng", "geng_logo.png", 1.75, (0.008, 0.008, 0.009), (0.651, 0.479, 0.231), 1.0)
BLG_BADGE = badge_mat("badge_blg", "blg_logo.png", 1.45, (0.008, 0.009, 0.012), (0.93, 0.18, 0.32), 0.0)

def badge_mesh(kind, n, c, D, N=14):
    """Grid decal facing normal n at c (unscaled units), shrink-wrapped onto the piece shape, UVs 0-1."""
    n = Vector(n).normalized()
    right = (-n).cross(Vector((0, 0, 1))).normalized()
    up = n.cross(right).normalized()
    c = Vector(c) * S + n * 0.06
    D = D * S
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    vv = [[bm.verts.new(c + right * ((i / N) - 0.5) * D + up * ((j / N) - 0.5) * D) for j in range(N + 1)] for i in range(N + 1)]
    for i in range(N):
        for j in range(N):
            f = bm.faces.new((vv[i][j], vv[i + 1][j], vv[i + 1][j + 1], vv[i][j + 1]))
            for lp, (a, b2) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (a / N, b2 / N)
    me = bpy.data.meshes.new("badge_" + kind); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("badge_tmp", me); bpy.context.collection.objects.link(ob)
    tgt_ob = bpy.data.objects.new("wrap_tmp", PROTO[kind].data); bpy.context.collection.objects.link(tgt_ob)
    sw = ob.modifiers.new("sw", "SHRINKWRAP")
    sw.wrap_method = "NEAREST_SURFACEPOINT"
    sw.target = tgt_ob
    sw.offset = 0.004
    apply_all(ob)
    me = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.objects.remove(tgt_ob, do_unlink=True)
    for p in me.polygons:
        p.use_smooth = True
    return me

# v4 (ay 01:48): bigger stickers, on the FRONT of each piece only (White's front = +y, Black's front = -y).
# (centre on the +y side, diameter), unscaled units
BADGE_AT = {"P": ((0, 0.14, 0.30), 0.17), "R": ((0, 0.19, 0.43), 0.24), "B": ((0, 0.17, 0.34), 0.20),
            "Q": ((0, 0.18, 0.42), 0.24), "K": ((0, 0.18, 0.42), 0.24)}
BADGE_ME = {}
for k, (c, d) in BADGE_AT.items():
    BADGE_ME[(k, 1)] = badge_mesh(k, (0, 1, 0), c, d)
    BADGE_ME[(k, -1)] = badge_mesh(k, (0, -1, 0), (c[0], -c[1], c[2]), d)
# knights: one on each side of the neck (ay 01:49: "u can have on side of horse though thats cool on the zoom in")
BADGE_ME[("N", 1)] = badge_mesh("N", (1, 0, 0), (0.2, -0.06, 0.58), 0.22)
BADGE_ME[("N", -1)] = badge_mesh("N", (-1, 0, 0), (-0.2, -0.06, 0.58), 0.22)

def torus_mesh(name, R, r, seg=64, rs=10):
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rings.append([bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
                      for b in (2 * math.pi * j / rs for j in range(rs))])
    for i in range(seg):
        for j in range(rs):
            bm.faces.new((rings[i][j], rings[(i + 1) % seg][j], rings[(i + 1) % seg][(j + 1) % rs], rings[i][(j + 1) % rs]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me
BAND_ME = torus_mesh("band", 0.333 * S, 0.015 * S)

for sqn, ob in pieces.items():
    white = ob.name.startswith("W") or ob is CHOVY
    kind = ob.name.split("_")[0][1] if ob is not KN and ob is not CHOVY else ("N" if ob is KN else "B")
    keys = [("N", 1), ("N", -1)] if kind == "N" else [(kind, 1 if white else -1)]
    for k in keys:
        bd = bpy.data.objects.new("badge", BADGE_ME[k]); bpy.context.collection.objects.link(bd)
        bd.parent = ob
        bd.data.materials.clear() if False else None
        if not bd.data.materials:
            bd.data.materials.append(GENG_BADGE)
        bd.material_slots[0].link = "OBJECT"
        bd.material_slots[0].material = GENG_BADGE if white else BLG_BADGE
    bn = bpy.data.objects.new("band", BAND_ME); bpy.context.collection.objects.link(bn)
    bn.parent = ob
    bn.location = (0, 0, 0.112 * S)
    if not BAND_ME.materials:
        BAND_ME.materials.append(GENG_BLACK)
    bn.material_slots[0].link = "OBJECT"
    bn.material_slots[0].material = GENG_BLACK if white else BLG_PINK

# ---------------- board ----------------
bm = bmesh.new()
for f in range(8):
    for r in range(8):
        x, y = f - 3.5, r - 3.5
        vs = [bm.verts.new((x + dx, y + dy, 0)) for dx, dy in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
        face = bm.faces.new(vs)
        face.material_index = 0 if (f + r) % 2 == 0 else 1  # a1 dark
me = bpy.data.meshes.new("squares")
bm.to_mesh(me)
bm.free()
board = bpy.data.objects.new("squares", me)
bpy.context.collection.objects.link(board)
me.materials.append(DARK_SQ)
me.materials.append(LIGHT_SQ)
fr = box("frame", (9.0, 9.0, 0.3), (0, 0, -0.151))
bv = fr.modifiers.new("bv", "BEVEL"); bv.width = 0.06; bv.segments = 3
fr.data.materials.append(FRAME)
tb = box("table", (60, 60, 0.1), (0, 0, -0.35))
tb.data.materials.append(TABLE)

FONT = bpy.data.fonts.load(r"C:\Windows\Fonts\bahnschrift.ttf")
def text(body, size, loc, mat, rot=(0, 0, 0), align="CENTER"):
    cu = bpy.data.curves.new("t_" + body, "FONT")
    cu.body = body
    cu.font = FONT
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new("t_" + body, cu)
    ob.location = loc
    ob.rotation_euler = rot
    cu.materials.append(mat)
    bpy.context.collection.objects.link(ob)
    return ob

# coordinates on the frame (read from Black's side: letters rotated 180)
for i in range(8):
    text("abcdefgh"[i], 0.2, (i - 3.5, 4.25, 0.002), COORD, rot=(0, 0, math.pi))
    text(str(i + 1), 0.2, (-4.25, i - 3.5, 0.002), COORD, rot=(0, 0, math.pi))

# ---------------- glow tiles ----------------
def tile(name, sqn, col, inset=0.04, z=0.004):
    x, y = sq(sqn)
    bm = bmesh.new()
    h = 0.5 - inset
    vs = [bm.verts.new((x + dx, y + dy, z)) for dx, dy in ((-h, -h), (h, -h), (h, h), (-h, h))]
    bm.faces.new(vs)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    m = glow_mat("m_" + name, col)
    me.materials.append(m)
    bpy.context.collection.objects.link(ob)
    return ob, m

def frame_ring(name, sqn, col, w=0.06):
    x, y = sq(sqn)
    bm = bmesh.new()
    a, b = 0.48, 0.48 - w
    outer = [bm.verts.new((x + dx * a, y + dy * a, 0.006)) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    inner = [bm.verts.new((x + dx * b, y + dy * b, 0.006)) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((outer[i], outer[j], inner[j], inner[i]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    m = glow_mat("m_" + name, col)
    me.materials.append(m)
    bpy.context.collection.objects.link(ob)
    return ob, m

BLUE_GLOW = (0.02, 0.55, 1.0)   # BLG cyan
GOLD_GLOW = (1.0, 0.5, 0.08)
RED_GLOW = (1.0, 0.16, 0.10)

def sec(s):
    return int(round(s * FPS)) + 1

# --- timeline (seconds) ---
T_LABEL = 0.8          # CHOVY tag pops
T_BF3 = (3.6, 4.6)     # 13.Bf3 - the d3 guard leaves
T_OPEN = 4.8           # d3 opens (red), knight wakes up (blue)
FAST = [("c8", "f5", 6.6), ("c1", "g5", 7.2), ("f8", "e8", 7.8), ("d1", "d2", 8.4), ("b7", "b5", 9.0), ("a1", "d1", 9.6)]
T_PUSH = (10.4, 13.2)  # camera push-in on the knight
T_JUMP = (13.4, 14.5)  # 16...Nd3
# v3: no CTRL light-up, no d3 gold + label. After the landing the knight turns TF (gambler's hat),
# a fan of 8 gold cards opens over him and one flies to each square he attacks; the last card hits the lens.
T_HAT = 15.0           # hat drops onto the knight
T_FAN = 15.55          # 8 cards fan out above him
T_FIRE = 16.3          # card k leaves at T_FIRE + k * CARD_GAP
CARD_GAP, CARD_FLY = 0.11, 0.42
T_FINAL = 18.8         # last card pops out, hovers, is thrown into the lens
T_LENS = 20.2
END = 20.6
sc.frame_end = sec(END)

# under-CHOVY gold tile, d3 warning ring, knight tile
chovy_tile, m_ct = tile("chovy_tile", "e2", GOLD_GLOW)
key_glow(m_ct, [(sec(0.6), 0), (sec(1.0), 1.2), (sec(3.4), 1.2), (sec(3.6), 0)])
d3_ring, m_d3r = frame_ring("d3_ring", "d3", RED_GLOW)
key_glow(m_d3r, [(sec(T_OPEN), 0), (sec(T_OPEN + .25), 9), (sec(T_OPEN + .6), 3), (sec(T_OPEN + .9), 8),
                 (sec(T_OPEN + 1.3), 3.5), (sec(T_PUSH[0]), 3.5), (sec(T_JUMP[1]), 0)])
d3_red, m_d3f = tile("d3_red", "d3", RED_GLOW, z=0.003)
key_glow(m_d3f, [(sec(T_OPEN), 0), (sec(T_OPEN + .3), 0.7), (sec(T_PUSH[0]), 0.45), (sec(T_JUMP[1]), 0)])
kn_tile, m_kt = tile("kn_tile", "b4", BLUE_GLOW)
key_glow(m_kt, [(sec(T_OPEN + .2), 0), (sec(T_OPEN + .6), 1.0), (sec(T_JUMP[0]), 1.0), (sec(T_JUMP[0] + .2), 0)])
# knight self-glow
em_in = next(n for n in KNIGHT_BLUE.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
for f, v in [(sec(T_OPEN + .2), 0), (sec(T_OPEN + .6), 0.12), (sec(T_JUMP[0]), 0.12), (sec(T_JUMP[0] + .4), 0.4),
             (sec(T_JUMP[1] + .3), 0.15)]:
    em_in.default_value = v
    em_in.keyframe_insert("default_value", frame=f)

def key_loc(ob, f, loc):
    ob.location = loc
    ob.keyframe_insert("location", frame=f)

def slide(ob, a, b, t0, dur=0.5, lift=0.0):
    xa, ya = sq(a)
    xb, yb = sq(b)
    key_loc(ob, sec(t0), (xa, ya, 0))
    if lift:
        key_loc(ob, sec(t0 + dur / 2), ((xa + xb) / 2, (ya + yb) / 2, lift))
    key_loc(ob, sec(t0 + dur), (xb, yb, 0))

slide(CHOVY, "e2", "f3", T_BF3[0], T_BF3[1] - T_BF3[0], lift=0.12)
for a, b, t in FAST:
    slide(pieces[a], a, b, t, 0.42, lift=0.1)

# the jump: anticipation squash, L-arc over the gold pieces, land squash
x0, y0 = sq("b4"); x1, y1 = sq("d3")
j0, j1 = T_JUMP
KN.keyframe_insert("location", frame=sec(j0))
KN.scale = (1, 1, 1); KN.keyframe_insert("scale", frame=sec(j0))
KN.scale = (1.06, 1.06, 0.88); KN.keyframe_insert("scale", frame=sec(j0 + .12))
key_loc(KN, sec(j0 + .12), (x0, y0, 0))
KN.scale = (0.95, 0.95, 1.1); KN.keyframe_insert("scale", frame=sec(j0 + .3))
key_loc(KN, sec(j0 + .3), (x0 + 0.35, y0 - 0.1, 0.65))
key_loc(KN, sec(j0 + .55), (x0 + 1.3, y0 - 0.45, 1.15))
key_loc(KN, sec(j0 + .85), (x1, y1, 0.0))
KN.scale = (1, 1, 1); KN.keyframe_insert("scale", frame=sec(j0 + .6))
KN.scale = (1.1, 1.1, 0.84); KN.keyframe_insert("scale", frame=sec(j0 + .92))
KN.scale = (1, 1, 1); KN.keyframe_insert("scale", frame=sec(j1 + .1))
KN.rotation_euler = (0, 0, math.pi); KN.keyframe_insert("rotation_euler", frame=sec(j0 + .12))
KN.rotation_euler = (math.radians(-14), 0, math.pi); KN.keyframe_insert("rotation_euler", frame=sec(j0 + .45))
KN.rotation_euler = (math.radians(8), 0, math.pi); KN.keyframe_insert("rotation_euler", frame=sec(j0 + .8))
KN.rotation_euler = (0, 0, math.pi); KN.keyframe_insert("rotation_euler", frame=sec(j0 + .95))

# Chess360 00m01.00s / 00m03.25s: glow on the from + to squares of a move
f3_tile, m_f3 = tile("f3_tile", "f3", GOLD_GLOW)
key_glow(m_f3, [(sec(T_BF3[1] - .1), 0), (sec(T_BF3[1] + .1), 1.4), (sec(T_OPEN + 1.2), 0.9), (sec(T_OPEN + 1.8), 0)])
e2_from, m_e2 = frame_ring("e2_from", "e2", GOLD_GLOW, w=0.05)
key_glow(m_e2, [(sec(T_BF3[0]), 0), (sec(T_BF3[0] + .2), 8), (sec(T_OPEN + 1.2), 5), (sec(T_OPEN + 1.8), 0)])

# Chess360 00m03.25s: thick L arrow flat on the board, drawn before the knight goes (blue, BLG)
def strip_mesh(name, p0, p1, w, z=0.008):
    import mathutils
    d = (mathutils.Vector(p1) - mathutils.Vector(p0))
    n = mathutils.Vector((-d.y, d.x)).normalized() * (w / 2)
    bm = bmesh.new()
    vs = [bm.verts.new((p0[0] + n.x, p0[1] + n.y, z)), bm.verts.new((p1[0] + n.x, p1[1] + n.y, z)),
          bm.verts.new((p1[0] - n.x, p1[1] - n.y, z)), bm.verts.new((p0[0] - n.x, p0[1] - n.y, z))]
    bm.faces.new(vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    return ob
m_arrow = glow_mat("m_arrow", BLUE_GLOW)
xa, ya = sq("b4"); xm, ym = sq("d4"); xd, yd = sq("d3")
W = 0.16
seg1 = strip_mesh("arrow1", (0, 0), (xm - xa + W / 2, 0), W)       # origin at b4, grows +x
seg1.location = (xa, ya, 0); seg1.data.materials.append(m_arrow)
seg2 = strip_mesh("arrow2", (0, 0), (0, -(ym - yd) + 0.28), W)     # origin at d4, grows -y
seg2.location = (xm, ym, 0); seg2.data.materials.append(m_arrow)
bm = bmesh.new()
hv = [bm.verts.new((-0.2, 0, 0.008)), bm.verts.new((0.2, 0, 0.008)), bm.verts.new((0, -0.26, 0.008))]
bm.faces.new(hv); me = bpy.data.meshes.new("head_a"); bm.to_mesh(me); bm.free()
ahead = bpy.data.objects.new("arrow_head", me); bpy.context.collection.objects.link(ahead)
ahead.location = (xd, yd + 0.30, 0); ahead.data.materials.append(m_arrow)
ta = T_PUSH[1] - 1.2
seg1.scale = (0, 1, 1); seg1.keyframe_insert("scale", frame=sec(ta))
seg1.scale = (1, 1, 1); seg1.keyframe_insert("scale", frame=sec(ta + .35))
seg2.scale = (1, 0, 1); seg2.keyframe_insert("scale", frame=sec(ta + .35))
seg2.scale = (1, 1, 1); seg2.keyframe_insert("scale", frame=sec(ta + .55))
ahead.scale = (0, 0, 0); ahead.keyframe_insert("scale", frame=sec(ta + .5))
ahead.scale = (1, 1, 1); ahead.keyframe_insert("scale", frame=sec(ta + .62))
key_glow(m_arrow, [(sec(ta), 3), (sec(T_JUMP[1]), 3), (sec(T_JUMP[1] + .4), 0)])

# Knight Reel 02m47.50s: glowing arc trail behind the jumping knight
pts = []
for f in range(sec(j0 + .12), sec(j0 + .86) + 1):
    sc.frame_set(f)
    pts.append(KN.matrix_world.translation.copy() + Vector((0, 0, 0.45)))
cu = bpy.data.curves.new("trail", "CURVE")
cu.dimensions = "3D"
sp = cu.splines.new("NURBS")
sp.order_u = 4
sp.use_endpoint_u = True
sp.points.add(len(pts) - 1)
for i, p in enumerate(pts):
    sp.points[i].co = (p.x, p.y, p.z, 1)
cu.bevel_depth = 0.009
cu.bevel_resolution = 3
trail = bpy.data.objects.new("trail", cu)
bpy.context.collection.objects.link(trail)
m_trail = glow_mat("m_trail", BLUE_GLOW)
cu.materials.append(m_trail)
cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=sec(j0 + .12))
cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=sec(j0 + .86))
cu.bevel_factor_start = 0.0; cu.keyframe_insert("bevel_factor_start", frame=sec(j0 + .5))
cu.bevel_factor_start = 1.0; cu.keyframe_insert("bevel_factor_start", frame=sec(j0 + 1.3))
key_glow(m_trail, [(sec(j0), 7), (sec(j0 + 1.3), 3)])
sc.frame_set(1)

# landing shock ring
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=False, radius=0.5, segments=64)
me = bpy.data.meshes.new("ring"); bm.to_mesh(me); bm.free()
ring = bpy.data.objects.new("land_ring", me)
bpy.context.collection.objects.link(ring)
ring.location = (x1, y1, 0.02)
sk = ring.modifiers.new("sk", "SKIN") if False else None
sol = ring.modifiers.new("w", "SCREW"); sol.screw_offset = 0; sol.angle = 0
ring.data = me
# make it a flat band instead: annulus mesh
bm = bmesh.new()
outer = [bm.verts.new((0.5 * math.cos(2 * math.pi * i / 64), 0.5 * math.sin(2 * math.pi * i / 64), 0)) for i in range(64)]
inner = [bm.verts.new((0.44 * math.cos(2 * math.pi * i / 64), 0.44 * math.sin(2 * math.pi * i / 64), 0)) for i in range(64)]
for i in range(64):
    j = (i + 1) % 64
    bm.faces.new((outer[i], outer[j], inner[j], inner[i]))
me2 = bpy.data.meshes.new("annulus"); bm.to_mesh(me2); bm.free()
ring.modifiers.clear()
ring.data = me2
m_ring = glow_mat("m_ring", BLUE_GLOW)
me2.materials.append(m_ring)
tl = sec(j0 + .85)
ring.scale = (0.6, 0.6, 1); ring.keyframe_insert("scale", frame=tl)
ring.scale = (3.2, 3.2, 1); ring.keyframe_insert("scale", frame=tl + 14)
key_glow(m_ring, [(tl - 1, 0), (tl, 12), (tl + 14, 0)])

# ---------------- camera ----------------
tgt = bpy.data.objects.new("cam_target", None)
bpy.context.collection.objects.link(tgt)
cd = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cd)
bpy.context.collection.objects.link(cam)
sc.camera = cam
tc = cam.constraints.new("TRACK_TO")
tc.target = tgt
tc.track_axis = "TRACK_NEGATIVE_Z"
tc.up_axis = "UP_Y"
cd.dof.use_dof = True
cd.dof.focus_object = tgt
cd.sensor_width = 36

def camkey(t, loc, look, lens, fstop):
    f = sec(t)
    key_loc(cam, f, loc)
    key_loc(tgt, f, look)
    cd.lens = lens; cd.keyframe_insert("lens", frame=f)
    cd.dof.aperture_fstop = fstop; cd.dof.keyframe_insert("aperture_fstop", frame=f)

camkey(0.0, (-1.4, 6.6, 9.6), (0.0, -0.9, 0.0), 32, 8.0)          # T1 wide, angled overhead (Chess360 00m01.00s)
camkey(3.0, (-0.2, 6.2, 9.2), (0.3, -1.2, 0.0), 33, 8.0)          # slow drift
camkey(4.4, (1.6, 2.4, 6.6), (0.9, -2.0, 0.2), 38, 6.0)           # onto CHOVY leaving e2 (from/to glows)
camkey(6.2, (-0.6, 3.0, 7.0), (-1.4, -1.2, 0.2), 36, 6.0)          # d3 open + knight wakes
camkey(9.9, (0.4, 5.6, 9.0), (0.0, -1.0, 0.0), 32, 8.0)           # wide for the fast moves
camkey(T_PUSH[1], (-1.3, 2.3, 1.35), (-2.1, -0.7, 0.55), 38, 2.8)  # low, side-on to the L (Knight Reel 02m47.50s)
camkey(T_JUMP[0] + .55, (-0.2, 2.9, 2.1), (-1.5, -1.0, 0.9), 30, 3.5)
camkey(T_JUMP[1] + .3, (0.0, 2.2, 1.6), (x1, y1, 0.45), 38, 3.2)   # land
camkey(T_HAT + .45, (2.1, -0.75, 1.45), (x1, y1, 0.85), 38, 3.2)   # hat lands, side-on so the horse profile + badge show
camkey(T_FIRE, (0.2, 1.9, 1.95), (x1, y1, 1.05), 30, 3.6)         # whole fan in frame
camkey(T_FIRE + 1.25, (-0.6, 2.2, 7.6), (x1, y1 + 0.1, 0.0), 32, 8.0)  # overhead reach (Tony3D 01m38.25s)
camkey(END, (-0.55, 1.6, 6.6), (x1, y1 + 0.2, 0.2), 35, 8.0)
sc.render.use_motion_blur = True
# landing camera shake (two quick offsets)
for dt, off in ((0.0, (0, 0, 0)), (0.06, (0.05, 0, -0.04)), (0.12, (-0.03, 0, 0.03)), (0.2, (0, 0, 0))):
    pass

# ---------------- lights ----------------
def light(name, kind, loc, power, col, size=1.0, rot=None, spot=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = power
    ld.color = col
    if kind == "AREA":
        ld.size = size
    if kind == "SPOT":
        ld.spot_size = spot
        ld.spot_blend = 0.6
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    t = ob.constraints.new("TRACK_TO")
    t.target = tgt if name == "kn_spot" else None
    if not t.target:
        e = bpy.data.objects.new(name + "_aim", None)
        bpy.context.collection.objects.link(e)
        e.location = (0, -0.5, 0)
        t.target = e
    t.track_axis = "TRACK_NEGATIVE_Z"
    t.up_axis = "UP_Y"
    return ob

light("pool", "SPOT", (0.5, 0.5, 12.0), 3000, (1.0, 0.95, 0.9), size=2.5, spot=math.radians(55))
light("key", "AREA", (-6.0, 5.0, 7.0), 500, (1.0, 0.9, 0.8), size=6.0)
light("top", "AREA", (0.0, 0.0, 9.0), 120, (1.0, 1.0, 1.0), size=10.0)
light("rim", "AREA", (3.0, -9.0, 5.0), 1400, (0.55, 0.7, 1.0), size=5.0)
kl = bpy.data.lights.new("kn_light", "POINT")
kl.color = BLUE_GLOW
kl.shadow_soft_size = 0.3
klo = bpy.data.objects.new("kn_light", kl)
bpy.context.collection.objects.link(klo)
klo.parent = KN
klo.location = (0, 0.0, 0.7)
for f, v in [(sec(T_OPEN + .2), 0), (sec(T_OPEN + .6), 25), (sec(T_JUMP[0]), 25), (sec(T_JUMP[1]), 60), (sec(T_JUMP[1] + .6), 30)]:
    kl.energy = v
    kl.keyframe_insert("energy", frame=f)
# ---------------- v3: the knight turns TF + gold cards to every square he attacks ----------------
# The thrown cards are our own plain gold card with a diamond pip.
CARD = pmat("card_gold", (1.0, 0.68, 0.22), metal=1.0, rough=0.22, emis=(1.0, 0.42, 0.04), estr=0.8)
PIP = pmat("pip_glow", (1, 0.9, 0.6), emis=(1, 0.62, 0.15), estr=3.0)
# v4 hat, modelled from ay's TF icon + the classic splash (D:\claude-downloads\tf-hat-refs\ay_tf_icon.png, splash_0.jpg):
# charcoal crown with a pinched top, an ornate gold band with an ace of spades tucked in the front, a wide brim
# with gold piping that dips over the eyes at the front and curls up high on one side, showing the red lining.
HAT = pmat("hat", (0.045, 0.045, 0.05), rough=0.5, coat=0.25)
HAT_RED = pmat("hat_lining", (0.42, 0.02, 0.015), rough=0.45, emis=(0.6, 0.03, 0.02), estr=0.15)
HAT_BAND = pmat("hat_band", (1.0, 0.70, 0.30), metal=1.0, rough=0.28, emis=(1.0, 0.45, 0.06), estr=0.25)
CARD_WHITE = pmat("hat_card", (0.82, 0.82, 0.80), rough=0.35, emis=(1, 1, 1), estr=0.12)
CARD_INK = pmat("hat_card_ink", (0.005, 0.005, 0.006), rough=0.4)
def smoothstep(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def tf_hat():
    parts = []
    # brim: polar grid, then bent (front dips, -x side curls up, back lifts a little)
    bm = bmesh.new()
    NA, NR, r0, r1 = 120, 10, 0.12, 0.31
    grid = []
    for j in range(NR + 1):
        t = j / NR
        r = r0 + (r1 - r0) * t
        row = []
        for i in range(NA):
            a = 2 * math.pi * i / NA                     # a=0 is the front (+y)
            sa, ca = math.sin(a), math.cos(a)
            side = max(0.0, sa) ** 2.5                    # the curled side (+x): the far side from the hat-shot camera, so its red lining shows over the crown like the icon
            rr = r - 0.10 * side * t ** 1.5   # the curl hugs the crown
            x, y = 1.12 * rr * sa, rr * ca
            z = (-0.085 * t ** 1.5 * max(0.0, ca) ** 2       # dips over the eyes
                 + 0.035 * t * t * max(0.0, -ca)             # back lifts
                 + 0.05 * t * t * abs(sa)                    # gentle side roll
                 + 0.27 * side * t ** 1.8)                   # high curl, like the icon
            row.append(bm.verts.new((x * S, y * S, z * S)))
        grid.append(row)
    for j in range(NR):
        for i in range(NA):
            k = (i + 1) % NA
            bm.faces.new((grid[j][i], grid[j][k], grid[j + 1][k], grid[j + 1][i])[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z for f in bm.faces) < 0:
        for f in bm.faces:
            f.normal_flip()
    me = bpy.data.meshes.new("tf_brim"); bm.to_mesh(me); bm.free()
    brim = bpy.data.objects.new("tf_brim", me); bpy.context.collection.objects.link(brim)
    me.materials.append(HAT); me.materials.append(HAT_RED); me.materials.append(HAT_BAND)
    so = brim.modifiers.new("so", "SOLIDIFY"); so.thickness = 0.022 * S; so.offset = -1
    so.material_offset = 1; so.material_offset_rim = 2
    so.use_rim = True
    sub = brim.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
    apply_all(brim)
    parts.append(brim)
    # crown: tall, slightly tapered, oval, with a pinched crease along the top
    crown = lathe("tf_crown", [(0.118, -0.01), (0.128, 0.03), (0.127, 0.10), (0.114, 0.175), (0.094, 0.228),
                                (0.058, 0.254), (0.001, 0.26)], seg=96)
    for v in crown.data.vertices:
        v.co.x *= 1.1
        if v.co.z > 0.2 * S:
            v.co.z -= 0.014 * S * math.exp(-(v.co.x / (0.07 * S)) ** 2) * smoothstep((v.co.z - 0.2 * S) / (0.07 * S))
            v.co.z -= 0.012 * S * max(0.0, v.co.y / (0.12 * S))   # front pinch dips forward
    crown.data.materials.append(HAT)
    parts.append(crown)
    # ornate gold band: main ring + two thin raised lines + small studs
    bandm = lathe("tf_band", [(0.130, 0.020), (0.141, 0.026), (0.142, 0.092), (0.131, 0.098)], seg=96)
    for v in bandm.data.vertices:
        v.co.x *= 1.1
    bandm.data.materials.append(HAT_BAND)
    parts.append(bandm)
    for zz in (0.034, 0.084):
        ln = bpy.data.objects.new("tf_line", torus_mesh("tf_line", 0.1425 * S, 0.004 * S, seg=96, rs=6))
        bpy.context.collection.objects.link(ln); ln.location = (0, 0, zz * S); ln.scale = (1.1, 1, 1)
        ln.data.materials.append(HAT_BAND)
        parts.append(ln)
    for i in range(14):
        a = 2 * math.pi * i / 14
        st = sphere("stud", 0.008 * S, (1.1 * 0.144 * S * math.sin(a), 0.144 * S * math.cos(a), 0.059 * S))
        st.data.materials.append(HAT_BAND)
        parts.append(st)
    # ace of spades tucked in the band, front-right, leaning back
    cw, ch, ct = 0.088 * S, 0.126 * S, 0.004 * S
    cbm = bmesh.new()
    bmesh.ops.create_cube(cbm, size=1.0)
    bmesh.ops.scale(cbm, vec=(cw, ct, ch), verts=cbm.verts)
    def spade(z0, sgn):
        sp = []
        for i in range(40):
            t = 2 * math.pi * i / 40
            hx = 16 * math.sin(t) ** 3
            hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            sp.append((hx * 0.0014 * S, -hy * 0.0014 * S + 0.008 * S))
        vs = [cbm.verts.new((x, sgn * (ct / 2 + 0.0008), y)) for x, y in sp]
        f = cbm.faces.new(vs if sgn < 0 else vs[::-1]); f.material_index = 1
        st = [cbm.verts.new((x, sgn * (ct / 2 + 0.0008), y)) for x, y in ((-0.01 * S, -0.03 * S), (0.01 * S, -0.03 * S), (0, -0.005 * S))]
        f2 = cbm.faces.new(st if sgn < 0 else st[::-1]); f2.material_index = 1
    spade(0, -1)
    cme = bpy.data.meshes.new("tf_card"); cbm.to_mesh(cme); cbm.free()
    cme.materials.append(CARD_WHITE); cme.materials.append(CARD_INK)
    card = bpy.data.objects.new("tf_card", cme); bpy.context.collection.objects.link(card)
    a = math.radians(-120)   # near side, seen from the side shot and from Black's side
    card.location = (1.1 * 0.15 * S * math.sin(a), 0.15 * S * math.cos(a), 0.115 * S)
    card.rotation_euler = (math.radians(-12), math.radians(-8), -a)
    # face the card outwards: its ink side is -y in card space, so turn it to face +radial
    card.rotation_euler.z = -a + math.pi
    parts.append(card)
    root = bpy.data.objects.new("tf_hat", None); bpy.context.collection.objects.link(root)
    for p in parts:
        p.parent = root
        for pl in p.data.polygons:
            pl.use_smooth = True
    return root
hat = tf_hat()
hat.parent = KN
REST = Vector((0, 0.0, 0.985 * S))
REST_ROT = (math.radians(-8), math.radians(6), 0)
hat.location = REST + Vector((0, 0, 2.2)); hat.rotation_euler = (REST_ROT[0], REST_ROT[1], math.radians(-300))
hat.keyframe_insert("location", frame=sec(T_HAT)); hat.keyframe_insert("rotation_euler", frame=sec(T_HAT))
hat.scale = (0, 0, 0); hat.keyframe_insert("scale", frame=sec(T_HAT) - 1)
hat.scale = (1, 1, 1); hat.keyframe_insert("scale", frame=sec(T_HAT))
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
for i in range(1, 11):  # falls with gravity, spinning
    u = i / 10
    hat.location = REST + Vector((0, 0, 2.2 * (1 - u * u)))
    hat.rotation_euler = (REST_ROT[0], REST_ROT[1], math.radians(-300) * (1 - u) ** 1.5)
    f = sec(T_HAT) + round(u * 0.35 * FPS)
    hat.keyframe_insert("location", frame=f); hat.keyframe_insert("rotation_euler", frame=f)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
hat.scale = (1.07, 1.07, 0.82); hat.keyframe_insert("scale", frame=sec(T_HAT + .38))
hat.scale = (1, 1, 1); hat.keyframe_insert("scale", frame=sec(T_HAT + .52))
# hat lands: gold ring + the knight flashes
hring = bpy.data.objects.new("hat_ring", me2); bpy.context.collection.objects.link(hring)
hring.location = (x1, y1, 1.12)
m_hr = glow_mat("m_hat_ring", GOLD_GLOW)
hring.material_slots[0].link = "OBJECT"; hring.material_slots[0].material = m_hr
th = sec(T_HAT + .35)
hring.scale = (0.4, 0.4, 1); hring.keyframe_insert("scale", frame=th)
hring.scale = (1.6, 1.6, 1); hring.keyframe_insert("scale", frame=th + 11)
key_glow(m_hr, [(th - 1, 0), (th, 10), (th + 11, 0)])
for f, v in [(th, 0.15), (th + 2, 0.8), (th + 14, 0.25)]:
    em_in.default_value = v; em_in.keyframe_insert("default_value", frame=f)
for f, v in [(th, 30), (th + 2, 90), (th + 14, 35)]:
    kl.energy = v; kl.keyframe_insert("energy", frame=f)

# card mesh (shared): rounded slab + a glowing diamond pip on each face
def card_mesh():
    W, H, R, T = 0.42, 0.62, 0.06, 0.012
    bm = bmesh.new()
    pts = []
    for cx, cy, a0 in ((W / 2 - R, H / 2 - R, 0), (-W / 2 + R, H / 2 - R, 90), (-W / 2 + R, -H / 2 + R, 180), (W / 2 - R, -H / 2 + R, 270)):
        for i in range(7):
            a = math.radians(a0 + i * 15)
            pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    f = bm.faces.new([bm.verts.new((x, y, -T / 2)) for x, y in pts])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0, T))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for z, rev in ((T / 2 + 0.002, False), (-T / 2 - 0.002, True)):
        s = 0.11
        v = [bm.verts.new(p) for p in ((0, s * 1.35, z), (s, 0, z), (0, -s * 1.35, z), (-s, 0, z))]
        pf = bm.faces.new(list(reversed(v)) if rev else v)
        pf.material_index = 1
    me = bpy.data.meshes.new("card"); bm.to_mesh(me); bm.free()
    me.materials.append(CARD); me.materials.append(PIP)
    return me
CARD_ME = card_mesh()

TGT = ["b2", "b4", "c1", "c5", "e1", "e5", "f2", "f4"]   # every square the knight attacks from d3
OCC = {"b2", "f2", "c5"}                                  # a piece stands there at this point
fan_c = Vector((x1, y1 - 0.05, 1.3))
FR, FAN_S, HIT_S = 0.75, 0.6, 0.85
angs = [math.radians(-66 + i * 132 / 7) for i in range(8)]
slots = sorted(range(8), key=lambda i: math.sin(angs[i]))
tg_sorted = sorted(TGT, key=lambda t: (sq(t)[0], sq(t)[1]))
order = list(reversed(range(8)))  # fire from screen-left (world +x) across
for k, si in enumerate(order):
    a = angs[slots[si]]
    t = tg_sorted[si]
    tx, ty = sq(t)
    p0 = fan_c + Vector((FR * math.sin(a), 0, FR * math.cos(a)))
    e0 = Vector((-math.pi / 2, a, 0))
    if t in OCC:  # hits the piece standing there
        d = Vector((x1 - tx, y1 - ty, 0)).normalized() * 0.3
        p1 = Vector((tx + d.x, ty + d.y, 0.42))
    else:
        p1 = Vector((tx, ty, 0.03))
    e1 = Vector((0, 0, 6 * math.pi * (1 if k % 2 else -1)))
    c = bpy.data.objects.new("card_" + t, CARD_ME); bpy.context.collection.objects.link(c)
    tp = sec(T_FAN + slots[si] * 0.04)
    fs = sec(T_FIRE + k * CARD_GAP)
    fe = sec(T_FIRE + k * CARD_GAP + CARD_FLY)
    c.location = p0 - Vector((0, 0, 0.25)); c.rotation_euler = e0; c.scale = (0, 0, 0)
    for prop in ("location", "rotation_euler", "scale"):
        c.keyframe_insert(prop, frame=tp - 1)
    c.location = p0; c.scale = (FAN_S * 1.15,) * 3
    c.keyframe_insert("location", frame=tp + 4); c.keyframe_insert("scale", frame=tp + 4)
    c.scale = (FAN_S,) * 3; c.keyframe_insert("scale", frame=tp + 7)
    c.location = p0 + Vector((0, 0, 0.04)); c.keyframe_insert("location", frame=fs - 1)
    c.keyframe_insert("scale", frame=fs - 1); c.keyframe_insert("rotation_euler", frame=fs - 1)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    pc = (p0 + p1) / 2 + Vector((0, 0, 0.7))
    for f in range(fs, fe + 1):
        u = ((f - fs) / (fe - fs)) ** 1.3
        c.location = (1 - u) ** 2 * p0 + 2 * (1 - u) * u * pc + u * u * p1
        c.rotation_euler = e0.lerp(e1, u)
        c.scale = ((FAN_S + (HIT_S - FAN_S) * u),) * 3
        for prop in ("location", "rotation_euler", "scale"):
            c.keyframe_insert(prop, frame=f)
    c.scale = (0, 0, 0); c.keyframe_insert("scale", frame=fe + 1)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
    # the hit: square lights gold, edge flash, shock ring, light pop
    _, mt = tile("hit_" + t, t, GOLD_GLOW, z=0.005)
    key_glow(mt, [(fe - 1, 0), (fe, 2.0), (fe + 6, 0.6), (sec(END), 0.55)])
    _, mr = frame_ring("hitr_" + t, t, GOLD_GLOW, w=0.045)
    key_glow(mr, [(fe - 1, 0), (fe, 16), (fe + 8, 5), (sec(END), 5)])
    sr = bpy.data.objects.new("hit_ring_" + t, me2); bpy.context.collection.objects.link(sr)
    sr.location = (p1.x, p1.y, 0.02)
    msr = glow_mat("m_hit_ring_" + t, GOLD_GLOW)
    sr.material_slots[0].link = "OBJECT"; sr.material_slots[0].material = msr
    sr.scale = (0.35, 0.35, 1); sr.keyframe_insert("scale", frame=fe)
    sr.scale = (1.5, 1.5, 1); sr.keyframe_insert("scale", frame=fe + 10)
    key_glow(msr, [(fe - 1, 0), (fe, 10), (fe + 10, 0)])
    hl = bpy.data.lights.new("hit_light_" + t, "POINT"); hl.color = GOLD_GLOW; hl.shadow_soft_size = 0.2
    hlo = bpy.data.objects.new("hit_light_" + t, hl); bpy.context.collection.objects.link(hlo)
    hlo.location = (p1.x, p1.y, 0.5)
    for f, v in ((fe - 1, 0), (fe, 90), (fe + 10, 0)):
        hl.energy = v; hl.keyframe_insert("energy", frame=f)

# the last card: pops out over the hat, spins, and is thrown into the lens (match cut into game 4)
CARD_F = CARD.copy(); CARD_F.name = "card_final"
esf = next(n for n in CARD_F.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
fc = bpy.data.objects.new("card_final", CARD_ME); bpy.context.collection.objects.link(fc)
fc.material_slots[0].link = "OBJECT"; fc.material_slots[0].material = CARD_F
fld = bpy.data.lights.new("card_light", "POINT"); fld.color = (1, 0.6, 0.2); fld.shadow_soft_size = 0.2
flo = bpy.data.objects.new("card_light", fld); bpy.context.collection.objects.link(flo); flo.parent = fc
sc.frame_set(sec(T_LENS))
cpos = cam.matrix_world.translation.copy()
fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
cr = cam.matrix_world.to_euler()
sc.frame_set(1)
hit = cpos + fwd * 0.35
kpos = Vector((x1, y1, 0))
def fk(f, loc, rot, scale, glow, light):
    fc.location = loc; fc.keyframe_insert("location", frame=f)
    fc.rotation_euler = rot; fc.keyframe_insert("rotation_euler", frame=f)
    fc.scale = (scale,) * 3; fc.keyframe_insert("scale", frame=f)
    esf.default_value = glow; esf.keyframe_insert("default_value", frame=f)
    fld.energy = light; fld.keyframe_insert("energy", frame=f)
fk(sec(T_FINAL) - 1, kpos + Vector((0, 0, 1.3)), (math.radians(90), 0, 0), 0.0, 0.0, 0)
fk(sec(T_FINAL + .25), kpos + Vector((0, 0.15, 1.9)), (math.radians(80), 0, math.radians(360)), 1.0, 0.6, 40)
fk(sec(T_LENS - .8), kpos + Vector((0, 0.3, 2.15)), (math.radians(70), 0, math.radians(900)), 1.0, 0.8, 60)
fk(sec(T_LENS), hit, (cr.x, cr.y, cr.z + math.radians(1080)), 1.0, 1.2, 120)
fk(sec(T_LENS) + 4, hit + fwd * 0.12, (cr.x, cr.y, cr.z + math.radians(1080)), 1.2, 12.0, 400)

w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.010, 0.010, 0.011, 1)
bg.inputs["Strength"].default_value = 1.0

# ---------------- render ----------------
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
ee = sc.eevee
for k, v in (("taa_render_samples", 48), ("use_raytracing", True), ("use_shadows", True)):
    try:
        setattr(ee, k, v)
    except Exception:
        pass
try:
    ee.ray_tracing_options.resolution_scale = "1"
except Exception:
    pass
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = 50
try:
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
except Exception as e:
    print("look", e)
sc.render.image_settings.file_format = "PNG"

# bloom-like glare in the compositor (5.x API, best effort)
try:
    ng = bpy.data.node_groups.new("comp", "CompositorNodeTree")
    sc.compositing_node_group = ng
    rl = ng.nodes.new("CompositorNodeRLayers")
    gl_n = ng.nodes.new("CompositorNodeGlare")
    out = ng.nodes.new("NodeGroupOutput")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    for k, v in (("glare_type", "BLOOM"), ("quality", "HIGH")):
        try:
            setattr(gl_n, k, v)
        except Exception:
            pass
    for nm, v in (("Type", "Bloom"), ("Threshold", 1.2), ("Strength", 0.55), ("Size", 0.6)):
        if nm in gl_n.inputs:
            try:
                gl_n.inputs[nm].default_value = v
            except Exception:
                pass
    ng.links.new(rl.outputs["Image"], gl_n.inputs["Image"])
    ng.links.new(gl_n.outputs["Image"], out.inputs[0])
    print("COMPOSITOR OK", [i.name for i in gl_n.inputs])
except Exception as e:
    print("COMPOSITOR FAIL", e)

# glows, bands and rings cast no shadows (their shadows showed as dark rings on the board)
for o in bpy.data.objects:
    mats = [sl.material for sl in o.material_slots if sl.material]
    if o.name.startswith("band") or any(m.node_tree and any(n.type == "BSDF_TRANSPARENT" for n in m.node_tree.nodes) for m in mats):
        o.visible_shadow = False
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, "frames", sc.frame_end, "engine", sc.render.engine)
