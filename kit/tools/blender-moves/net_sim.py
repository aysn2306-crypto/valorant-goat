"""net_sim.py: a regulation basketball net as a baked Blender cloth sim, pushed by a keyframed ball.

The ball keeps its own keyframes (it is a kinematic Collision object); only the net reacts.
Run headless with the bpy module or Blender itself:
  python -I net_sim.py IN.blend OUT.blend [options]
  blender -b --factory-startup -noaudio --python net_sim.py -- IN.blend OUT.blend [options]
Writes OUT.blend (net baked into an in-file point cache) and OUT.netsim.json (the report).
Never runs scripts stored in IN.blend (opened with use_scripts=False).
"""
import argparse, json, math, os, sys, time

import bpy
import numpy as np
from mathutils import Vector

# Regulation numbers (sources: README.md, "Net sim")
RING_INNER_R = 0.2286   # 18 in inside diameter (NBA Rule 1, NCAA 1-14.1); FIBA 450-459 mm
RING_TUBE_R = 0.0079    # bar max 5/8 in diameter (NCAA 1-14.2); FIBA 16-20 mm
BALL_R = 0.1194         # size 7: 29.5 in (750 mm) circumference
# Blender's cloth solver ignores scene fps: one frame is sqrt(0.001) s = 1/31.6 s inside it
# (gravity is scaled by 0.001 per frame^2). Measured: a free cloth fell 4.44 m in 30 frames at
# any fps; at 60 fps it should fall 1.23 m. time_scale = real frame time / CLOTH_FRAME_S fixes it.
CLOTH_FRAME_S = math.sqrt(0.001)


def parse_args():
    argv = sys.argv[1:]
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--ball", default="auto", help="ball object name (auto: animated mesh named like ball)")
    ap.add_argument("--rim", default="auto", help="ring object name, mesh or empty (auto: named like rim/ring, ~3.05 m)")
    ap.add_argument("--frames", nargs=2, type=int, metavar=("FIRST", "LAST"),
                    help="bake range (default: 20 frames before the ball nears the net to the scene end)")
    ap.add_argument("--loops", type=int, default=12, help="loops on the ring (FIBA 1.3.1: 12)")
    ap.add_argument("--length", type=float, default=0.43, help="hanging net length in m (FIBA 0.40-0.45)")
    ap.add_argument("--rows", type=int, default=8, help="vertex rows of the diamond mesh below the loops")
    ap.add_argument("--bottom-radius", type=float, default=0.125, help="built bottom opening radius in m")
    ap.add_argument("--subdiv", type=int, default=2, help="segments per cord (2 = one bend point per cord)")
    ap.add_argument("--cord", type=float, default=0.005, help="cord thickness in m (Wireframe)")
    ap.add_argument("--mass", type=float, default=0.15, help="whole net mass in kg (guess)")
    ap.add_argument("--quality", type=int, default=45, help="cloth steps per frame (15 let cords into a 7 m/s ball)")
    ap.add_argument("--settle", type=int, default=150, help="frames of the no-ball settle pass")
    ap.add_argument("--replace-net", default=None, help="old net to hide (its material is reused)")
    ap.add_argument("--ring-collision", action="store_true", help="also make the ring a collider for the net")
    ap.add_argument("--friction", type=float, default=5.0, help="ball-net friction (Collision cloth_friction)")
    ap.add_argument("--shear", type=float, default=1.5, help="diamond shear stiffness (x5 near the ring)")
    ap.add_argument("--air", type=float, default=0.6, help="cloth air damping")
    ap.add_argument("--self-collision", type=float, default=0.0, metavar="DIST",
                    help="cord-cord self collision distance in m (0 = off)")
    ap.add_argument("--collision-quality", type=int, default=8, help="collision passes per step")
    ap.add_argument("--gap", type=float, default=0.003, help="ball collider outer thickness in m (cloth adds 3 mm)")
    ap.add_argument("--tension", type=float, default=300.0, help="cord tension stiffness")
    ap.add_argument("--impulse-clamp", type=float, default=0.0, help="cloth collision impulse clamp (0 = off)")
    ap.add_argument("--name", default="netsim_net")
    return ap.parse_args(argv)


def log(*a):
    print("[net_sim]", *a, flush=True)


# ---------------------------------------------------------------- scene lookups
def obj_world_verts(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    ev.to_mesh_clear()
    co = co.reshape(-1, 3)
    m = np.array(ob.matrix_world)
    return co @ m[:3, :3].T + m[:3, 3]


def is_animated(ob):
    o = ob
    while o is not None:
        if o.animation_data and (o.animation_data.action or o.animation_data.nla_tracks):
            return True
        o = o.parent
    return bool(ob.constraints)


def find_ball(name):
    sc = bpy.context.scene
    if name != "auto":
        ob = bpy.data.objects.get(name)
        if ob is None:
            sys.exit(f"[net_sim] no object named {name!r}")
        return ob
    best = None
    for ob in sc.objects:
        if ob.type != "MESH" or "ball" not in ob.name.lower():
            continue
        size = max(ob.dimensions)
        score = abs(size - 2 * BALL_R) + (0 if is_animated(ob) else 1.0)
        if best is None or score < best[0]:
            best = (score, ob)
    if best is None:
        sys.exit("[net_sim] no ball found: pass --ball NAME")
    return best[1]


def ball_local_center_radius(ball):
    co = np.array([v.co[:] for v in ball.data.vertices])
    c = (co.min(0) + co.max(0)) / 2
    r = float(np.linalg.norm(co - c, axis=1).max())
    return Vector(c), r


def track_ball(ball, f0, f1):
    sc = bpy.context.scene
    lc, lr = ball_local_center_radius(ball)
    out = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        mw = ball.matrix_world
        out[f] = np.array(mw @ lc)
    scale = max(abs(s) for s in ball.matrix_world.to_scale())
    return out, lr * scale


def ring_from_object(ob):
    if ob.type == "EMPTY":
        c = ob.matrix_world.translation
        return dict(obj=ob.name, kind="empty", center=np.array(c), inner_r=RING_INNER_R, tube_r=RING_TUBE_R,
                    note="empty: regulation ring assumed, centred on the empty")
    if ob.type != "MESH" or len(ob.data.vertices) < 8:
        return None
    co = obj_world_verts(ob)
    lo, hi = co.min(0), co.max(0)
    ext = hi - lo
    if not (0.40 < ext[0] < 0.62 and 0.40 < ext[1] < 0.62 and ext[2] < 0.07):
        return None
    c = (lo + hi) / 2
    rxy = np.linalg.norm(co[:, :2] - c[:2], axis=1)
    inner, outer = float(rxy.min()), float(rxy.max())
    tube = max(ext[2] / 2, 0.003)
    return dict(obj=ob.name, kind="mesh", center=c, inner_r=inner, tube_r=float(tube), outer_r=outer,
                note="ring measured from mesh")


def find_rim(name, track):
    sc = bpy.context.scene
    cands = []
    for ob in sc.objects:
        if name != "auto":
            if ob.name != name:
                continue
        elif not any(k in ob.name.lower() for k in ("rim", "ring", "hoop")):
            continue
        r = ring_from_object(ob)
        if r is None or not (2.7 < r["center"][2] < 3.4):
            if name != "auto":
                sys.exit(f"[net_sim] {name!r} does not look like a ring at about 3.05 m")
            continue
        cands.append(r)
    if not cands:
        sys.exit("[net_sim] no rim found: pass --rim NAME")
    # the ring the ball passes closest to (horizontal distance when the ball is near ring height)
    def miss(r):
        best = 1e9
        for p in track.values():
            if abs(p[2] - r["center"][2]) < 0.5:
                best = min(best, float(np.linalg.norm(p[:2] - r["center"][:2])))
        return best
    # nearest to the ball's path; a real ring mesh wins over an empty at the same place
    cands.sort(key=lambda r: (round(miss(r) / 0.1), 0 if r["kind"] == "mesh" else 1, miss(r)))
    r = cands[0]
    r["ball_miss_xy"] = miss(r)
    return r


# ---------------------------------------------------------------- net mesh
def build_net(ring, length, loops, rows, r_bot, subdiv):
    """Diamond net: rows of `loops` knots, every other row turned half a step, each knot tied to the
    two nearest knots of the next row. Faces are the diamonds (their edges are the cords)."""
    N, K = loops, rows
    c = ring["center"]
    r_top = ring["inner_r"] + ring["tube_r"]            # loops hang under the bar's centre line
    z_top = c[2] - ring["tube_r"] - 0.004
    knots = []
    for k in range(K + 1):
        t = k / K
        s = 1 - (1 - t) ** 1.8                           # narrows fast under the ring, then nearly straight
        r = r_top + (r_bot - r_top) * s
        z = z_top - length * t
        for i in range(N):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / N
            knots.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), z))
    kid = lambda k, i: k * N + (i % N)
    faces = []
    for k in range(1, K):
        for i in range(N):
            if k % 2 == 1:   # rows k-1, k+1 at angle i; row k at i-0.5, i+0.5
                f = [kid(k - 1, i), kid(k, i), kid(k + 1, i), kid(k, i - 1)]
            else:            # rows k-1, k+1 at angle i+0.5; row k at i, i+1
                f = [kid(k - 1, i), kid(k, i + 1), kid(k + 1, i), kid(k, i)]
            faces.append(f)
    verts = [Vector(v) for v in knots]
    # split every cord into `subdiv` segments; shared edges get the same new verts
    mid = {}
    def cord_points(a, b):
        key = (min(a, b), max(a, b))
        if key not in mid:
            ids = []
            for s in range(1, subdiv):
                verts.append(verts[key[0]].lerp(verts[key[1]], s / subdiv))
                ids.append(len(verts) - 1)
            mid[key] = ids
        ids = mid[key]
        return ids if a == key[0] else ids[::-1]
    polys = []
    for f in faces:
        p = []
        for j in range(4):
            a, b = f[j], f[(j + 1) % 4]
            p.append(a)
            p.extend(cord_points(a, b))
        polys.append(p)
    # orient faces outward (normal away from the axis)
    co = np.array([v[:] for v in verts])
    for idx, p in enumerate(polys):
        pts = co[p]
        n = np.zeros(3)
        for j in range(len(p)):
            n += np.cross(pts[j], pts[(j + 1) % len(p)])
        out = pts.mean(0) - np.array([c[0], c[1], pts.mean(0)[2]])
        if np.dot(n, out) < 0:
            polys[idx] = p[::-1]
    pin = list(range(N))                                   # the 12 loops on the ring
    knot_t = {kid(k, i): k / K for k in range(K + 1) for i in range(N)}
    return verts, polys, pin, knot_t, dict(r_top=r_top, z_top=z_top, r_bot=r_bot, knots=len(knots))


def make_net_object(name, verts, polys, ring, coll):
    c = Vector(ring["center"])
    me = bpy.data.meshes.new(name)
    me.from_pydata([v - c for v in verts], [], polys)
    me.validate()
    me.update()
    ob = bpy.data.objects.new(name, me)
    ob.location = c
    coll.objects.link(ob)
    return ob


# ---------------------------------------------------------------- cloth
def bake_cache(ob, pc):
    sc = bpy.context.scene
    t = time.time()
    with bpy.context.temp_override(scene=sc, active_object=ob, object=ob, point_cache=pc):
        r = bpy.ops.ptcache.bake(bake=True)
    return r, time.time() - t


def free_cache(ob, pc):
    sc = bpy.context.scene
    with bpy.context.temp_override(scene=sc, active_object=ob, object=ob, point_cache=pc):
        bpy.ops.ptcache.free_bake()


def net_positions(net, frame):
    sc = bpy.context.scene
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = net.evaluated_get(dg)
    me = ev.data
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    m = np.array(net.matrix_world)
    return co @ m[:3, :3].T + m[:3, 3]


def seg_dist(c, A, B):
    AB = B - A
    L2 = np.maximum((AB * AB).sum(1), 1e-12)
    t = np.clip(((c - A) * AB).sum(1) / L2, 0, 1)
    P = A + AB * t[:, None]
    return np.linalg.norm(c - P, axis=1)


def main():
    a = parse_args()
    t_all = time.time()
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.inp), load_ui=False, use_scripts=False)
    sc = bpy.context.scene
    fps = sc.render.fps / sc.render.fps_base
    f_s, f_e = sc.frame_start, sc.frame_end

    ball = find_ball(a.ball)
    track, rb = track_ball(ball, f_s, f_e)
    ring = find_rim(a.rim, track)
    log(f"ball {ball.name!r} radius {rb:.4f} m; ring {ring['obj']!r} ({ring['kind']}) centre "
        f"{np.round(ring['center'], 4).tolist()} inner r {ring['inner_r']:.4f} bar r {ring['tube_r']:.4f}; fps {fps:.3f}")

    # where the ball first nears the net (cylinder around it)
    c = ring["center"]
    r_top = ring["inner_r"] + ring["tube_r"]
    near = [f for f, p in sorted(track.items())
            if np.linalg.norm(p[:2] - c[:2]) < r_top + rb + 0.05
            and c[2] - a.length - rb - 0.05 < p[2] < c[2] + rb + 0.05]
    first_near = near[0] if near else None
    if a.frames:
        F0, F1 = a.frames
    else:
        F0 = max(f_s, (first_near or f_s) - 20)
        F1 = f_e
    if F1 - F0 < 2:
        sys.exit(f"[net_sim] frame range {F0}-{F1} too short")
    if F1 > f_e or F0 < f_s:
        track.update(track_ball(ball, min(F0, f_s), max(F1, f_e))[0])

    # net
    coll = ball.users_collection[0] if ball.users_collection else sc.collection
    old = bpy.data.objects.get(a.replace_net) if a.replace_net else None
    if a.replace_net and old is None:
        sys.exit(f"[net_sim] --replace-net {a.replace_net!r} not found")
    if old is not None and old.users_collection:
        coll = old.users_collection[0]
    verts, polys, pin, knot_t, geo = build_net(ring, a.length, a.loops, a.rows, a.bottom_radius, a.subdiv)
    net = make_net_object(a.name, verts, polys, ring, coll)
    n = len(net.data.vertices)
    # vertex groups: pin (loops) and stiff (semi-rigid upper section, FIBA 1.3.2)
    vg_pin = net.vertex_groups.new(name="netsim_pin")
    vg_pin.add(pin, 1.0, "REPLACE")
    vg_stiff = net.vertex_groups.new(name="netsim_stiff")
    zs = np.array([v.co.z for v in net.data.vertices])
    ztop, zbot = zs.max(), zs.min()
    for i, z in enumerate(zs):
        t = (ztop - z) / max(ztop - zbot, 1e-6)
        w = max(0.0, 1.0 - t / 0.45) ** 1.5                 # stiff near the ring, free below ~45 %
        if w > 0:
            vg_stiff.add([i], float(w), "REPLACE")
    # material
    if old is not None and old.data.materials:
        for m in old.data.materials:
            net.data.materials.append(m)
    else:
        mat = bpy.data.materials.get("netsim_cord") or bpy.data.materials.new("netsim_cord")
        mat.diffuse_color = (0.92, 0.92, 0.9, 1)
        try:
            mat.use_nodes = True
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.85, 0.85, 0.83, 1)
                bsdf.inputs["Roughness"].default_value = 0.7
        except Exception:
            pass
        net.data.materials.append(mat)

    # cloth
    cm = net.modifiers.new("Cloth", "CLOTH")
    s = cm.settings
    s.quality = a.quality
    s.time_scale = (1.0 / fps) / CLOTH_FRAME_S
    s.mass = a.mass / n
    s.air_damping = 1.5
    # LINEAR, not ANGULAR: with ANGULAR the non-planar diamond faces crumple (measured: the net shrank
    # from 0.43 to 0.32 m long, bottom radius 0.125 to 0.06 m, and never stopped jittering)
    s.bending_model = "LINEAR"
    s.tension_stiffness = a.tension
    s.tension_stiffness_max = a.tension
    s.compression_stiffness = 8.0
    s.compression_stiffness_max = 8.0
    s.shear_stiffness = a.shear
    s.shear_stiffness_max = a.shear * 5
    s.vertex_group_shear_stiffness = "netsim_stiff"
    s.bending_stiffness = 0.02
    s.bending_stiffness_max = 2.0
    s.vertex_group_bending = "netsim_stiff"
    s.tension_damping = 5.0
    s.compression_damping = 5.0
    s.shear_damping = 5.0
    s.bending_damping = 0.5
    s.vertex_group_mass = "netsim_pin"
    s.pin_stiffness = 1.0
    cs = cm.collision_settings
    cs.use_collision = True
    cs.distance_min = 0.003
    cs.collision_quality = a.collision_quality
    cs.impulse_clamp = a.impulse_clamp
    cs.use_self_collision = False          # off for the settle pass; see --self-collision
    wf = net.modifiers.new("Wireframe", "WIREFRAME")
    wf.thickness = a.cord
    wf.use_replace = True
    wf.use_even_offset = False              # True spikes at folded diamonds (seen on v10 frame 148)
    wf.use_boundary = True
    wf.use_relative_offset = False
    wf.offset = 0.0

    # pass 1: settle under gravity with no colliders, so the net is at rest when the shot starts
    empty_coll = bpy.data.collections.new("netsim_no_colliders")
    cs.collection = empty_coll
    wf.show_viewport = False
    s.air_damping = 10.0
    s.quality = 10                          # nothing collides here; the rest state does not depend on steps
    pc = cm.point_cache
    pc.frame_start = 1
    pc.frame_end = 1 + a.settle
    r1, t_settle = bake_cache(net, pc)
    built = np.array([v.co[:] for v in net.data.vertices])
    settled_w = net_positions(net, 1 + a.settle)
    prev_w = net_positions(net, a.settle)
    settle_speed = float(np.linalg.norm(settled_w - prev_w, axis=1).max() * fps)
    free_cache(net, pc)
    s.air_damping = a.air
    s.quality = a.quality
    settled = settled_w - np.array(net.matrix_world.translation)
    # Basis = settled shape (start state), key netsim_rest = built shape (spring rest lengths)
    net.shape_key_add(name="Basis", from_mix=False)
    rest_key = net.shape_key_add(name="netsim_rest", from_mix=False)
    rest_key.value = 0.0
    flat = settled.reshape(-1)
    net.data.vertices.foreach_set("co", flat)
    net.data.shape_keys.key_blocks["Basis"].data.foreach_set("co", flat)
    rest_key.data.foreach_set("co", built.reshape(-1))
    net.data.update()
    s.rest_shape_key = rest_key
    bpy.data.collections.remove(empty_coll)

    # colliders: the ball (kinematic, keeps its keys), optionally the ring
    colliders = bpy.data.collections.get("netsim_colliders") or bpy.data.collections.new("netsim_colliders")
    colliders.use_fake_user = True          # not linked to the scene: without this it is dropped on save
    if ball.name not in colliders.objects:
        colliders.objects.link(ball)
    def make_collider(ob, outer):
        md = next((m for m in ob.modifiers if m.type == "COLLISION"), None) or ob.modifiers.new("Collision", "COLLISION")
        ob.collision.use = True
        ob.collision.thickness_outer = outer
        ob.collision.thickness_inner = 0.02
        ob.collision.damping = 0.2
        ob.collision.cloth_friction = a.friction
        ob.collision.use_culling = True
        ob.collision.use_normal = False
        return md
    make_collider(ball, a.gap)
    ring_coll_obj = None
    if a.ring_collision:
        rob = bpy.data.objects.get(ring["obj"])
        if rob is not None and rob.type == "MESH":
            ring_coll_obj = rob
        else:
            me = bpy.data.meshes.new("netsim_ring_collider")
            import bmesh
            bm = bmesh.new()
            R, rt = ring["inner_r"] + ring["tube_r"], ring["tube_r"]
            nu, nv = 48, 8
            vs = []
            for u in range(nu):
                for v_ in range(nv):
                    au, av = 2 * math.pi * u / nu, 2 * math.pi * v_ / nv
                    vs.append(bm.verts.new(((R + rt * math.cos(av)) * math.cos(au), (R + rt * math.cos(av)) * math.sin(au), rt * math.sin(av))))
            for u in range(nu):
                for v_ in range(nv):
                    bm.faces.new([vs[u * nv + v_], vs[((u + 1) % nu) * nv + v_], vs[((u + 1) % nu) * nv + (v_ + 1) % nv], vs[u * nv + (v_ + 1) % nv]])
            bm.to_mesh(me); bm.free()
            ring_coll_obj = bpy.data.objects.new("netsim_ring_collider", me)
            ring_coll_obj.location = Vector(ring["center"])
            ring_coll_obj.hide_render = True
            ring_coll_obj.display_type = "WIRE"
            coll.objects.link(ring_coll_obj)
        make_collider(ring_coll_obj, 0.002)
        ring_coll_obj.collision.cloth_friction = 1.0
        if ring_coll_obj.name not in colliders.objects:
            colliders.objects.link(ring_coll_obj)
    cs.collection = colliders
    if a.self_collision > 0:
        cs.use_self_collision = True
        cs.self_distance_min = a.self_collision
        cs.self_friction = 2.0

    # pass 2: the shot
    pc.frame_start = F0
    pc.frame_end = F1
    r2, t_bake = bake_cache(net, pc)
    log(f"bake {F0}-{F1}: {r2} in {t_bake:.1f} s (settle pass {t_settle:.1f} s); baked={pc.is_baked}")

    # ---------------------------------------------------------------- report
    E = np.array([e.vertices[:] for e in net.data.edges])
    rest_len = np.linalg.norm(built[E[:, 0]] - built[E[:, 1]], axis=1)
    pinset = set(pin)
    free_ids = np.array([i for i in range(n) if i not in pinset])
    ring_c = ring["center"]
    ring_top = ring_c[2] + ring["tube_r"]
    P0 = net_positions(net, F0)
    rows = []
    prev = P0
    for f in range(F0, F1 + 1):
        P = net_positions(net, f)
        cb = track[f]
        d = seg_dist(cb, P[E[:, 0]], P[E[:, 1]])
        dv = np.linalg.norm(P - cb, axis=1)
        disp = np.linalg.norm(P - P0, axis=1)
        through = d < rb - 0.003
        stretch = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) / rest_len
        rows.append(dict(
            frame=f, ball=[round(float(x), 4) for x in cb],
            min_cord_dist_mm=round(float((d.min() - rb) * 1000), 1),
            cords_through_ball=int(through.sum()),
            max_depth_mm=round(float(max(0.0, (rb - d.min())) * 1000), 1),
            verts_inside_ball=int((dv < rb - 0.003).sum()),
            max_disp_mm=round(float(disp.max() * 1000), 1),
            max_speed_ms=round(float(np.linalg.norm(P - prev, axis=1).max() * fps), 2),
            net_above_ring=int((P[free_ids, 2] > ring_top).sum()),
            max_cord_stretch_pct=round(float((stretch.max() - 1) * 100), 1),
            net_min_z=round(float(P[:, 2].min()), 4),
            net_min_y=round(float(P[:, 1].min()), 4),
        ))
        prev = P
    first_move = next((r["frame"] for r in rows if r["max_disp_mm"] > 2.0), None)
    touch_gap = a.cord / 2 + 0.004
    first_touch = next((r["frame"] for r in rows if r["min_cord_dist_mm"] / 1000 < touch_gap), None)
    bad = [r for r in rows if r["cords_through_ball"] or r["verts_inside_ball"]]
    peak = max(rows, key=lambda r: r["max_disp_mm"])
    last = rows[-1]
    settled_end = last["max_disp_mm"] < 10.0 and last["max_speed_ms"] < 0.05
    # ball vs ring bar (keyed ball, for information: the sim cannot fix this)
    R = ring["inner_r"] + ring["tube_r"]
    ring_clear = []
    for f, p in sorted(track.items()):
        rxy = np.linalg.norm(p[:2] - ring_c[:2])
        dist = math.hypot(rxy - R, p[2] - ring_c[2])
        ring_clear.append((dist - rb - ring["tube_r"], f))
    rc_min = min(ring_clear)
    rep = dict(
        input=os.path.abspath(a.inp), output=os.path.abspath(a.out), fps=round(fps, 3),
        ball=ball.name, ball_radius=round(rb, 4), ring={k: (np.round(v, 4).tolist() if isinstance(v, np.ndarray) else v) for k, v in ring.items()},
        net=dict(object=net.name, verts=n, edges=len(E), faces=len(net.data.polygons), loops=a.loops, rows=a.rows,
                 built_length=a.length, settled_length=round(float(settled_w[:, 2].max() - settled_w[:, 2].min()), 4),
                 top_radius=round(geo["r_top"], 4), built_bottom_radius=a.bottom_radius,
                 settled_bottom_radius=round(float(np.linalg.norm(settled_w[a.rows * a.loops:(a.rows + 1) * a.loops, :2] - ring_c[:2], axis=1).mean()), 4),
                 cord=a.cord, mass_kg=a.mass, settle_end_speed_ms=round(settle_speed, 4)),
        cloth=dict(quality=s.quality, time_scale=round(s.time_scale, 4), mass_per_vert=s.mass, air_damping=s.air_damping,
                   tension=s.tension_stiffness, compression=s.compression_stiffness, shear=[s.shear_stiffness, s.shear_stiffness_max],
                   bending=[s.bending_stiffness, s.bending_stiffness_max], collision_distance=cs.distance_min,
                   collision_quality=cs.collision_quality,
                   ball_thickness_outer=ball.collision.thickness_outer, ball_cloth_friction=ball.collision.cloth_friction,
                   ring_collision=bool(a.ring_collision), self_collision=a.self_collision),
        frames=[F0, F1], scene_frames=[f_s, f_e], bake_s=round(t_bake, 2), settle_bake_s=round(t_settle, 2),
        first_near_frame=first_near, first_touch_frame=first_touch, first_move_frame=first_move,
        peak_disp_mm=peak["max_disp_mm"], peak_disp_frame=peak["frame"],
        frames_with_cord_through_ball=[(r["frame"], r["cords_through_ball"], r["max_depth_mm"], r["verts_inside_ball"]) for r in bad],
        net_above_ring_frames=[r["frame"] for r in rows if r["net_above_ring"]],
        overstretched_frames=[(r["frame"], r["max_cord_stretch_pct"]) for r in rows if r["max_cord_stretch_pct"] > 10],
        max_cord_stretch_pct=max(r["max_cord_stretch_pct"] for r in rows),
        end_disp_mm=last["max_disp_mm"], end_speed_ms=last["max_speed_ms"], settled_at_end=settled_end,
        ball_ring_bar_min_clearance_mm=round(rc_min[0] * 1000, 1), ball_ring_bar_min_clearance_frame=rc_min[1],
        per_frame=rows,
    )
    # finish: hide old net, save
    if old is not None:
        old.hide_render = True
        old.hide_viewport = True
        old.hide_set(True)
    wf.show_viewport = True
    wf.show_render = True
    sc.frame_set(f_s)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out), check_existing=False)
    with open(os.path.abspath(a.out) + ".netsim.json", "w") as fh:
        json.dump(rep, fh, indent=1)

    log("-" * 60)
    log(f"net: {n} verts, {len(E)} cord segments, {a.loops} loops, built length {a.length} m, settled length "
        f"{rep['net']['settled_length']} m, settled bottom radius {rep['net']['settled_bottom_radius']} m")
    log(f"frames {F0}-{F1}; bake {t_bake:.1f} s + settle {t_settle:.1f} s; total {time.time() - t_all:.1f} s")
    log(f"ball first near the net: {first_near}; first touches a cord: {first_touch}; net first moves: {first_move}")
    log(f"max net movement {peak['max_disp_mm']} mm at frame {peak['frame']}")
    if bad:
        for r in bad:
            log(f"  CORD THROUGH BALL frame {r['frame']}: {r['cords_through_ball']} segments, depth {r['max_depth_mm']} mm, "
                f"{r['verts_inside_ball']} knots inside")
    else:
        log("no cord passes through the ball (all segments >= ball radius - 3 mm)")
    if rep["net_above_ring_frames"]:
        log(f"  NET ABOVE THE RING on frames {rep['net_above_ring_frames']}")
    log(f"max cord stretch {rep['max_cord_stretch_pct']} % (nylon cord: a few %); frames over 10 %: "
        f"{[f for f, _ in rep['overstretched_frames']] or 'none'}")
    log(f"end frame {F1}: max offset from rest {last['max_disp_mm']} mm, max speed {last['max_speed_ms']} m/s -> "
        f"{'settled' if settled_end else 'STILL MOVING'}")
    log(f"keyed ball vs ring bar: min clearance {rep['ball_ring_bar_min_clearance_mm']} mm at frame "
        f"{rep['ball_ring_bar_min_clearance_frame']} (negative = ball passes through the bar)")
    log(f"saved {a.out} and {a.out}.netsim.json")


if __name__ == "__main__":
    main()
