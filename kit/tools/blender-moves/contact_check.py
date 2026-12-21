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
  net            net vertices end up inside the ball (the ball went through the strings instead of pushing them).
  make           the ball's centre crosses the rim plane downward inside the ring (only with --expect-make).
  flight         between --release and the first rim/board/net contact the ball must be a free fall: vertical
                 acceleration -9.81 m/s2 and horizontal close to zero (air drag on a ball is under 1 m/s2).
  held           between --catch and --release the ball must touch a hand every frame (no floating ball).
  joints         knees and elbows bend only one way (no bending backwards past straight, no sideways bend).

    python contact_check.py shot.blend --body Body --ball Ball [--rig rig] [--rim 0,0,3.048] [--board Board]
        [--net Net] [--frames 1-140] [--catch 20 --release 41] [--expect-make] [--json out.json]

Exit 1 on any FAIL. Every number is printed with the frames it happened on, so a fault can be found and fixed.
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
    mw = np.array(rig.matrix_world)
    for f in frames:
        sc.frame_set(f)
        for k in out:
            a, b = chains[k]
            ma = mw @ np.array(a.matrix)
            mb = mw @ np.array(b.matrix)
            da = ma[:3, 1] / np.linalg.norm(ma[:3, 1])      # bone Y = along the bone
            db = mb[:3, 1] / np.linalg.norm(mb[:3, 1])
            hinge = ma[:3, 0] / np.linalg.norm(ma[:3, 0])   # bone X of the upper bone = the hinge axis in Rigify
            bend = math.degrees(math.atan2(float(np.cross(da, db) @ hinge), float(da @ db)))
            side = math.degrees(math.asin(max(-1.0, min(1.0, float(db @ hinge)))))
            out[k].append((f, bend, side))
    return out


def run(args):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    bpy.ops.wm.open_mainfile(filepath=args.blend, load_ui=False, use_scripts=False)
    sc = bpy.context.scene
    fps = sc.render.fps / sc.render.fps_base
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
    ring_r = RIM_INNER_R + RIM_TUBE_R
    # modifiers that change the vertex count (Mask under the clothes, Subdivision) are switched off for the check,
    # so the evaluated body keeps the rest mesh's vertex order and every vertex keeps its part
    parts = vertex_parts(body)
    keep = {"ARMATURE", "LATTICE", "MESH_DEFORM", "SURFACE_DEFORM", "CORRECTIVE_SMOOTH", "LAPLACIANSMOOTH", "SMOOTH",
            "CLOTH", "HOOK", "SHRINKWRAP", "DISPLACE", "WARP", "CAST", "SIMPLE_DEFORM"}
    for m in body.modifiers:
        if m.type not in keep:
            m.show_viewport = False
    part_names = sorted({p for p in parts if p})
    hand_set = {i for i, p in enumerate(parts) if p in HAND_PARTS}

    res = {k: [] for k in ("ball_body", "ball_inside", "self_overlap", "floor", "rim", "board", "net", "held")}
    ball_path, hand_gap = [], []
    rim_touch, board_touch, net_touch = [], [], []
    net_rest = None
    if net is not None:
        sc.frame_set(f0)
        net_rest, _ = _mesh_world(net, bpy.context.evaluated_depsgraph_get())
    dg = bpy.context.evaluated_depsgraph_get()

    for f in frames:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        co, polys = _mesh_world(body, dg)
        if len(co) != len(parts):
            raise SystemExit(f"body vertex count changed by a modifier ({len(co)} vs {len(parts)}): switch it off")
        bc = np.array(ball.evaluated_get(dg).matrix_world.translation)
        ball_path.append(bc)

        # ball against the body: "inside" is decided on the whole drawn body (a closed surface); how deep the ball
        # sinks into each part is measured on that part's own surface, from outside
        by_part, drawn_polys, poly_part = {}, [], []
        for pi, poly in enumerate(polys):
            ps = [parts[v] for v in poly]
            if None in ps:
                continue
            drawn_polys.append(poly)
            poly_part.append(max(set(ps), key=ps.count))
            if len(set(ps)) == 1:
                by_part.setdefault(ps[0], []).append(poly)
        vco = [Vector(v) for v in co]
        whole = BVHTree.FromPolygons(vco, drawn_polys, all_triangles=False)
        worst = (0.0, None)
        min_hand_gap = 9.0
        loc, nrm, wi, wdist = whole.find_nearest(Vector(bc))
        if loc is not None and float((Vector(bc) - loc).dot(nrm)) < 0.0:
            p = poly_part[wi]
            res["ball_inside"].append((f, p, round(ball_r + wdist, 3)))
            worst = (ball_r + wdist, p)
        else:
            for p, pl in by_part.items():
                hit = BVHTree.FromPolygons(vco, pl, all_triangles=False).find_nearest(Vector(bc))
                if hit[0] is None:
                    continue
                depth = ball_r - hit[3]
                if p in HAND_PARTS:
                    min_hand_gap = min(min_hand_gap, -depth)
                tol = args.hand_tol if p in HAND_PARTS else args.body_tol
                if depth > tol and depth > worst[0]:
                    worst = (depth, p)
        if worst[1] is not None:
            res["ball_body"].append((f, worst[1], round(worst[0], 3)))
        hand_gap.append(min_hand_gap)

        # parts that may not cut through each other
        trees = {p: BVHTree.FromPolygons(vco, pl, all_triangles=False) for p, pl in by_part.items()}
        for a, b in FORBIDDEN_PAIRS:
            if a in trees and b in trees:
                pairs = trees[a].overlap(trees[b])
                if len(pairs) >= args.overlap_min:
                    res["self_overlap"].append((f, f"{a}/{b}", len(pairs)))

        # floor (body, extra objects such as shoes, ball)
        drawn = [i for i, p in enumerate(parts) if p is not None]
        lows = [(float(co[drawn, 2].min()), "body:" + str(parts[drawn[int(np.argmin(co[drawn, 2]))]]))]
        for ob in extra:
            eco, _ = _mesh_world(ob, dg)
            lows.append((float(eco[:, 2].min()), ob.name))
        low, who = min(lows)
        if low < args.floor - args.floor_tol:
            res["floor"].append((f, who, round(args.floor - low, 3)))
        if bc[2] - ball_r < args.floor - args.ball_floor_tol:
            res["floor"].append((f, "ball", round(args.floor - (bc[2] - ball_r), 3)))

        # rim, board, net
        gap = sphere_torus_gap(bc, ball_r, rim_c, ring_r, RIM_TUBE_R)
        if gap < 0.002:
            rim_touch.append(f)
            if gap < -args.rim_tol and f not in args.rim_touch_frames:
                res["rim"].append((f, round(-gap, 3)))
        if board is not None:
            bev = board.evaluated_get(dg)
            m = np.array(bev.matrix_world)
            axes = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)
            half = np.array(board.dimensions) / 2.0
            bb = np.array([c for c in board.bound_box])
            center_local = bb.mean(axis=0)
            center = m[:3, :3] @ center_local + m[:3, 3]
            g2 = sphere_box_gap(bc, ball_r, center, axes.T, half)
            if g2 < 0.002:
                board_touch.append(f)
                if g2 < -args.rim_tol:
                    res["board"].append((f, round(-g2, 3)))
        if net is not None:
            nco, _ = _mesh_world(net, dg)
            dn = np.linalg.norm(nco - bc, axis=1)
            inside_n = int((dn < ball_r - args.net_tol).sum())
            if (dn < ball_r + 0.01).any():
                net_touch.append(f)
            if inside_n:
                res["net"].append((f, inside_n))

    ball_path = np.array(ball_path)
    report = {"blend": args.blend, "frames": [f0, f1], "fps": fps, "ball_r": round(ball_r, 4), "checks": {}}

    def put(name, rows, detail):
        report["checks"][name] = {"status": "FAIL" if rows else "PASS", "frames": runs(sorted({r[0] for r in rows})),
                                  "detail": detail, "rows": rows[:40]}

    put("ball_body", res["ball_body"], f"ball deeper than {args.body_tol*100:.1f} cm into a body part "
        f"({args.hand_tol*100:.1f} cm for hands)")
    put("ball_inside", res["ball_inside"], "ball centre inside the body")
    put("self_overlap", res["self_overlap"], "body parts cutting through each other")
    put("floor", res["floor"], "under the floor")
    put("rim", res["rim"], f"ball into the rim metal (touch frames: {runs(rim_touch) or 'none'})")
    put("board", res["board"], f"ball into the backboard (touch frames: {runs(board_touch) or 'none'})")
    put("net", res["net"], f"net strings inside the ball (touch frames: {runs(net_touch) or 'none'})")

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
            err = free_fall_errors(ball_path[idx], fps)
            for j, e in enumerate(err):
                if abs(e[2]) > args.acc_tol or math.hypot(e[0], e[1]) > args.acc_tol:
                    flight_rows.append((frames[idx[j + 1]], round(float(e[2]), 2), round(math.hypot(e[0], e[1]), 2)))
        report["flight_window"] = [a, end]
    put("flight", flight_rows, f"ball not in free fall after the release (tolerance {args.acc_tol} m/s2)")

    # make
    if args.expect_make:
        made = any(crosses_ring_down(ball_path[i - 1], ball_path[i], rim_c, RIM_INNER_R, ball_r)
                   for i in range(1, len(ball_path)))
        report["checks"]["make"] = {"status": "PASS" if made else "FAIL", "frames": "",
                                    "detail": "ball centre goes down through the ring", "rows": []}

    # joints
    if rig is not None:
        jr = joint_report(rig, frames, sc)
        rest = {}
        rows = []
        for k, vals in jr.items():
            bends = [v[1] for v in vals]
            # the bend sign that means "bent" is the one the deepest bend has
            sign = 1.0 if max(bends) >= -min(bends) else -1.0
            rest[k] = sign
            for f, bend, side in vals:
                if sign * bend < -args.hyper_tol:
                    rows.append((f, k, "backwards", round(sign * bend, 1)))
                if abs(side) > args.side_tol:
                    rows.append((f, k, "sideways", round(side, 1)))
        put("joints", rows, f"knee/elbow bent backwards more than {args.hyper_tol} deg or sideways more than "
            f"{args.side_tol} deg")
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
        for r in v["rows"][:6]:
            print("        ", r)
    print("CONTACT_CHECK", "FAIL " + ",".join(bad) if bad else "PASS")
    if args.json:
        with open(args.json, "w") as fh:
            json.dump(rep, fh, indent=1, default=float)
    return 1 if bad else 0


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    sys.exit(main(argv))
