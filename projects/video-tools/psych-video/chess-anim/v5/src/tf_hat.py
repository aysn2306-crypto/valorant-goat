# TF hat v5, exec'd inside build_scene.py / hat_lab.py (uses their lathe, torus_mesh, sphere, pmat, apply_all, S).
# Built with these refs open (D:\claude-downloads\tf-hat-refs):
#   merch/twisted-fate-figure_0116f26b.jpg (front) + _53d4a8ea.jpg (back): Riot's chibi figure
#   merch/twisted-fate-statue_19527a59.jpg (side close-up), ay_tf_icon.png + splash_0.jpg (3/4)
# Shape read from them:
#   - crown: flat top with a soft rounded edge, slightly tapered, oval (wider side to side)
#   - broad gold band with a fan ornament (5 petals + round boss) at the front
#   - brim: front comes down to a V point over the face (gold ornament at the V); both sides sweep up to
#     pointed tips; the back rises (statue); the outer edge rolls up; thick gold piping all round
#   - underside red (statue) ; ace of spades tucked upright in the band, front-right, standing above the crown
import bpy, bmesh, math
from mathutils import Vector

HAT = pmat("hat", (0.035, 0.034, 0.038), rough=0.5, coat=0.0)
_hb = next(n for n in HAT.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
for _k in ("Specular IOR Level", "Specular"):
    if _k in _hb.inputs:
        _hb.inputs[_k].default_value = 0.15
        break
_hb.inputs["Roughness"].default_value = 0.62
HAT_RED = pmat("hat_lining", (0.38, 0.025, 0.02), rough=0.5, emis=(0.6, 0.03, 0.02), estr=0.1)
HAT_GOLD = pmat("hat_gold", (1.0, 0.66, 0.26), metal=1.0, rough=0.24)
CARD_WHITE = pmat("hat_card", (0.85, 0.85, 0.83), rough=0.35, emis=(1, 1, 1), estr=0.1)
CARD_INK = pmat("hat_card_ink", (0.005, 0.005, 0.006), rough=0.4)

def smoothstep(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

# brim shape (unscaled units). a = angle, 0 = front (+y), +pi/2 = +x
BR0 = 0.125
def brim_R(a):
    da = math.atan2(math.sin(a), math.cos(a))
    front = math.exp(-(da / 0.30) ** 2)                          # V point at the front
    back = math.exp(-((abs(da) - math.pi) / 0.45) ** 2)          # softer point at the back
    side = abs(math.sin(a))
    return 0.30 + 0.075 * front + 0.03 * back + 0.045 * side
def brim_Z(a, t):
    da = math.atan2(math.sin(a), math.cos(a))
    front = math.exp(-(da / 0.55) ** 2)
    sa, ca = math.sin(a), math.cos(a)
    z = -0.07 * front * t ** 1.3                                 # dips over the eyes
    z += 0.12 * (sa * sa) * t ** 2.2 * (1 - front)                  # sides sweep up
    z += 0.09 * max(0.0, -ca) * t ** 2                            # back rises (statue)
    z += 0.05 * max(0.0, sa) * t ** 2                             # one side a little higher (icon/splash); the far side from the hat-shot camera
    z += 0.035 * smoothstep((t - 0.7) / 0.3) * (1 - 0.8 * front)  # outer edge rolls up
    return z

def tf_hat():
    parts = []
    NA, NR = 160, 12
    bm = bmesh.new()
    grid = []
    for j in range(NR + 1):
        t = j / NR
        row = []
        for i in range(NA):
            a = 2 * math.pi * i / NA
            r = BR0 + (brim_R(a) - BR0) * t
            row.append(bm.verts.new((1.1 * r * math.sin(a) * S, r * math.cos(a) * S, brim_Z(a, t) * S)))
        grid.append(row)
    for j in range(NR):
        for i in range(NA):
            k = (i + 1) % NA
            bm.faces.new((grid[j][i], grid[j + 1][i], grid[j + 1][k], grid[j][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z for f in bm.faces) < 0:
        for f in bm.faces:
            f.normal_flip()
    me = bpy.data.meshes.new("tf_brim"); bm.to_mesh(me); bm.free()
    brim = bpy.data.objects.new("tf_brim", me); bpy.context.collection.objects.link(brim)
    me.materials.append(HAT); me.materials.append(HAT_RED); me.materials.append(HAT_GOLD)
    so = brim.modifiers.new("so", "SOLIDIFY"); so.thickness = 0.02 * S; so.offset = -1
    so.material_offset = 1; so.material_offset_rim = 2; so.use_rim = True
    sub = brim.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
    apply_all(brim)
    bm = bmesh.new(); bm.from_mesh(brim.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(brim.data); bm.free()
    for pl in brim.data.polygons:   # report which way the top shell faces
        pass
    parts.append(brim)
    # thick gold piping round the brim edge (figure front/back views)
    cu = bpy.data.curves.new("tf_piping", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY"); sp.points.add(NA - 1); sp.use_cyclic_u = True
    for i in range(NA):
        a = 2 * math.pi * i / NA
        r = brim_R(a)
        sp.points[i].co = (1.1 * r * math.sin(a) * S, r * math.cos(a) * S, (brim_Z(a, 1.0) - 0.006) * S, 1)
    cu.bevel_depth = 0.013 * S; cu.bevel_resolution = 4
    pip = bpy.data.objects.new("tf_piping", cu); bpy.context.collection.objects.link(pip)
    cu.materials.append(HAT_GOLD)
    parts.append(pip)
    # crown: flat top with a rounded edge, a little tapered, oval
    crown = lathe("tf_crown", [(0.128, -0.02), (0.134, 0.03), (0.13, 0.16), (0.123, 0.26), (0.115, 0.285),
                                (0.098, 0.293), (0.05, 0.29), (0.001, 0.288)], seg=96)
    for v in crown.data.vertices:
        v.co.x *= 1.12
    crown.data.materials.append(HAT)
    parts.append(crown)
    # broad gold band
    band = lathe("tf_band", [(0.131, 0.012), (0.143, 0.018), (0.146, 0.085), (0.134, 0.093)], seg=96)
    for v in band.data.vertices:
        v.co.x *= 1.12
    band.data.materials.append(HAT_GOLD)
    parts.append(band)
    # fan ornament on the band front: 5 petals + boss
    for k in range(5):
        ang = math.radians(-60 + 30 * k)
        p = bpy.data.objects.new("tf_petal", None)
        bm = bmesh.new()
        L, W0, W1 = 0.10, 0.012, 0.042
        vs = [bm.verts.new(c) for c in ((-W0 / 2, 0, 0), (W0 / 2, 0, 0), (W1 / 2, 0, L), (-W1 / 2, 0, L))]
        f = bm.faces.new(vs)
        ex = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, verts=[e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)], vec=(0, 0.008, 0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.scale(bm, vec=(S, S, S), verts=bm.verts)
        pm = bpy.data.meshes.new("tf_petal"); bm.to_mesh(pm); bm.free()
        p = bpy.data.objects.new("tf_petal", pm); bpy.context.collection.objects.link(p)
        p.location = (0, 0.152 * S, 0.04 * S)
        p.rotation_euler = (0, ang, 0)
        pm.materials.append(HAT_GOLD)
        parts.append(p)
    boss = sphere("tf_boss", 0.024 * S, (0, 0.164 * S, 0.04 * S)); boss.data.materials.append(HAT_GOLD); parts.append(boss)
    # gold ornament at the V of the brim (figure front)
    tipz = brim_Z(0, 1.0)
    orn = sphere("tf_vorn", 0.022 * S, (0, (brim_R(0) - 0.03) * S, (tipz + 0.02) * S))
    orn.scale = (1.8, 0.7, 0.6); orn.data.materials.append(HAT_GOLD); parts.append(orn)
    # ace of spades tucked upright in the band, front-right, standing above the crown
    cw, ch, ct = 0.095 * S, 0.14 * S, 0.004 * S
    cbm = bmesh.new()
    bmesh.ops.create_cube(cbm, size=1.0)
    bmesh.ops.scale(cbm, vec=(cw, ct, ch), verts=cbm.verts)
    sp_ = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        hx = 16 * math.sin(t) ** 3
        hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        sp_.append((hx * 0.0015 * S, -hy * 0.0015 * S + 0.012 * S))
    for sgn in (-1,):   # ink on the outer face only; the back of the card stays plain (figure back view)
        vs = [cbm.verts.new((x, sgn * (ct / 2 + 0.0008), y)) for x, y in sp_]
        f = cbm.faces.new(vs if sgn < 0 else vs[::-1]); f.material_index = 1
        st = [cbm.verts.new((x, sgn * (ct / 2 + 0.0008), y)) for x, y in ((-0.011 * S, -0.03 * S), (0.011 * S, -0.03 * S), (0, -0.004 * S))]
        f2 = cbm.faces.new(st if sgn < 0 else st[::-1]); f2.material_index = 1
    cme = bpy.data.meshes.new("tf_card"); cbm.to_mesh(cme); cbm.free()
    cme.materials.append(CARD_WHITE); cme.materials.append(CARD_INK)
    card = bpy.data.objects.new("tf_card", cme); bpy.context.collection.objects.link(card)
    a = math.radians(38)
    card.location = (1.12 * 0.142 * S * math.sin(a), 0.142 * S * math.cos(a), 0.19 * S)
    card.rotation_euler = (math.radians(-8), 0, -a + math.pi)
    parts.append(card)
    root = bpy.data.objects.new("tf_hat", None); bpy.context.collection.objects.link(root)
    for p in parts:
        p.parent = root
        if p.type == "MESH":
            for pl in p.data.polygons:
                pl.use_smooth = True
    return root
