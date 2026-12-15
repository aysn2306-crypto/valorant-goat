"""scene_kit: the parts every player move reuses. A low-poly body with painted kit, real garments that are
checked, a basketball half court with a hoop, a dim arena, lights, camera presets and the PS1 look.

Only the player's own numbers change between moves: pass them in a spec (see `dress_player`).
Court frame: origin on the floor under the rim centre, +y toward half court, +z up, +x to the offence's left.
Rig frame at rest: the body faces -y, its left is +x (Rigify and MPFB default).

Lessons this file bakes in (each one came from a note on an earlier draft):
- A jersey reads as a dress when it runs into the shorts. The jersey ends INSIDE a waistband in another colour,
  the shorts are their own garment, and the jersey has straps that go over the top of the shoulders.
- Sleeve, socks, wristband, headband, hair cap and beard are PAINTED on the body's own faces, so skin can never
  show through them. Body faces under a real garment are painted in the garment's colour as well.
- Hems are cut into the low-poly mesh as real edges before painting, or they come out as saw teeth.
- Hair that hangs to the shoulders was wrong for a short cut: twists are short stubs, and `dress_player` returns
  the lowest hair height so a check can hold it above the nape.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector, kdtree

import jumpshot_kit as jk

# ---------------------------------------------------------------- colours and materials


def lin(h):
    """'#rrggbb' -> linear rgb"""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def flat_mat(name, hexcol, emit=0.0):
    """Matte, no highlight: the PS1 look is flat colour per face."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    rgb = lin(hexcol)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


def ball_mat(name="ball_mat", hexcol="#c5561f", seam="#17100d", radius=jk.BALL_R):
    """Orange ball with dark seams drawn from the ball's own coordinates, so they turn with the backspin."""
    m = flat_mat(name, hexcol)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    sc = N.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    sc.inputs["Scale"].default_value = 1.0 / radius
    L.new(tc.outputs["Object"], sc.inputs[0])
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(sc.outputs[0], sep.inputs[0])

    def mth(op, a, v=None):
        n = N.new("ShaderNodeMath")
        n.operation = op
        L.new(a, n.inputs[0])
        if v is not None:
            n.inputs[1].default_value = v
        return n.outputs[0]

    col = None
    for fac in (mth("LESS_THAN", mth("ABSOLUTE", sep.outputs["X"]), 0.06),
                mth("LESS_THAN", mth("ABSOLUTE", sep.outputs["Z"]), 0.06),
                mth("LESS_THAN", mth("ABSOLUTE", mth("SUBTRACT", mth("ABSOLUTE", sep.outputs["X"]), 0.64)), 0.05)):
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        L.new(fac, mx.inputs[0])
        if col is None:
            mx.inputs[6].default_value = (*lin(hexcol), 1)
        else:
            L.new(col, mx.inputs[6])
        mx.inputs[7].default_value = (*lin(seam), 1)
        col = mx.outputs[2]
    L.new(col, b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- low-poly body


def dominant_groups(body, prefix="DEF-"):
    """per vertex: name of the heaviest deform group ('' when it has none)"""
    names = {g.index: g.name for g in body.vertex_groups}
    out = []
    for v in body.data.vertices:
        best, bw = "", 0.0
        for g in v.groups:
            n = names[g.group]
            if n.startswith(prefix) and g.weight > bw:
                best, bw = n, g.weight
        out.append(best)
    return out


def lowpoly_body(body, rig, ratio=0.05, keep_groups=("body",), detail=None, cuts=(), max_influences=4, rigid=None):
    """Collapse the body to a low-poly mesh IN THE REST POSE and give it clean weights.

    keep_groups: vertex groups whose vertices are the real skin (MPFB bodies also carry helper geometry).
    detail: [(member(co, dom) -> bool, origin, scale)], parts that keep more faces (hands 2 to 3, face 1.5).
    cuts: [(plane_co, plane_no, where(face_centre, dom) -> bool)], real edges for hems, cut after the collapse.
    rigid: {group name: bone name}; those vertices (eyes) follow one bone only.
    Weights come from the nearest vertex of the full mesh, at most `max_influences` per vertex, normalised
    (el4cteo rig_check fails a mesh with unweighted vertices or more than 4 influences).
    Returns (dominant deform group per new vertex, rigid group name or '' per new vertex)."""
    src = body.data
    names = [g.name for g in body.vertex_groups]
    keep_idx = {body.vertex_groups[n].index for n in keep_groups if n in body.vertex_groups}
    rigid = rigid or {}
    rigid_idx = {body.vertex_groups[n].index: b for n, b in rigid.items() if n in body.vertex_groups}
    dom_src = dominant_groups(body)
    skin = [v.index for v in src.vertices if any(e.group in keep_idx or e.group in rigid_idx for e in v.groups)]
    skin_set = set(skin)
    # full-mesh lookup for the weights
    kd = kdtree.KDTree(len(skin))
    for i in skin:
        kd.insert(src.vertices[i].co, i)
    kd.balance()

    # Collapse. Decimate spends faces by geometric error, so a part that must keep more faces (hands, face) is
    # blown up about a point first and shrunk back after. (The modifier's vertex group option was tried first: it
    # collapses the longest unprotected edges before anything else and ate the head.)
    me0 = src.copy()
    bm = bmesh.new()
    bm.from_mesh(me0)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in skin_set], context="VERTS")
    bm.to_mesh(me0)
    bm.free()
    tmp = bpy.data.objects.new("lp_tmp", me0)
    bpy.context.scene.collection.objects.link(tmp)
    marks = []
    for n, (member, origin, scale) in enumerate(detail or ()):
        vg = tmp.vertex_groups.new(name="lp_detail_%d" % n)
        o = Vector(origin)
        for v in me0.vertices:
            _, i, _ = kd.find(v.co)
            if member(v.co, dom_src[i]):
                vg.add([v.index], 1.0, "REPLACE")
                v.co = o + (v.co - o) * scale
        marks.append((vg.name, o, scale))
    d = tmp.modifiers.new("lowpoly", "DECIMATE")
    d.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = tmp.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    for name, o, scale in marks:
        gi = tmp.vertex_groups[name].index
        for v in me.vertices:
            if any(e.group == gi and e.weight > 0.5 for e in v.groups):
                v.co = o + (v.co - o) / scale
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(me0)

    # hems as real edges
    bm = bmesh.new()
    bm.from_mesh(me)
    for co, no, where in cuts:
        faces = []
        for f in bm.faces:
            c = f.calc_center_median()
            _, i, _ = kd.find(c)
            if where(c, dom_src[i]):
                faces.append(f)
        geom = set(faces)
        for f in faces:
            geom.update(f.edges)
            geom.update(f.verts)
        if geom:
            bmesh.ops.bisect_plane(bm, geom=list(geom), plane_co=Vector(co), plane_no=Vector(no).normalized(), dist=1e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()

    # the body object takes the new mesh; groups: deform groups plus whatever an Armature modifier masks with
    mask_groups = {m.vertex_group for m in body.modifiers if m.type == "ARMATURE" and m.vertex_group}
    old = body.data
    body.data = me
    for m in list(body.modifiers):
        if m.type == "MASK":
            body.modifiers.remove(m)
    for g in list(body.vertex_groups):
        if not (g.name.startswith("DEF-") or g.name in mask_groups):
            body.vertex_groups.remove(g)
        else:
            g.remove(list(range(len(me.vertices))))
    dom_new, tags = [], []
    for v in me.vertices:
        _, i, _ = kd.find(v.co)
        sv = old.vertices[i]
        rg = next((e.group for e in sv.groups if e.group in rigid_idx), None)
        tags.append(names[rg] if rg is not None else "")
        if rg is not None:
            body.vertex_groups[rigid_idx[rg]].add([v.index], 1.0, "REPLACE")
            dom_new.append(rigid_idx[rg])
            continue
        ws = sorted(((e.weight, names[e.group]) for e in sv.groups if names[e.group].startswith("DEF-") and e.weight > 0),
                    reverse=True)[:max_influences]
        tot = sum(w for w, _ in ws)
        if tot <= 0:        # a skin vertex nothing moves: hang it on the nearest weighted one's heaviest bone
            ws, tot = [(1.0, next(d for d in (dom_src[j] for _, j, _ in kd.find_n(v.co, 40)) if d))], 1.0
        for w, n in ws:
            body.vertex_groups[n].add([v.index], w / tot, "REPLACE")
        for e in sv.groups:
            if names[e.group] in mask_groups and e.weight > 0:
                body.vertex_groups[names[e.group]].add([v.index], e.weight, "REPLACE")
        dom_new.append(ws[0][1])
    for p in me.polygons:
        p.use_smooth = False
    return dom_new, tags


def face_info(body, dom):
    """[(face index, centre at rest, dominant deform group of the face)]"""
    out = []
    for p in body.data.polygons:
        ds = [dom[i] for i in p.vertices]
        out.append((p.index, p.center.copy(), max(set(ds), key=ds.count)))
    return out


def paint_faces(obj, dom, rules, default):
    """rules: [(material, where(centre, dom) -> bool)], the LAST rule that matches wins. Materials become slots."""
    me = obj.data
    mats = [default] + [m for m, _ in rules]
    slots = []
    for m in mats:
        if m.name not in slots:
            slots.append(m.name)
    me.materials.clear()
    for n in slots:
        me.materials.append(bpy.data.materials[n])
    for i, c, d in face_info(obj, dom):
        k = default.name
        for m, where in rules:
            if where(c, d):
                k = m.name
        me.polygons[i].material_index = slots.index(k)


def region_group(body, dom, name, where):
    """Vertex group for jk.make_garment from a face rule. Inner vertices get 1.0 (the body's Mask hides them),
    the edge ring 0.9 (still part of the garment, but the skin stays, so no gap opens at the hem)."""
    me = body.data
    inside = [where(c, d) for _, c, d in face_info(body, dom)]
    in_v, out_v = set(), set()
    for p in me.polygons:
        (in_v if inside[p.index] else out_v).update(p.vertices)
    g = body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
    g.remove(list(range(len(me.vertices))))
    edge = in_v & out_v
    g.add(sorted(in_v - edge), 1.0, "REPLACE")
    g.add(sorted(edge), 0.9, "REPLACE")
    return inside


def garment(body, rig, group, name, offset, shrink_offset=0.004, shape=None, mats=None, face_mat=None, refine=1,
            passes=2):
    """jk.make_garment plus what the low-poly look needs: the same Armature modifiers as the body (MPFB bodies
    use two), an optional reshape of the rest mesh (flare, looser waist), flat faces, material per face.
    shape(co, normal) -> new co. face_mat(centre) -> material name. The object is tagged for qa_report.
    refine: levels of flat subdivision between the Armature and the Shrinkwrap. A low-poly garment has so few
    vertices that the skin can bulge through the middle of a big face in a crease; the extra points are held above
    the skin too, and flat subdivision does not change the faceted look.
    passes: how many times the cloth is pushed above its skin. Where the skin folds onto itself (hip crease in a
    lunge, armpit), one push off the first fold can land under the second; an EVEN count settles it, an odd count
    flips it back (measured on SGA: 1 pass 0.6% of jersey verts inside, 2 passes 0.15%, 3 passes 0.6%)."""
    g = jk.make_garment(body, rig, group, name, offset=offset, shrink_offset=shrink_offset, hide_body=True)
    # The cloth is held above ITS OWN skin only (the body faces it was cut from, edge ring included). Held above the
    # whole body, a jersey vertex squeezed between the arm and the ribs is pushed "above" the arm, which is into the
    # ribs; own skin is also what the checks measure against (jk.inside_fraction, el4cteo garment --check).
    gi = body.vertex_groups[group].index
    sme = body.data.copy()
    sme.name = name + "_skin"
    bm = bmesh.new()
    bm.from_mesh(sme)
    dl = bm.verts.layers.deform.verify()
    keep = {v for v in bm.verts if v[dl].get(gi, 0.0) >= 0.5}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v in keep for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(sme)
    bm.free()
    skin = bpy.data.objects.new(name + "_skin", sme)
    for col in body.users_collection:
        col.objects.link(skin)
    skin.matrix_world = body.matrix_world.copy()
    for vg in body.vertex_groups:
        skin.vertex_groups.new(name=vg.name)
    skin.hide_render = True
    skin.display_type = "BOUNDS"        # not hidden in the viewport: a hidden target is never evaluated
    skin.parent = body.parent
    for o in (g, skin):
        sw = [(m.wrap_method, m.wrap_mode, m.offset) for m in o.modifiers if m.type == "SHRINKWRAP"]
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        for m in body.modifiers:
            if m.type != "ARMATURE":
                continue
            n = o.modifiers.new(m.name, "ARMATURE")
            n.object, n.vertex_group, n.invert_vertex_group = m.object, m.vertex_group, m.invert_vertex_group
            n.use_multi_modifier, n.use_deform_preserve_volume = m.use_multi_modifier, m.use_deform_preserve_volume
        if sw and refine:
            sd = o.modifiers.new("Refine", "SUBSURF")
            sd.subdivision_type, sd.levels, sd.render_levels = "SIMPLE", refine, refine
        for wm, mode, off in sw:
            for i in range(max(1, passes)):
                s = o.modifiers.new("KeepOutside" if i == 0 else "KeepOutside%d" % (i + 1), "SHRINKWRAP")
                s.target, s.wrap_method, s.wrap_mode, s.offset = skin, wm, mode, off
    twin = bpy.data.objects.get(body.name + "_collide")
    if twin is not None:
        bpy.data.objects.remove(twin)
    g["skin"] = skin.name
    me = g.data
    if shape is not None:
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.normal_update()
        for v in bm.verts:
            v.co = shape(v.co.copy(), v.normal.copy())
        bm.to_mesh(me)
        bm.free()
    if mats:
        me.materials.clear()
        for m in mats:
            me.materials.append(m)
        if face_mat is not None:
            idx = {m.name: i for i, m in enumerate(mats)}
            for p in me.polygons:
                p.material_index = idx[face_mat(p.center)]
    for p in me.polygons:
        p.use_smooth = False
    g["garment"] = True
    g.parent = body.parent
    return g


def sculpt_region(body, where, offset=0.012, smooth=2, floor=None, sole=None):
    """Swell part of the body mesh itself (shoes, pads, gloves): vertices picked by where(co) move out along their
    normals, are smoothed a little and never go under `floor`; `sole`: every picked vertex lower than this height
    is pressed flat onto the floor. A shoe made this way is the foot, so nothing can poke through it.
    (A shoe shell cut from a low-poly foot folded over the toes and failed the garment check in every frame.)"""
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.normal_update()
    vs = [v for v in bm.verts if where(v.co)]
    if sole is not None:
        for v in vs:
            if v.co.z < sole:
                v.co.z = floor if floor is not None else 0.0
    moves = [(v, v.co + v.normal * offset) for v in vs]
    for v, co in moves:
        v.co = co
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm, verts=vs, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    if floor is not None:
        for v in vs:
            v.co.z = max(v.co.z, floor)
    bm.normal_update()
    bm.to_mesh(body.data)
    bm.free()
    return len(vs)


def hair_stubs(body, rig, dom, where, bone, name="kit_hair_twists", count=26, length=(0.03, 0.05), radius=0.011,
               lean=Vector((0, 0.5, 0.25)), mat=None, seed=3):
    """Short tapered stubs on the scalp faces picked by where(centre, dom), rigid on `bone`. Spread evenly
    (farthest point first). Returns (object, lowest z at rest)."""
    rng = np.random.default_rng(seed)
    pts = [(c, body.data.polygons[i].normal.copy()) for i, c, d in face_info(body, dom) if where(c, d)]
    if not pts:
        return None, None
    chosen = [max(range(len(pts)), key=lambda k: pts[k][0].z)]
    dist = [(p[0] - pts[chosen[0]][0]).length for p in pts]
    while len(chosen) < min(count, len(pts)):
        k = max(range(len(pts)), key=lambda j: dist[j])
        chosen.append(k)
        dist = [min(dist[j], (pts[j][0] - pts[k][0]).length) for j in range(len(pts))]
    bm = bmesh.new()
    for k in chosen:
        c, n = pts[k]
        d = (n + lean * float(rng.uniform(0.3, 1.0))).normalized()
        ln = float(rng.uniform(*length))
        mtx = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mtx.translation = c + d * (ln / 2 - 0.006)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=radius, radius2=radius * 0.55, depth=ln, matrix=mtx)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    for col in body.users_collection:
        col.objects.link(o)
    vg = o.vertex_groups.new(name=bone)
    vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    o.modifiers.new("Armature", "ARMATURE").object = rig
    o.parent = body.parent
    if mat:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = False
    return o, min(v.co.z for v in me.vertices)


def flat_eyes(body, rig, bone, centres, white_mat, iris_mat, size=(0.028, 0.013), iris=0.011, name="kit_eyes"):
    """Two flat eyes (a white lozenge and a dark square in front of it) facing -y, rigid on the head bone.
    centres: [(x, y, z)] at rest, y a few millimetres in front of the face. At PS1 size an eye is 2 or 3 pixels,
    and the body's own eyeballs do not survive the collapse."""
    vs, fs, mi = [], [], []
    for cx, cy, cz in centres:
        for (w, h, dy, m) in ((size[0] / 2, size[1] / 2, 0.0, 0), (iris / 2, iris / 2, -0.0015, 1)):
            k = len(vs)
            vs += [(cx - w, cy + dy, cz), (cx, cy + dy, cz - h), (cx + w, cy + dy, cz), (cx, cy + dy, cz + h)] if m == 0 else \
                [(cx - w, cy + dy, cz - h), (cx + w, cy + dy, cz - h), (cx + w, cy + dy, cz + h), (cx - w, cy + dy, cz + h)]
            fs.append((k, k + 1, k + 2, k + 3))
            mi.append(m)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(white_mat)
    me.materials.append(iris_mat)
    for p, m in zip(me.polygons, mi):
        p.material_index = m
    o = bpy.data.objects.new(name, me)
    for col in body.users_collection:
        col.objects.link(o)
    o.vertex_groups.new(name=bone).add(list(range(len(vs))), 1.0, "REPLACE")
    o.modifiers.new("Armature", "ARMATURE").object = rig
    o.parent = body.parent
    return o


# ---------------------------------------------------------------- court, hoop, arena

NBA = dict(baseline=-1.6002, board=-0.381, ft=4.191, lane_half=2.4384, circle=1.8288, three=7.239, corner_x=6.7056,
           side_x=7.62, half=12.7254, restricted=1.2192, rim_z=3.048, rim_r=0.2286, line=0.05)


def _plane(name, x0, x1, y0, y1, z, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def _arc(name, cx, cy, r, a0, a1, w, z, mat, n=48):
    vs, fs = [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        for rr in (r - w / 2, r + w / 2):
            vs.append((cx + rr * math.cos(a), cy + rr * math.sin(a), z))
    for i in range(n):
        fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def _box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.rotation_euler = rot
    o.data.materials.append(mat)
    return o


def wood_mat(name, hex1, hex2, plank=0.23):
    m = flat_mat(name, hex1)
    N, L = m.node_tree.nodes, m.node_tree.links
    tc = N.new("ShaderNodeTexCoord")
    br = N.new("ShaderNodeTexBrick")
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 3.0
    br.inputs["Row Height"].default_value = plank
    br.inputs["Mortar Size"].default_value = 0.0
    br.inputs["Color1"].default_value = (*lin(hex1), 1)
    br.inputs["Color2"].default_value = (*lin(hex2), 1)
    br.offset = 0.37
    L.new(br.outputs["Color"], N["Principled BSDF"].inputs["Base Color"])
    return m


def court(pal=None, tiers=True, near_rows=8):
    """NBA half court (lines to the centre circle), painted lane, hoop with net, pad and a dark empty arena.
    No logos, no words. pal: colour overrides. near_rows: rows of seats on the -x side, kept low so a broadcast
    camera above them sees the floor."""
    P = dict(wood="#c08a4c", wood2="#a8743a", key="#0a5fa8", apron="#0a5fa8", line="#f3f0e6", seat="#1b2a4d",
             wall="#0b1222", pad="#0a3f7a", glass="#a9bcc8", rim="#e2531d", net="#eeeeea")
    P.update(pal or {})
    M = {k: flat_mat("court_" + k, v) for k, v in P.items() if k not in ("wood", "wood2")}
    M["wood"] = wood_mat("court_wood", P["wood"], P["wood2"])
    c, lw, objs = NBA, NBA["line"], []
    bl, ft, kw, sx = c["baseline"], c["ft"], c["lane_half"], c["side_x"]
    add = objs.append
    add(_plane("floor", -30, 30, -14, 44, 0.0, M["wood"]))
    add(_plane("apron_base", -sx - 1.6, sx + 1.6, bl - 2.2, bl, 0.001, M["apron"]))
    for s in (-1, 1):
        add(_plane("apron_side", s * sx, s * (sx + 1.6), bl, c["half"], 0.001, M["apron"]))
    add(_plane("key", -kw, kw, bl, ft, 0.002, M["key"]))
    z = 0.004
    for x in (-kw, kw):
        add(_plane("lane", x - lw / 2, x + lw / 2, bl, ft, z, M["line"]))
    add(_plane("ftline", -kw, kw, ft - lw / 2, ft + lw / 2, z, M["line"]))
    add(_plane("baseline", -sx, sx, bl - lw / 2, bl + lw / 2, z, M["line"]))
    add(_plane("halfline", -sx, sx, c["half"] - lw / 2, c["half"] + lw / 2, z, M["line"]))
    for x in (-sx, sx):
        add(_plane("sideline", x - lw / 2, x + lw / 2, bl, c["half"], z, M["line"]))
    add(_arc("ftcircle", 0, ft, c["circle"], 0, 360, lw, z, M["line"], n=64))
    add(_arc("restricted", 0, 0, c["restricted"], 0, 180, lw, z, M["line"], n=24))
    a = math.degrees(math.acos(c["corner_x"] / c["three"]))
    add(_arc("three", 0, 0, c["three"], a, 180 - a, lw, z, M["line"], n=72))
    yc = c["three"] * math.sin(math.radians(a))
    for x in (-c["corner_x"], c["corner_x"]):
        add(_plane("corner3", x - lw / 2, x + lw / 2, bl, yc, z, M["line"]))
    add(_arc("centre", 0, c["half"], c["circle"], 180, 360, lw, z, M["line"], n=32))
    # hoop: board 6 ft by 3.5 ft, rim 18 in across, a net that is a short wire cone
    add(_box("backboard", (0, c["board"] - 0.02, 2.9 + 0.5334), (1.8288, 0.04, 1.0668), M["glass"]))
    add(_box("board_square", (0, c["board"] + 0.003, c["rim_z"] + 0.23), (0.61, 0.006, 0.46), M["line"]))
    bpy.ops.mesh.primitive_torus_add(major_radius=c["rim_r"], minor_radius=0.012, major_segments=12, minor_segments=4,
                                     location=(0, 0, c["rim_z"]))
    r = bpy.context.object
    r.name = "rim"
    r.data.materials.append(M["rim"])
    add(r)
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=c["rim_r"], radius2=0.13, depth=0.42, end_fill_type="NOTHING",
                                    location=(0, 0, c["rim_z"] - 0.21), rotation=(math.pi, 0, 0))
    n = bpy.context.object
    n.name = "net"
    n.data.materials.append(M["net"])
    w = n.modifiers.new("wire", "WIREFRAME")
    w.thickness = 0.012
    add(n)
    add(_box("stanchion_pad", (0, bl - 1.5, 1.1), (0.9, 1.2, 2.2), M["pad"]))
    add(_box("stanchion_arm", (0, bl - 0.25, 2.95), (0.25, 2.6, 0.25), M["wall"], rot=(math.radians(14), 0, 0)))
    if tiers:
        def rows(name, cx, cy, rot, width, count):
            for i in range(count):
                step = Vector((math.sin(rot), -math.cos(rot), 0)) * (i * 0.85)
                add(_box("%s_%02d" % (name, i), (cx + step.x, cy + step.y, 0.8 + i * 0.45), (width, 0.85, 0.45), M["seat"],
                         rot=(0, 0, rot)))
        rows("seats_base", 0, bl - 4.2, 0.0, 70, 26)
        rows("seats_far", 0, 2 * c["half"] - bl + 4.2, math.pi, 70, 26)
        rows("seats_left", sx + 3.4, c["half"], math.pi / 2, 70, 26)
        rows("seats_near", -sx - 3.4, c["half"], -math.pi / 2, 70, near_rows)
    return objs


def arena_lights(scene, target, pool=0.15, ambient=0.25, warm=(1.0, 0.93, 0.82), hard=True):
    """One warm pool of light on the player, a cool rim light and a soft fill, plus even ambient light that the
    camera sees as near black (a dim arena, never a bright sky)."""
    w = bpy.data.worlds.new("arena")
    w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links
    bg = N["Background"]
    lp = N.new("ShaderNodeLightPath")
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    mx.inputs[6].default_value = (ambient, ambient * 0.97, ambient * 0.94, 1)
    mx.inputs[7].default_value = (0.006, 0.008, 0.014, 1)
    L.new(mx.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = 1.0
    scene.world = w
    tx, ty = target[0], target[1]

    def spot(name, loc, energy, size, color=warm):
        d = bpy.data.lights.new(name, "SPOT")
        d.energy, d.spot_size, d.spot_blend, d.color = energy, math.radians(size), 0.3, color
        d.shadow_soft_size = 0.0 if hard else 0.35
        o = bpy.data.objects.new(name, d)
        scene.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (Vector((tx, ty, 1.0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return o
    return [spot("L_key", (tx - 2.5, ty - 3.5, 13.0), 60000 * pool, 50),
            spot("L_rim", (tx + 6.0, ty + 5.0, 9.0), 16000 * pool, 46, color=(0.65, 0.78, 1.0)),
            spot("L_fill", (tx - 7.0, ty + 1.0, 4.0), 2500 * pool, 70, color=(0.8, 0.86, 1.0))]


# ---------------------------------------------------------------- cameras and the PS1 look


def ps1_render_settings(scene, size=(270, 480), samples=48):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.max_bounces = 2
    scene.cycles.filter_width = 0.5
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"


def look_camera(scene, name, loc, target, focal_px=None, lens=50.0):
    """Camera at loc looking at target. focal_px: focal length in pixels of the RENDER size (matches a real
    camera's zoom after a crop), else lens in mm."""
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_fit = "AUTO"
    cam.data.lens = focal_px * cam.data.sensor_width / max(scene.render.resolution_x, scene.render.resolution_y) if focal_px else lens
    cam.data.clip_end = 300
    return cam


def preset_cameras(centre, facing, dist=6.0, height=1.2, look_z=1.25):
    """Positions for the standard review angles around a player. centre: his floor spot; facing: unit vector he
    faces (toward the rim). Returns {name: (location, target)}; 'right' and 'left' are HIS right and left."""
    f = Vector((facing[0], facing[1], 0)).normalized()
    left = Vector((0, 0, 1)).cross(f)
    c = Vector((centre[0], centre[1], 0))
    t = c + Vector((0, 0, look_z))
    up = Vector((0, 0, height))
    return {"front": (c + f * dist + up, t), "behind": (c - f * dist + up, t), "left": (c + left * dist + up, t),
            "right": (c - left * dist + up, t), "front_right": (c + (f - left).normalized() * dist + up, t),
            "front_left": (c + (f + left).normalized() * dist + up, t)}


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])


def ps1_post(rgb_u8, scale=4):
    """Ordered dither to 5 bits a channel, then a hard (nearest) upscale. rgb_u8: HxWx3 uint8 array."""
    a = rgb_u8.astype(np.int16)
    t = np.tile(BAYER, (a.shape[0] // 4 + 1, a.shape[1] // 4 + 1))[:a.shape[0], :a.shape[1], None]
    a = np.clip(((a + (t - 7.5) * 0.5) // 8) * 8 + 4, 0, 255).astype(np.uint8)
    return a.repeat(scale, axis=0).repeat(scale, axis=1) if scale > 1 else a
