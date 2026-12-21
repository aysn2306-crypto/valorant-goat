"""Contact and physics check for a basketball move in Blender: nothing passes through anything, the ball obeys gravity.

ay, 21 Dec 2026: "BASKETBALL PHYSICS GOING THROUGH HOOP NO MISTAKES LIKE BALL GOING THROUGH PLAYERS LEG ON
IMPOSSIBLE THINGS". Every animation is run through this before anyone sees it. It reads the EVALUATED meshes (after
the armature and any cloth), frame by frame, and reports:

  ball_body      the ball sinks into a body part (legs, torso, head, arms) deeper than the tolerance. Hands holding
                 the ball get a little more (fingers press into a real ball); every other part gets almost none.
  ball_inside    the ball's centre is inside the body (it went through, not just touched).
  self_overlap   two body parts that never touch in a real move cut through each other (left leg through right leg,
                 arm through torso or head, hand through thigh). Faces that straddle two parts are left out, so a
                 bent knee or elbow does not count against itself.
  floor          a body vertex or the ball goes under the floor.
  rim            the ball's surface cuts into the rim tube (a real make either swishes or bounces off; it never
                 passes through the metal). Contact frames are listed so a planned rim touch can be allowed with
                 --rim-touch.
  board          the ball enters the backboard (an oriented box).
  net            a net cord (edge) runs through the ball: the ball went through the strings instead of pushing them.
  net_react      with --expect-make: the net must move when the ball goes through, and not before it arrives.
  swept          the ball jumps through a body part between two frames, clear of it on both (a pass moves 17 cm a
                 frame at 60 fps, further than an arm is thick). The rim is swept between frames too.
  ring           with --ring-mesh: the drawn ring is measured (18 in inside, 10 ft up) and the rim check uses the ring
                 the viewer sees, not the regulation one.
  make           the ball's centre crosses the rim plane downward inside the ring (only with --expect-make). Prints
                 the entry angle, speed and how far off centre it is.
  flight         between --release and the first rim/board/net contact the ball must be a free fall, with or without
                 air drag (about 1.6 m/s2 against the motion at 9 m/s).
  no_contact     in any frame of the clip, dribble and pass included: the ball speeds up, turns, stops or hangs with
                 no hand, body, floor, rim, board or net touching it.
  bounce         a floor bounce happens at the floor and gives back a believable speed. A regulation ball gives back
                 about 0.74 to 0.79 (6 ft drop). WARN under 0.65 (dead ball), FAIL over 0.95 (energy from nowhere).
  held           between --catch and --release the ball must touch a hand every frame (no floating ball).
  hover          a foot held still 1.5 to 6 cm above the floor (reads as floating).
  airborne       while both feet are off the floor the body's centre of mass must fall under gravity (no hanging).
  joints         knees and elbows bend only one way (no bending backwards past straight, no sideways bend). On a rig
                 whose bone X is not the hinge the hinge is measured from the motion; if there is none it is a WARN.

    python contact_check.py shot.blend --body Body --ball Ball [--rig rig] [--rim 0,0,3.048] [--ring-mesh Ring]
        [--board Board] [--net Net] [--extra Shoe.L,Shoe.R] [--cloth Jersey,Shorts] [--frames 1-140]
        [--catch 20 --release 41] [--expect-make] [--json out.json]

Shoes in --extra are checked against the floor and the ball; --cloth against the ball only (cloth gives 2.5 cm).
Exit 1 on any FAIL; a WARN is printed but does not fail the run. Every number is printed with its frames.
Units are metres and the scene's own fps. Runs in the bpy module (pip bpy 5.2.6) or in Blender with -b -P.
"""
import argparse
import json
import math
import sys

import numpy as np

G = 9.81
BALL_R_NBA = 0.1193           # size 7, 29.5 in circumference
RIM_INNER_R = 0.2286          # 18 in inside diameter
RIM_TUBE_R = 0.0079           # 5/8 in rod
RING_INNER_D = (0.447, 0.462)  # FIBA 2026: 450 to 459 mm inside, plus 3 mm for a faceted mesh
DRAG_K = 0.025                # 1/m, most drag allowed: 0.5 * 1.2 * Cd * area / mass is 0.020 for a sphere (Cd 0.47)
# Share of body mass per part (de Leva 1996, men, rounded); enough for a centre of mass, not for forces
MASS = {"head": 0.05, "neck": 0.02, "torso": 0.434, "upper_arm": 0.027, "forearm": 0.016, "hand": 0.006,
        "thigh": 0.142, "shin": 0.043, "foot": 0.014}

# Which part a deform bone belongs to. Order matters: the first match wins.
PART_RULES = [
    ("hand.L", ("hand.L", "f_index", "f_middle", "f_ring", "f_pinky", "thumb", "palm")),
    ("hand.R", ("hand.R",)),
    ("forearm.L", ("forearm.L",)), ("forearm.R", ("forearm.R",)),
    ("upper_arm.L", ("upper_arm.L",)), ("upper_arm.R", ("upper_arm.R",)),
    ("thigh.L", ("thigh.L",)), ("thigh.R", ("thigh.R",)),
    ("shin.L", ("shin.L",)), ("shin.R", ("shin.R",)),
    ("foot.L", ("foot.L", "toe.L", "heel.L")), ("foot.R", ("foot.R", "toe.R", "heel.R")),
    ("neck", ("spine.004", "spine.005", "neck")),          # Rigify: neck bones are spine.004-.005, head is .006
    ("head", ("spine.006", "head", "jaw", "eye", "ear", "nose", "lip", "brow", "cheek", "chin", "teeth", "tongue",
              "forehead", "temple", "lid")),
    ("torso", ("spine", "pelvis", "chest", "breast", "shoulder", "torso", "hips", "root")),
]
# Pairs of parts that may never cut through each other in a basketball move.
FORBIDDEN_PAIRS = [
    ("thigh.L", "thigh.R"), ("shin.L", "shin.R"), ("foot.L", "foot.R"), ("thigh.L", "shin.R"), ("shin.L", "thigh.R"),
    ("shin.L", "foot.R"), ("foot.L", "shin.R"),
    ("hand.L", "torso"), ("hand.R", "torso"), ("forearm.L", "torso"), ("forearm.R", "torso"),
    ("hand.L", "head"), ("hand.R", "head"), ("forearm.L", "head"), ("forearm.R", "head"),
    ("hand.L", "thigh.L"), ("hand.L", "thigh.R"), ("hand.R", "thigh.L"), ("hand.R", "thigh.R"),
    ("forearm.L", "forearm.R"), ("hand.L", "hand.R"), ("hand.L", "forearm.R"), ("hand.R", "forearm.L"),
    ("upper_arm.L", "head"), ("upper_arm.R", "head"),
    ("hand.L", "neck"), ("hand.R", "neck"), ("forearm.L", "neck"), ("forearm.R", "neck"),
]
# Left out on purpose: upper arm against neck or torso (a raised arm squashes the shoulder and trapezius skin on
# any skinned body; that is a skinning seam, not a pass-through), and any part against its own neighbour.
HAND_PARTS = ("hand.L", "hand.R")


def part_of(bone_name):
    """Body part of a vertex group / bone name, or None."""
    low = bone_name
    for part, keys in PART_RULES:
        for k in keys:
            if k in low:
                if part.endswith(".L") and k in ("f_index", "f_middle", "f_ring", "f_pinky", "thumb", "palm"):
                    # fingers: side from the name's own suffix
                    return "hand.L" if low.endswith(".L") or ".L." in low else "hand.R"
                return part
    return None


# ------------------------------------------------------------------ plain maths (no Blender; tested on their own)
def sphere_torus_gap(center, ball_r, rim_center, ring_r, tube_r, rim_normal=(0.0, 0.0, 1.0)):
    """Distance between the ball's surface and the rim tube's surface (negative = they overlap)."""
    c = np.asarray(center, float) - np.asarray(rim_center, float)
    n = np.asarray(rim_normal, float)
    n = n / np.linalg.norm(n)
    h = float(c @ n)
    radial = c - h * n
    rho = float(np.linalg.norm(radial))
    d_centerline = math.hypot(rho - ring_r, h)
    return d_centerline - tube_r - ball_r


def sphere_box_gap(center, ball_r, box_center, box_axes, box_half):
    """Distance from the ball's surface to an oriented box (negative = overlap). box_axes rows are unit axes."""
    c = np.asarray(center, float) - np.asarray(box_center, float)
    local = np.asarray(box_axes, float) @ c
    q = np.abs(local) - np.asarray(box_half, float)
    outside = np.linalg.norm(np.maximum(q, 0.0))
    inside = min(max(q[0], max(q[1], q[2])), 0.0)
    return float(outside + inside - ball_r)


def free_fall_errors(positions, fps):
    """Acceleration of a path (n x 3) by second differences, minus gravity. Returns (n-2) x 3 errors in m/s2."""
    p = np.asarray(positions, float)
    if len(p) < 3:
        return np.zeros((0, 3))
    acc = (p[2:] - 2 * p[1:-1] + p[:-2]) * fps * fps
    return acc - np.array([0.0, 0.0, -G])


def drag_free_error(err, vel, k_max=DRAG_K):
    """Size of an acceleration error (from free_fall_errors) after taking out as much air drag as is physical."""
    err, vel = np.asarray(err, float), np.asarray(vel, float)
    d = -np.linalg.norm(vel) * vel
    dd = float(d @ d)
    k = min(max(float(err @ d) / dd, 0.0), k_max) if dd > 1e-9 else 0.0
    return float(np.linalg.norm(err - k * d))


def segment_distances(point, a, b):
    """Distance from a point to each segment a[i]-b[i]."""
    ab = b - a
    t = np.clip(((point - a) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-12), 0.0, 1.0)
    return np.linalg.norm(a + t[:, None] * ab - point, axis=1)


def rim_entry(path, i, rim_center):
    """Where the ball's centre crosses the ring plane between frames i-1 and i, and how far off centre that is."""
    a, b = path[i - 1], path[i]
    t = (a[2] - rim_center[2]) / (a[2] - b[2])
    x = a + t * (b - a)
    return x, float(math.hypot(x[0] - rim_center[0], x[1] - rim_center[1]))


def entry_velocity(path, i, fps, rim_z):
    """Velocity at the ring plane, carried under gravity from the last step above it."""
    j = max(i - 2, 0)
    v = (path[i - 1] - path[j]) * fps / max(i - 1 - j, 1)
    drop = max(float((path[i - 1][2] + path[j][2]) / 2.0 - rim_z), 0.0)
    vz = -math.sqrt(v[2] ** 2 + 2 * G * drop) if v[2] < 0 else v[2]
    return np.array([v[0], v[1], vz])


def floor_bounces(z, ball_r, fps, floor=0.0):
    """Each floor bounce of a height track: (index, speed in, speed out, gap to the floor at the turn)."""
    z = np.asarray(z, float) - ball_r - floor
    dt = 1.0 / fps
    out = []
    for m in range(2, len(z) - 2):
        if not (z[m] <= z[m - 1] and z[m] < z[m + 1]):
            continue
        reach = max(abs(z[m] - z[m - 1]), abs(z[m + 1] - z[m]))
        if z[m] > max(0.15, reach) or reach > 25.0 * dt:         # no ball does 25 m/s: a jump in the keys
            continue
        cands = []
        # the turn is on the frame itself, or between it and one of its neighbours
        for (d0, d1), (u0, u1) in (((m - 1, m), (m, m + 1)), ((m - 1, m), (m + 1, m + 2)), ((m - 2, m - 1), (m, m + 1))):
            vd = (z[d1] - z[d0]) / dt - G * dt / 2            # speed at d1
            vu = (z[u1] - z[u0]) / dt + G * dt / 2            # speed at u0
            if vd > -1.0 or vu < 0.2:
                cands.append(None)
                continue
            span = (u0 - d1) * dt
            ts = np.linspace(0.0, span, 41)
            down = z[d1] + vd * ts - G * ts * ts / 2
            up = z[u0] - vu * (span - ts) - G * (span - ts) ** 2 / 2
            k = int(np.argmin(np.abs(down - up)))
            cands.append((abs(float(down[k] - up[k])), m, float(-vd + G * ts[k]), float(vu + G * (span - ts[k])),
                          float((down[k] + up[k]) / 2)))
        # does the lowest frame belong to the way down or to the way up? the arc it fits under gravity decides
        fits_down = abs(z[m] - 2 * z[m - 1] + z[m - 2] + G * dt * dt)
        fits_up = abs(z[m] - 2 * z[m + 1] + z[m + 2] + G * dt * dt)
        order = (cands[1], cands[2], cands[0]) if fits_down <= fits_up else (cands[2], cands[1], cands[0])
        best = next((c for c in order if c is not None and c[0] < 0.01), cands[0])
        if best is not None:
            out.append(best[1:])
    return out


def still_spans(height, xyz, fps, low=0.015, high=0.06, slow=0.15, seconds=0.1):
    """Index spans where a foot hangs between `low` and `high` above the floor and does not move."""
    xyz = np.asarray(xyz, float)
    n = len(height)
    out, cur = [], None
    for i in range(n):
        a, b = max(i - 1, 0), min(i + 1, n - 1)
        v = np.linalg.norm(xyz[b] - xyz[a]) * fps / max(b - a, 1)
        if low < height[i] < high and v < slow:
            cur = [i, i] if cur is None else [cur[0], i]
        elif cur is not None:
            out.append(cur)
            cur = None
    if cur is not None:
        out.append(cur)
    return [(a, b) for a, b in out if (b - a + 1) / fps >= seconds]


def hinge_axis(normals, bends, min_bend=20.0):
    """Hinge of a joint in the upper bone's own axes, from the plane it really bends in.

    normals: n x 3 cross products (upper x lower bone direction) in the upper bone's axes. Returns (axis, share):
    share is how much of the bending one fixed axis explains (1 = a clean hinge), or (None, 0) with no real bend."""
    n = np.asarray(normals, float)[np.asarray(bends) > min_bend]
    if len(n) < 3:
        return None, 0.0
    w, vecs = np.linalg.eigh(n.T @ n)
    axis = vecs[:, 2]
    if (n @ axis).sum() < 0:
        axis = -axis
    return axis, float(w[2] / w.sum())


def crosses_ring_down(prev, cur, rim_center, inner_r, ball_r):
    """True when the ball's centre goes down through the rim plane inside the ring, clear of the metal."""
    z0 = rim_center[2]
    if not (prev[2] > z0 >= cur[2]):
        return False
    t = (prev[2] - z0) / (prev[2] - cur[2])
    x = np.asarray(prev, float) + t * (np.asarray(cur, float) - np.asarray(prev, float))
    rho = math.hypot(x[0] - rim_center[0], x[1] - rim_center[1])
    return rho < inner_r


def runs(frames):
    """Compress a sorted frame list into 'a-b' strings."""
    out, start, last = [], None, None
    for f in frames:
        if start is None:
            start = last = f
        elif f == last + 1:
            last = f
        else:
            out.append(f"{start}" if start == last else f"{start}-{last}")
            start = last = f
    if start is not None:
        out.append(f"{start}" if start == last else f"{start}-{last}")
    return ", ".join(out)


# ------------------------------------------------------------------ Blender side
def _mesh_world(obj, dg):
    """World-space vertices, polygons (as index tuples) and the evaluated mesh's vertex-group part per vertex."""
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    mw = np.array(ev.matrix_world)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    co = co @ mw[:3, :3].T + mw[:3, 3]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return co, polys


def _edges_world(obj, dg):
    """World-space vertices and edge index pairs (the net's cords)."""
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    mw = np.array(ev.matrix_world)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
    ed = np.empty(len(me.edges) * 2, dtype=np.int64)
    me.edges.foreach_get("vertices", ed)
    ev.to_mesh_clear()
    return co, ed.reshape(-1, 2)


def measure_ring(co):
    """Centre, centreline radius and tube radius of a level ring mesh from its vertices."""
    c = (co.min(0) + co.max(0)) / 2.0
    rho = np.hypot(co[:, 0] - c[0], co[:, 1] - c[1])
    return c, float((rho.max() + rho.min()) / 2), float((rho.max() - rho.min()) / 2)


def board_box(obj, rim_center):
    """(centre, axes, half sizes) of the backboard nearest the rim: a set often keeps both ends' glass in one mesh."""
    me, m = obj.data, np.array(obj.matrix_world)
    root = list(range(len(me.vertices)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for e in me.edges:
        root[find(e.vertices[0])] = find(e.vertices[1])
    islands = {}
    for v in me.vertices:
        islands.setdefault(find(v.index), []).append(v.co[:])
    size = np.linalg.norm(m[:3, :3], axis=0)
    boxes = []
    for pts in islands.values():
        pts = np.array(pts)
        lo, hi = pts.min(0), pts.max(0)
        boxes.append((m[:3, :3] @ ((lo + hi) / 2) + m[:3, 3], (hi - lo) / 2 * size))
    near = min(np.linalg.norm(c - rim_center) for c, _ in boxes)
    boxes = [b for b in boxes if np.linalg.norm(b[0] - rim_center) < near + 1.5]      # frame bars of the same board
    axes = (m[:3, :3] / size).T
    loc = np.array([[axes @ (c - rim_center) - h, axes @ (c - rim_center) + h] for c, h in boxes])
    lo, hi = loc[:, 0].min(0), loc[:, 1].max(0)
    return axes.T @ ((lo + hi) / 2) + rim_center, axes, (hi - lo) / 2


def vertex_parts(obj):
    """Part name per vertex from its strongest deform group (rest mesh; same vertex order as the evaluated one).

    Only deform groups count when the mesh has any (DEF-* on a Rigify rig): MPFB bodies also carry groups such as
    "joint-head" or "helper-hair" whose names would match. Vertices a Mask modifier hides (MPFB's helper geometry:
    tights, skirt, hair and eye helpers) get no part, because they are not drawn."""
    names = {g.index: g.name for g in obj.vertex_groups}
    has_def = any(n.startswith("DEF-") for n in names.values())
    hidden = set()
    for m in obj.modifiers:
        if m.type == "MASK" and getattr(m, "mode", "VERTEX_GROUP") == "VERTEX_GROUP" and m.vertex_group:
            gi = obj.vertex_groups[m.vertex_group].index if m.vertex_group in obj.vertex_groups else None
            if gi is None:
                continue
            for v in obj.data.vertices:
                w = next((g.weight for g in v.groups if g.group == gi), 0.0)
                kept = (w > m.threshold) != bool(m.invert_vertex_group)
                if not kept:
                    hidden.add(v.index)
    parts = []
    for v in obj.data.vertices:
        best, bw = None, 0.0
        if v.index not in hidden:
            for g in v.groups:
                n = names.get(g.group, "")
                if has_def and not n.startswith("DEF-"):
                    continue
                p = part_of(n)
                if p is not None and g.weight > bw:
                    best, bw = p, g.weight
        parts.append(best)
    return parts


def joint_report(rig, frames, sc):
    """Knee and elbow bends per frame from the rig's ORG (or DEF) bones: signed bend and sideways bend in degrees."""
    def bone(*names):
        for n in names:
            if n in rig.pose.bones:
                return rig.pose.bones[n]
        return None
    chains = {}
    for side in ("L", "R"):
        chains[f"knee.{side}"] = (bone(f"ORG-thigh.{side}", f"DEF-thigh.{side}"), bone(f"ORG-shin.{side}", f"DEF-shin.{side}"))
        chains[f"elbow.{side}"] = (bone(f"ORG-upper_arm.{side}", f"DEF-upper_arm.{side}"),
                                   bone(f"ORG-forearm.{side}", f"DEF-forearm.{side}"))
    out = {k: [] for k, v in chains.items() if v[0] is not None and v[1] is not None}
    raw = {k: [] for k in out}
    mw = np.array(rig.matrix_world)
    for f in frames:
        sc.frame_set(f)
        for k in out:
            a, b = chains[k]
            ma = mw @ np.array(a.matrix)
            mb = mw @ np.array(b.matrix)
            axes = ma[:3, :3] / np.linalg.norm(ma[:3, :3], axis=0)
            db = axes.T @ (mb[:3, 1] / np.linalg.norm(mb[:3, 1]))   # lower bone in the upper bone's own axes
            raw[k].append((f, db))
    hinges = {}
    for k, vals in raw.items():
        normals = np.array([np.cross((0.0, 1.0, 0.0), d) for _, d in vals])
        bends = [math.degrees(math.acos(max(-1.0, min(1.0, float(d[1]))))) for _, d in vals]
        axis, share = hinge_axis(normals, bends)
        x = np.array([1.0, 0.0, 0.0])
        if axis is None:
            hinge, how = x, "bone X (it never bends 20 deg here)"
        elif abs(axis[0]) > 0.9 and share > 0.85:
            hinge, how = x * np.sign(axis[0]), "bone X"
        elif share > 0.9:
            hinge, how = axis, "measured from the motion (bone X is not the hinge on this rig)"
        else:
            hinge, how = None, (f"no fixed hinge in the upper bone (one axis explains {share*100:.0f}% of the bending):"
                                " this rig does not twist it with the joint, or the joint really bends every way; look at it")
        hinges[k] = how
        if hinge is None:
            del out[k]
            continue
        for f, d in vals:
            n = np.cross((0.0, 1.0, 0.0), d)
            out[k].append((f, math.degrees(math.atan2(float(n @ hinge), float(d[1]))),
                           math.degrees(math.asin(max(-1.0, min(1.0, float(d @ hinge)))))))
    return out, hinges


def run(args):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    bpy.ops.wm.open_mainfile(filepath=args.blend, load_ui=False, use_scripts=False)
    sc = bpy.context.scene
    fps = sc.render.fps / sc.render.fps_base
    for n in [args.body, args.ball, args.rig, args.board, args.net, args.ring_mesh, *(args.extra or "").split(","),
              *(args.cloth or "").split(",")]:
        if n and n not in bpy.data.objects:                # a misspelt name must not pass as "nothing found"
            raise SystemExit(f"no object named {n!r} in {args.blend}")
    body = bpy.data.objects[args.body]
    ball = bpy.data.objects[args.ball]
    extra = [bpy.data.objects[n] for n in (args.extra or "").split(",") if n]
    rig = bpy.data.objects.get(args.rig) if args.rig else None
    board = bpy.data.objects.get(args.board) if args.board else None
    net = bpy.data.objects.get(args.net) if args.net else None
    f0, f1 = (int(x) for x in (args.frames or f"{sc.frame_start}-{sc.frame_end}").split("-"))
    frames = list(range(f0, f1 + 1))
    rim_c = np.array([float(x) for x in args.rim.split(",")])
    ball_r = args.ball_r or max(ball.dimensions) / 2.0 or BALL_R_NBA
    ring_r, tube_r = RIM_INNER_R + RIM_TUBE_R, RIM_TUBE_R
    cloth = [bpy.data.objects[n] for n in (args.cloth or "").split(",") if n]
    ring_rows, ring_note = [], ""
    if args.ring_mesh:
        rco, _ = _mesh_world(bpy.data.objects[args.ring_mesh], bpy.context.evaluated_depsgraph_get())
        rim_c, ring_r, tube_r = measure_ring(rco)
        inner, top = 2 * (ring_r - tube_r), float(rim_c[2] + tube_r)
        ring_note = f"drawn ring {inner*1000:.0f} mm inside, bar {tube_r*2000:.0f} mm, top edge {top:.3f} m"
        if not RING_INNER_D[0] <= inner <= RING_INNER_D[1]:
            ring_rows.append((f0, "inside diameter should be 450 to 459 mm", round(inner * 1000)))
        if abs(top - args.floor - 3.048) > 0.015:
            ring_rows.append((f0, "top edge should be 3.048 m up", round(top, 3)))
    # modifiers that change the vertex count (Mask under the clothes, Subdivision) are switched off for the check,
    # so the evaluated body keeps the rest mesh's vertex order and every vertex keeps its part
    parts = vertex_parts(body)
    keep = {"ARMATURE", "LATTICE", "MESH_DEFORM", "SURFACE_DEFORM", "CORRECTIVE_SMOOTH", "LAPLACIANSMOOTH", "SMOOTH",
            "CLOTH", "HOOK", "SHRINKWRAP", "DISPLACE", "WARP", "CAST", "SIMPLE_DEFORM"}
    for ob in [body] + ([net] if net is not None else []):
        for m in ob.modifiers:
            if m.type not in keep:
                m.show_viewport = False
    part_names = sorted({p for p in parts if p})
    drawn = np.array([i for i, p in enumerate(parts) if p is not None])
    drawn_no_feet = np.array([i for i in drawn if not parts[i].startswith("foot")])
    part_idx = {p: np.array([i for i, q in enumerate(parts) if q == p]) for p in part_names}

    res = {k: [] for k in ("ball_body", "ball_inside", "self_overlap", "floor", "rim", "board", "net", "swept")}
    ball_path, hand_gap, other_gap, com = [], [], [], []
    rim_touch, board_touch, net_touch = [], [], []
    feet = {"L": [], "R": []}
    net_rest, net_move, net_gap = None, [], []
    if net is not None:
        sc.frame_set(f0)
        net_rest, _ = _edges_world(net, bpy.context.evaluated_depsgraph_get())

    # which faces belong to which part does not change between frames
    _, polys = _mesh_world(body, bpy.context.evaluated_depsgraph_get())
    by_part, drawn_polys, poly_part = {}, [], []
    for poly in polys:
        ps = [parts[v] for v in poly]
        if None in ps:
            continue
        drawn_polys.append(poly)
        poly_part.append(max(set(ps), key=ps.count))
        if len(set(ps)) == 1:
            by_part.setdefault(ps[0], []).append(poly)

    def ball_vs_body(vco, trees, bc, extra_tol=0.0):
        """(deepest part, its depth, is the centre inside, gap to the nearest hand, gap to the nearest other part)."""
        whole = BVHTree.FromPolygons(vco, drawn_polys, all_triangles=False)
        loc, nrm, wi, wdist = whole.find_nearest(Vector(bc))
        if loc is not None and float((Vector(bc) - loc).dot(nrm)) < 0.0:
            return poly_part[wi], ball_r + wdist, True, 0.0, 0.0
        worst, hgap, ogap = (None, 0.0), 9.0, 9.0
        for p, tree in trees.items():
            hit = tree.find_nearest(Vector(bc))
            if hit[0] is None:
                continue
            depth = ball_r - hit[3]
            if p in HAND_PARTS:
                hgap = min(hgap, -depth)
            else:
                ogap = min(ogap, -depth)
            tol = (args.hand_tol if p in HAND_PARTS else args.body_tol) + extra_tol
            if depth > tol and depth > worst[1]:
                worst = (p, depth)
        return worst[0], worst[1], False, hgap, ogap

    def part_trees(vco):
        return {p: BVHTree.FromPolygons(vco, pl, all_triangles=False) for p, pl in by_part.items()}

    prev = None
    for f in frames:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        co, _ = _mesh_world(body, dg)
        if len(co) != len(parts):
            raise SystemExit(f"body vertex count changed by a modifier ({len(co)} vs {len(parts)}): switch it off")
        bc = np.array(ball.evaluated_get(dg).matrix_world.translation)
        ball_path.append(bc)
        vco = [Vector(v) for v in co]
        trees = part_trees(vco)

        # ball against the body: "inside" is decided on the whole drawn body (a closed surface); how deep the ball
        # sinks into each part is measured on that part's own surface, from outside
        part, depth, inside, hgap, ogap = ball_vs_body(vco, trees, bc)
        if inside:
            res["ball_inside"].append((f, part, round(depth, 3)))
        hit_now = part is not None
        # shoes and clothes against the ball
        eco = {ob.name: _mesh_world(ob, dg) for ob in extra + cloth}
        for ob in extra + cloth:
            ev, ep = eco[ob.name]
            hit = BVHTree.FromPolygons([Vector(v) for v in ev], ep, all_triangles=False).find_nearest(Vector(bc))
            d = ball_r - hit[3] if hit[0] is not None else -9.0
            ogap = min(ogap, -d)
            if d > (args.cloth_tol if ob in cloth else args.body_tol):
                res["ball_body"].append((f, ob.name, round(d, 3)))
        if hit_now:
            res["ball_body"].append((f, part, round(depth, 3)))
        hand_gap.append(hgap)
        other_gap.append(ogap)

        # the ball between the last frame and this one
        if prev is not None:
            pco, pbc, phit = prev
            limb = float(np.linalg.norm(co[drawn] - pco[drawn], axis=1).max())
            step = float(np.linalg.norm(bc - pbc))
            n = min(int(math.ceil(step / 0.03)), 12)
            for j in range(1, n):
                t = j / n
                bm_ = pbc + t * (bc - pbc)
                g = sphere_torus_gap(bm_, ball_r, rim_c, ring_r, tube_r)
                if g < 0.002 and f not in rim_touch:
                    rim_touch.append(f)
                if g < -args.rim_tol - 0.001 and not {f - 1, f} & args.rim_touch_frames:
                    res["rim"].append((f, "between frames", round(-g, 3)))
                if not hit_now and not phit:
                    dists = [h[3] for h in (tr.find_nearest(Vector(bm_)) for tr in trees.values()) if h[0] is not None]
                    if min(dists, default=9.0) > ball_r + limb * (1 - t):      # out of reach even as the limbs move
                        continue
                    mid = pco + t * (co - pco)
                    mv = [Vector(v) for v in mid]
                    p, d, _, _, _ = ball_vs_body(mv, part_trees(mv), bm_, 0.003)
                    if p is not None:
                        res["swept"].append((f, p, round(d, 3)))
                        break
        prev = (co, bc, hit_now)

        # parts that may not cut through each other
        for a, b in FORBIDDEN_PAIRS:
            if a in trees and b in trees:
                pairs = trees[a].overlap(trees[b])
                if len(pairs) >= args.overlap_min:
                    res["self_overlap"].append((f, f"{a}/{b}", len(pairs)))

        # floor (body, extra objects such as shoes, ball)
        bare = drawn if not extra else drawn_no_feet       # feet inside shoes are not seen: the shoes count
        k = bare[int(np.argmin(co[bare, 2]))]
        lows = [(float(co[k, 2]), "body:" + str(parts[k]))]
        lows += [(float(eco[ob.name][0][:, 2].min()), ob.name) for ob in extra]
        for low, who in lows:
            if low < args.floor - args.floor_tol:
                res["floor"].append((f, who, round(args.floor - low, 3)))
        if bc[2] - ball_r < args.floor - args.ball_floor_tol:
            res["floor"].append((f, "ball", round(float(args.floor - (bc[2] - ball_r)), 3)))
        for sd in feet:
            shoe = next((eco[ob.name][0] for ob in extra if ob.name.endswith(("." + sd, "_" + sd, "." + sd.lower(), "_" + sd.lower()))), None)
            pts = shoe if shoe is not None else (co[part_idx["foot." + sd]] if "foot." + sd in part_idx else None)
            if pts is not None:
                feet[sd].append((float(pts[:, 2].min()) - args.floor, pts.mean(0)))
        w = [(MASS[p.split(".")[0]], co[ix].mean(0)) for p, ix in part_idx.items()]
        com.append(sum(m * c for m, c in w) / sum(m for m, _ in w))

        # rim, board, net
        gap = sphere_torus_gap(bc, ball_r, rim_c, ring_r, tube_r)
        if gap < 0.002:
            if f not in rim_touch:
                rim_touch.append(f)
            if gap < -args.rim_tol and f not in args.rim_touch_frames:
                res["rim"].append((f, round(-gap, 3)))
        if board is not None:
            g2 = sphere_box_gap(bc, ball_r, *board_box(board, rim_c))
            if g2 < 0.002:
                board_touch.append(f)
                if g2 < -args.rim_tol:
                    res["board"].append((f, round(-g2, 3)))
        if net is not None:
            nco, ned = _edges_world(net, dg)
            dn = segment_distances(bc, nco[ned[:, 0]], nco[ned[:, 1]]) if len(ned) else np.linalg.norm(nco - bc, axis=1)
            net_gap.append(float(dn.min()) - ball_r)
            net_move.append(float(np.linalg.norm(nco - net_rest, axis=1).max()) if len(nco) == len(net_rest) else 0.0)
            inside_n = int((dn < ball_r - args.net_tol).sum())
            if net_gap[-1] < 0.01:
                net_touch.append(f)
            if inside_n:
                res["net"].append((f, f"{inside_n} cords", round(-net_gap[-1], 3)))

    ball_path = np.array(ball_path)
    report = {"blend": args.blend, "frames": [f0, f1], "fps": fps, "ball_r": round(ball_r, 4), "checks": {}}

    def put(name, rows, detail, bad="FAIL"):
        worst = {}
        for r in rows:                                    # deepest row per part, so a long list cannot hide one
            key = " ".join(x for x in r[1:] if isinstance(x, str) and not x.endswith("cords"))
            num = [abs(float(x)) for x in r[1:] if not isinstance(x, str)] or [0.0]
            if key not in worst or num[-1] > worst[key][0]:
                worst[key] = (num[-1], r)
        report["checks"][name] = {"status": bad if rows else "PASS", "frames": runs(sorted({r[0] for r in rows})),
                                  "detail": detail, "worst": [v[1] for v in worst.values()], "rows": rows}

    put("ball_body", res["ball_body"], f"ball deeper than {args.body_tol*100:.1f} cm into a body part "
        f"({args.hand_tol*100:.1f} cm for hands, {args.cloth_tol*100:.1f} cm for cloth)")
    put("ball_inside", res["ball_inside"], "ball centre inside the body")
    put("swept", res["swept"], "ball jumps through a body part between two frames")
    put("self_overlap", res["self_overlap"], "body parts cutting through each other (number of faces)")
    put("floor", res["floor"], "under the floor")
    if args.ring_mesh:
        put("ring", ring_rows, ring_note)
    put("rim", res["rim"], f"ball into the rim metal (touch frames: {runs(sorted(rim_touch)) or 'none'})")
    if board is not None:
        put("board", res["board"], f"ball into the backboard (touch frames: {runs(board_touch) or 'none'})")
    if net is not None:
        put("net", res["net"], f"net cords inside the ball (touch frames: {runs(net_touch) or 'none'})")

    # what touches the ball in each frame (a fast ball can meet the floor, rim or board between two frames)
    n_f = len(frames)
    err = free_fall_errors(ball_path, fps)
    vel = (ball_path[2:] - ball_path[:-2]) * fps / 2 if n_f > 2 else np.zeros((0, 3))
    left = [drag_free_error(e, v) for e, v in zip(err, vel)]
    steps = np.r_[0.0, np.linalg.norm(np.diff(ball_path, axis=0), axis=1)]
    touched = []
    for i, f in enumerate(frames):
        s_ = max(steps[i], steps[min(i + 1, n_f - 1)])
        c = ball_path[i]
        rho = math.hypot(c[0] - rim_c[0], c[1] - rim_c[1])
        in_net = net is None and rho < ring_r + 0.05 and -0.6 < c[2] - rim_c[2] < 0.02 and s_ * fps > 0.3
        touched.append(min(hand_gap[i], other_gap[i]) < args.held_gap or c[2] - ball_r - args.floor < 0.015 + s_
                       or f in rim_touch or f in board_touch or f in net_touch or in_net)
    nc_rows = [(frames[i + 1], round(left[i], 1)) for i in range(len(left))
               if left[i] > args.push_tol and not any(touched[i:i + 3])]
    put("no_contact", nc_rows, f"ball leaves free fall by more than {args.push_tol} m/s2 with nothing touching it")

    # floor bounces
    b_fail, b_warn, report["bounces"] = [], [], []
    for i, v_in, v_out, h in floor_bounces(ball_path[:, 2], ball_r, fps, args.floor):
        e = v_out / v_in
        report["bounces"].append({"frame": frames[i], "speed_in": round(v_in, 2), "speed_out": round(v_out, 2),
                                  "restitution": round(e, 2), "gap_to_floor_m": round(h, 3)})
        if h > 0.025:
            b_fail.append((frames[i], "turns above the floor (m)", round(h, 3)))
        elif e > 0.95:
            b_fail.append((frames[i], "comes up faster than a ball can", round(e, 2)))
        elif e < 0.65:
            b_warn.append((frames[i], "dead bounce, a real ball gives back 0.74 to 0.79", round(e, 2)))
    said = "; ".join(f"frame {b['frame']}: gives back {b['restitution']}" for b in report["bounces"]) or "none in the clip"
    put("bounce", b_fail or b_warn, "floor bounces: " + said, "FAIL" if b_fail else "WARN")

    # feet: hanging still just off the floor, and the whole body hanging in the air
    if all(len(v) == n_f for v in feet.values()):
        rows = []
        for sd, vals in feet.items():
            h = [v[0] for v in vals]
            for a, b in still_spans(h, [v[1] for v in vals], fps):
                rows += [(frames[i], "foot." + sd, round(h[i], 3)) for i in range(a, b + 1)]
        put("hover", rows, "foot held still 1.5 to 6 cm above the floor")
        up = [i for i in range(n_f) if all(v[i][0] > 0.02 for v in feet.values())]
        rows, hops, said = [], [], []
        for part_ in runs(up).split(", ") if up else []:
            a, b = (int(x) for x in (part_.split("-") * 2)[:2])
            if b - a < 5:
                continue
            t = np.arange(b - a + 1) / fps
            g_fit = -2 * float(np.polyfit(t, [com[i][2] for i in range(a, b + 1)], 2)[0])
            said.append(f"frames {frames[a]}-{frames[b]}: {(b - a + 1) / fps:.2f} s, falls at {g_fit:.1f} m/s2")
            hop = (b - a + 1) / fps < 0.2                 # too short to measure well: a warning only
            if not 7.0 < g_fit < 13.0:
                (hops if hop else rows).extend( [(frames[i], "falls at (m/s2)", round(g_fit, 1)) for i in range(a, b + 1)])
        put("airborne", rows + hops, "both feet off the floor, body must fall at about 9.8 m/s2: " + ("; ".join(said) or "never"),
            "FAIL" if rows else "WARN")

    # held: from catch to release the ball touches a hand every frame
    held_rows = []
    if args.catch and args.release:
        for i, f in enumerate(frames):
            if args.catch <= f < args.release and hand_gap[i] > args.held_gap:
                held_rows.append((f, round(hand_gap[i], 3)))
    put("held", held_rows, f"ball more than {args.held_gap*100:.1f} cm from both hands while held")

    # flight: free fall from release to the first rim, board or net touch (or the end)
    flight_rows = []
    if args.release:
        touches = [f for f in rim_touch + board_touch + net_touch if f > args.release]
        end = min(touches) - 1 if touches else f1
        a = args.release + 1
        idx = [frames.index(f) for f in range(a, end + 1) if f in frames]
        if len(idx) >= 3:
            ferr = free_fall_errors(ball_path[idx], fps)
            for j, e in enumerate(ferr):
                if drag_free_error(e, vel[idx[j + 1] - 1]) > args.acc_tol:
                    flight_rows.append((frames[idx[j + 1]], round(float(e[2]), 2), round(math.hypot(e[0], e[1]), 2)))
        report["flight_window"] = [a, end]
    put("flight", flight_rows, f"ball not in free fall after the release (tolerance {args.acc_tol} m/s2, "
        "air drag allowed)")

    # make
    if args.expect_make:
        i = next((i for i in range(1, n_f)
                  if crosses_ring_down(ball_path[i - 1], ball_path[i], rim_c, ring_r - tube_r, ball_r)), None)
        detail = "ball centre never goes down through the ring"
        if i is not None:
            _, off = rim_entry(ball_path, i, rim_c)
            v = entry_velocity(ball_path, i, fps, rim_c[2])
            angle = math.degrees(math.atan2(-v[2], math.hypot(v[0], v[1])))
            low = math.degrees(math.asin(min(1.0, ball_r / (ring_r - tube_r))))
            report["rim_entry"] = {"frame": frames[i], "angle_deg": round(angle, 1), "speed_ms": round(float(
                np.linalg.norm(v)), 2), "off_centre_m": round(off, 3), "lowest_clean_angle_deg": round(low, 1)}
            detail = (f"through the ring at frame {frames[i]}: entry angle {angle:.0f} deg (under {low:.0f} it cannot go in "
                      f"clean), {np.linalg.norm(v):.1f} m/s, {off*100:.0f} cm off centre")
        report["checks"]["make"] = {"status": "FAIL" if i is None else "PASS", "frames": "", "detail": detail,
                                    "worst": [], "rows": []}
        if net is not None:
            rows, detail = [], "no make, so no net reaction to check"
            if i is not None:
                late = min(n_f, i + int(math.ceil(0.25 * fps)) + 1)
                peak = max(net_move[i - 1:late])
                close = next((j for j in range(n_f) if net_gap[j] < 0.05), i)
                early = [j for j in range(close - 1) if net_move[j] > 0.01]
                detail = f"net moves up to {peak*100:.1f} cm as the ball goes through"
                if peak < 0.01:
                    rows.append((frames[i], "net does not move", round(peak, 3)))
                rows += [(frames[j], "net moves before the ball gets there", round(net_move[j], 3)) for j in early]
            put("net_react", rows, detail)

    # joints
    if rig is not None:
        jr, hinges = joint_report(rig, frames, sc)
        report["hinges"] = hinges
        rows = []
        for k, vals in jr.items():
            for f, bend, side in vals:
                if bend < -args.hyper_tol:
                    rows.append((f, k, "backwards", round(bend, 1)))
                if abs(side) > args.side_tol:
                    rows.append((f, k, "sideways", round(side, 1)))
        blind = [k for k in hinges if k not in jr]
        put("joints", rows or [(f0, k, hinges[k]) for k in blind], f"knee/elbow bent backwards more than "
            f"{args.hyper_tol} deg or sideways more than {args.side_tol} deg"
            + (f" (not checked: {', '.join(blind)})" if blind else ""), "FAIL" if rows else "WARN")
    ran = report["checks"]
    needs = {"ring": "--ring-mesh", "board": "--board", "net": "--net", "net_react": "--net and --expect-make",
             "make": "--expect-make", "joints": "--rig", "airborne": "feet"}
    report["not_run"] = {k: v for k, v in needs.items() if k not in ran}
    if not (args.catch and args.release):
        report["not_run"]["held, flight"] = "--catch and --release"
        ran.pop("held")
        if not args.release:
            ran.pop("flight")
    report["parts"] = part_names
    return report


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("blend")
    ap.add_argument("--body", required=True)
    ap.add_argument("--ball", required=True)
    ap.add_argument("--rig")
    ap.add_argument("--extra", help="comma list of more objects for the floor check (shoes)")
    ap.add_argument("--rim", default="0,0,3.048", help="rim centre x,y,z (m); the ring is level")
    ap.add_argument("--ring-mesh", help="the drawn ring object; replaces --rim and the regulation ring size")
    ap.add_argument("--cloth", help="comma list of garments to check against the ball")
    ap.add_argument("--cloth-tol", type=float, default=0.025)
    ap.add_argument("--push-tol", type=float, default=4.0)
    ap.add_argument("--board")
    ap.add_argument("--net")
    ap.add_argument("--frames")
    ap.add_argument("--catch", type=int)
    ap.add_argument("--release", type=int)
    ap.add_argument("--expect-make", action="store_true")
    ap.add_argument("--rim-touch", default="", help="frames where a rim touch is planned, e.g. 120,121")
    ap.add_argument("--ball-r", type=float)
    ap.add_argument("--body-tol", type=float, default=0.004)
    ap.add_argument("--hand-tol", type=float, default=0.010)
    ap.add_argument("--held-gap", type=float, default=0.015)
    ap.add_argument("--floor", type=float, default=0.0)
    ap.add_argument("--floor-tol", type=float, default=0.01)
    ap.add_argument("--ball-floor-tol", type=float, default=0.012)
    ap.add_argument("--rim-tol", type=float, default=0.002)
    ap.add_argument("--net-tol", type=float, default=0.005)
    ap.add_argument("--overlap-min", type=int, default=1)
    ap.add_argument("--acc-tol", type=float, default=1.5)
    ap.add_argument("--hyper-tol", type=float, default=8.0)
    ap.add_argument("--side-tol", type=float, default=25.0)
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    args.rim_touch_frames = {int(x) for x in args.rim_touch.split(",") if x}
    rep = run(args)
    bad = [k for k, v in rep["checks"].items() if v["status"] == "FAIL"]
    for k, v in rep["checks"].items():
        print(f"{v['status']:4}  {k:12} {v['detail']}" + (f"  frames {v['frames']}" if v["frames"] else ""))
        for r in v["worst"][:12]:
            print("        ", r)
    if rep["not_run"]:
        print("SKIP  not checked:", "; ".join(f"{k} (needs {v})" for k, v in rep["not_run"].items()))
    print("CONTACT_CHECK", "FAIL " + ",".join(bad) if bad else "PASS")
    if args.json:
        with open(args.json, "w") as fh:
            json.dump(rep, fh, indent=1, default=float)
    return 1 if bad else 0


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    sys.exit(main(argv))
