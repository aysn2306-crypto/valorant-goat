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

GOLD = pmat("gold", (1.0, 0.72, 0.32), metal=1.0, rough=0.24)
BLUE = pmat("blue", (0.015, 0.16, 0.62), metal=0.0, rough=0.18, coat=0.8)
KNIGHT_BLUE = pmat("knight_blue", (0.015, 0.16, 0.62), metal=0.0, rough=0.18, coat=0.8,
                   emis=(0.15, 0.45, 1.0), estr=0.0)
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
                 (0.20, 0.80), (0.001, 0.80)],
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
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            c = box("c", (0.09 * S, 0.7 * S, 0.12 * S), (0, 0, 0.84 * S))
            c.rotation_euler = (0, 0, a)
            boolean(ob, c)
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

BLUE_GLOW = (0.03, 0.28, 1.0)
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
T_CTRL = 15.6          # controlled squares light up
T_GOLD = 19.2          # d3 turns gold, label
END = 25.0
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

# controlled squares from d3 (knight's reach)
CTRL = ["c5", "e5", "f4", "f2", "e1", "c1", "b2", "b4"]
for i, s in enumerate(CTRL):
    t, m = tile("ctrl_" + s, s, BLUE_GLOW)
    t0 = T_CTRL + i * 0.12
    key_glow(m, [(sec(t0), 0), (sec(t0 + .15), 2.2), (sec(t0 + .45), 0.9), (sec(T_GOLD + .6), 0.9), (sec(T_GOLD + 1.2), 0.35)])
    r, mr = frame_ring("ctrlr_" + s, s, BLUE_GLOW, w=0.04)
    key_glow(mr, [(sec(t0), 0), (sec(t0 + .15), 12), (sec(t0 + .45), 5), (sec(T_GOLD + .6), 5), (sec(T_GOLD + 1.2), 2)])
d3_gold, m_dg = tile("d3_gold", "d3", GOLD_GLOW, z=0.005)
key_glow(m_dg, [(sec(T_GOLD), 0), (sec(T_GOLD + .3), 4.0), (sec(T_GOLD + .8), 2.2), (sec(END), 2.2)])
d3_gr, m_dgr = frame_ring("d3_goldring", "d3", GOLD_GLOW)
key_glow(m_dgr, [(sec(T_GOLD), 0), (sec(T_GOLD + .3), 16), (sec(T_GOLD + .8), 7), (sec(END), 7)])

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
camkey(T_CTRL + 1.4, (-0.6, 2.2, 7.6), (x1, y1 + 0.1, 0.0), 32, 8.0)  # overhead reach (Tony3D 01m38.25s)
camkey(T_GOLD + 2.5, (-0.6, 1.6, 6.4), (x1, y1 + 0.2, 0.2), 36, 8.0)
camkey(END, (-0.55, 1.4, 6.1), (x1, y1 + 0.2, 0.2), 37, 8.0)
sc.render.use_motion_blur = True
# landing camera shake (two quick offsets)
for dt, off in ((0.0, (0, 0, 0)), (0.06, (0.05, 0, -0.04)), (0.12, (-0.03, 0, 0.03)), (0.2, (0, 0, 0))):
    pass

# ---------------- labels ----------------
WHITE_TXT = pmat("txt_white", (1, 1, 1), emis=(1, 1, 1), estr=2.2)
GOLD_TXT = pmat("txt_gold", (1, 0.75, 0.3), emis=(1, 0.7, 0.28), estr=4.0)
BLUE_TXT = pmat("txt_blue", (0.4, 0.7, 1), emis=(0.45, 0.72, 1.0), estr=3.0)

def billboard(ob):
    c = ob.constraints.new("COPY_ROTATION")
    c.target = cam

def pop(ob, t_in, t_out=None):
    ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=sec(t_in))
    ob.scale = (1.12, 1.12, 1.12); ob.keyframe_insert("scale", frame=sec(t_in + .18))
    ob.scale = (1, 1, 1); ob.keyframe_insert("scale", frame=sec(t_in + .3))
    if t_out:
        ob.keyframe_insert("scale", frame=sec(t_out))
        ob.scale = (0, 0, 0); ob.keyframe_insert("scale", frame=sec(t_out + .2))

lab_c = text("CHOVY", 0.36, (0, 0, 1.75), GOLD_TXT)
lab_c.parent = CHOVY
billboard(lab_c)
pop(lab_c, T_LABEL, T_PUSH[0])
lab_k = text("knight", 0.34, (0, 0, 1.55), BLUE_TXT)
lab_k.parent = KN
billboard(lab_k)
pop(lab_k, T_OPEN + .4, T_JUMP[0] - .1)
lab_g = text("+1.2K GOLD AT 15", 0.40, (x1, y1 + 1.9, 2.9), GOLD_TXT)
billboard(lab_g)
pop(lab_g, T_GOLD + .35)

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
gl = bpy.data.lights.new("gold_light", "POINT")
gl.color = GOLD_GLOW
glo = bpy.data.objects.new("gold_light", gl)
bpy.context.collection.objects.link(glo)
glo.location = (x1, y1, 0.5)
for f, v in [(sec(T_GOLD), 0), (sec(T_GOLD + .3), 120), (sec(T_GOLD + .9), 50), (sec(END), 50)]:
    gl.energy = v
    gl.keyframe_insert("energy", frame=f)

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

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, "frames", sc.frame_end, "engine", sc.render.engine)
