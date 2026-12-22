"""grip_kit.py: hands that hold a basketball without cutting into it, on a Rigify rig (blender-moves kit).

Ball first. The ball path is the master: put the ball where the shot needs it, then put each hand on the ball by
its contact (where on the ball the palm sits, which way the fingers point), then curl every finger until its pads
touch the ball and no segment goes into it. The curl is solved on the rig itself (the real DEF bones after
Rigify's constraints), so what is solved is what renders.

    import grip_kit as gk
    radii = gk.finger_radii(body, rig, "R")                  # finger thickness, measured from the mesh once
    gk.hand_on_ball(rig, "R", ball_c, contact_dir, finger_dir, frame)   # palm on the ball (IK hand control)
    gaps = gk.grip(rig, "R", ball_c, frame, radii)           # curls keyed on the FK finger controls
    # gaps: {"index": [g1, g2, g3], ...} metres from each segment to the ball surface; 0 = touching

contact_dir: unit vector from the ball centre to the middle of the palm (the shooting hand under and behind the
ball at the set point has contact_dir pointing down and back). finger_dir: where the fingers point along the
ball (up for the guide hand on the side of the ball). Both in world space.

The rig must use Rigify finger controls (f_index.01.R ... thumb.03.R, the default human metarig). Masters stay
at rest; the solver keys the FK controls only.
"""
import math

import bpy
import numpy as np
from mathutils import Vector, Euler

import jumpshot_kit as jk

BALL_R = jk.BALL_R
FINGERS = ("thumb", "index", "middle", "ring", "pinky")


def ctrl_names(side, finger):
    """FK control names of a finger, base to tip."""
    if finger == "thumb":
        return ["thumb.0%d.%s" % (i, side) for i in (1, 2, 3)]
    return ["f_%s.0%d.%s" % (finger, i, side) for i in (1, 2, 3)]


def def_names(side, finger):
    if finger == "thumb":
        return ["DEF-thumb.0%d.%s" % (i, side) for i in (1, 2, 3)]
    return ["DEF-f_%s.0%d.%s" % (finger, i, side) for i in (1, 2, 3)]


def finger_radii(body, rig, side, min_weight=0.6):
    """Median distance from each finger segment's bone to its skin, from the mesh at rest: {finger: [r1, r2, r3]}.
    The pads sit this far from the bone, so a segment touches the ball when the bone is R + r from its centre."""
    W = {}
    gi = {g.index: g.name for g in body.vertex_groups}
    for v in body.data.vertices:
        for g in v.groups:
            if g.weight >= min_weight and g.group in gi:
                W.setdefault(gi[g.group], []).append(v.index)
    mw = body.matrix_world
    out = {}
    for f in FINGERS:
        rs = []
        for bn in def_names(side, f):
            b = rig.data.bones[bn]
            a = rig.matrix_world @ b.head_local
            c = rig.matrix_world @ b.tail_local
            idx = W.get(bn, [])
            if not idx:
                rs.append(0.008)
                continue
            P = np.array([mw @ body.data.vertices[i].co for i in idx])
            A, C = np.array(a), np.array(c)
            ab = C - A
            t = np.clip(((P - A) @ ab) / (ab @ ab), 0, 1)
            rs.append(float(np.median(np.linalg.norm(P - (A + t[:, None] * ab), axis=1))))
        out[f] = rs
    return out


def seg_gap(rig, bone, c, r, R=BALL_R):
    """Distance from the ball surface to the skin of one DEF segment (bone axis as a capsule of radius r).
    Negative = the segment is inside the ball by that much."""
    pb = rig.pose.bones[bone]
    a = rig.matrix_world @ pb.head
    b = rig.matrix_world @ pb.tail
    ab = b - a
    t = 0.0 if ab.length_squared < 1e-12 else max(0.0, min(1.0, (c - a).dot(ab) / ab.length_squared))
    return (c - (a + ab * t)).length - (R + r)


def curl_signs(rig, side, fingers=FINGERS):
    """{finger: [s1, s2, s3]}: +1 where +X on that FK control curls its segment toward the palm, else -1, read
    off the posed rig control by control (a generated rig can roll the knuckle control differently from the
    others). Controls are switched to XYZ rotation, as grip() keys them in XYZ (a generated Rigify rig can leave
    finger controls in quaternion mode, where an Euler change does nothing)."""
    _, n, _ = jk.palm_frame(rig, side)
    out = {}
    for f in fingers:
        signs = []
        for k, cname in enumerate(ctrl_names(side, f)):
            pb = rig.pose.bones[cname]
            if pb.rotation_mode != "XYZ":
                q = pb.matrix_basis.to_quaternion()
                pb.rotation_mode = "XYZ"
                pb.rotation_euler = q.to_euler("XYZ")
            old = tuple(pb.rotation_euler)
            tip = def_names(side, f)[k]
            bpy.context.view_layer.update()
            before = (rig.matrix_world @ rig.pose.bones[tip].tail).copy()
            pb.rotation_euler = (old[0] + math.radians(20), old[1], old[2])
            bpy.context.view_layer.update()
            after = (rig.matrix_world @ rig.pose.bones[tip].tail).copy()
            pb.rotation_euler = old
            bpy.context.view_layer.update()
            moved = (after - before).dot(n)
            if abs(moved) < 1e-5:
                raise RuntimeError("curl_signs: turning %s did not move its segment; check the finger controls" % cname)
            signs.append(1 if moved > 0 else -1)
        out[f] = signs
    return out


def palm_length(rig, side):
    """Wrist to the middle knuckle, metres (rest pose)."""
    a = rig.data.bones[jk.NAMES["hand_def"].format(s=side)].head_local
    b = rig.data.bones[jk.NAMES["middle_base"].format(s=side)].head_local
    return (b - a).length


def hand_on_ball(rig, side, c, contact_dir, finger_dir, frame, gap=0.003, anchor=0.85, R=BALL_R, ctrl=None):
    """Key the hand control so the palm touches the ball where a shooter's does: on the upper palm by the
    knuckles (anchor 0.85 = 85% of the way from the wrist to the middle knuckle), `gap` off the surface at
    contact_dir, palm facing the ball, fingers along finger_dir. The heel of the hand then stands off the ball by
    itself (the "light under the palm"); the fingers are wrapped on afterwards by grip().
    contact_dir: unit vector from the ball centre to that point of the palm. Returns the anchor point."""
    u = contact_dir.normalized()
    yd = (finger_dir - finger_dir.project(u)).normalized()
    anchor_pt = c + u * (R + gap)
    centre = anchor_pt - yd * ((anchor - 0.5) * palm_length(rig, side))
    jk.place_hand(rig, side, centre, -u, yd, frame, ctrl=ctrl, rest_offset=True)
    return anchor_pt


DEFAULT_RANGE = {
    "thumb": [(-30, 40), (-10, 60), (-10, 70)],
    "index": [(-15, 85), (-5, 105), (-5, 80)],
    "middle": [(-15, 85), (-5, 105), (-5, 80)],
    "ring": [(-15, 85), (-5, 105), (-5, 80)],
    "pinky": [(-15, 85), (-5, 105), (-5, 80)],
}


def grip(rig, side, c, frame, radii, R=BALL_R, fingers=FINGERS, spread=None, thumb_base=None, free=None,
         rng=DEFAULT_RANGE, start=(-5, 0, 0), relax=(10, 15, 10), step=1.0, key=True):
    """Close the hand on the ball the way a real hand lies on one: each finger closes from the knuckle out. The
    knuckle bends until the finger meets the ball; the segments up to the touching one then stay, and the next
    joint on bends until its segment meets the ball too, and so on to the tip. Every step that would go into the
    ball is undone, so nothing goes in and the pads end on the surface. A finger that meets nothing before its
    limits is set to a relaxed curl, which is what a real finger off the ball does. A finger that starts inside
    the ball (the hand is placed too deep, or the thumb is turned into it) is first opened until it is out:
    the thumb by turning its base away, the other fingers by straightening.

    spread: {finger: degrees} side spread at the knuckle (local Z on the first control); a shooter's hand is
    spread wide on the ball.
    thumb_base: (x_deg, z_deg) for thumb.01 (how far the thumb is opened away from the index).
    free: fingers to leave off the ball (relaxed), e.g. a guide hand's thumb.
    Returns {finger: [gap per segment, metres]}: segment skin to the ball surface, 0 = touching."""
    sc = bpy.context.scene
    sc.frame_set(frame)
    spread = dict(spread or {})
    free = set(free or ())
    todo = list(fingers)
    signs = curl_signs(rig, side, todo)
    pbs = rig.pose.bones
    angles = {f: [math.radians(start[k]) for k in range(3)] for f in todo}
    tb = list(thumb_base) if thumb_base else None

    def apply():
        for f in todo:
            for k, n in enumerate(ctrl_names(side, f)):
                pb = pbs[n]
                pb.rotation_mode = "XYZ"
                x, z = signs[f][k] * angles[f][k], 0.0
                if k == 0 and f in spread:
                    z = math.radians(spread[f])
                if k == 0 and f == "thumb" and tb:
                    x, z = signs[f][0] * math.radians(tb[0]), math.radians(tb[1])
                pb.rotation_euler = Euler((x, 0.0, z))
        bpy.context.view_layer.update()

    def gaps_of(f):
        return [seg_gap(rig, n, c, radii[f][k], R) for k, n in enumerate(def_names(side, f))]

    first = {f: (1 if (f == "thumb" and tb) else 0) for f in todo}
    apply()
    # start each finger straight: a rig's rest pose can carry a bend at the middle joints, and a bent finger
    # closing on a ball meets it with the tip first (a claw) instead of lying on it
    for f in todo:
        if f == "thumb":
            continue
        dn = def_names(side, f)
        for k in (1, 2):
            def straightness(a):
                angles[f][k] = a
                apply()
                p0, p1 = pbs[dn[k - 1]], pbs[dn[k]]
                d0 = (p0.tail - p0.head).normalized()
                d1 = (p1.tail - p1.head).normalized()
                return d0.dot(d1)
            best = max((straightness(math.radians(a)), math.radians(a)) for a in range(-40, 41, 4))[1]
            best = max((straightness(best + math.radians(a)), best + math.radians(a)) for a in (-3, -2, -1, 0, 1, 2, 3))[1]
            angles[f][k] = best
    apply()
    # open any finger that starts inside the ball
    for f in todo:
        if f in free or min(gaps_of(f)) >= 0:
            continue
        if f == "thumb" and tb:
            base = tb[1]
            for d in range(5, 95, 5):
                ok = None
                for sgn in (1, -1):
                    tb[1] = base + sgn * d
                    apply()
                    if min(gaps_of(f)) >= 0:
                        ok = tb[1]
                        break
                if ok is not None:
                    break
            else:
                tb[1] = base
                apply()
            continue
        lo = [math.radians(rng[f][k][0]) for k in range(3)]
        while min(gaps_of(f)) < 0 and any(angles[f][k] > lo[k] for k in range(first[f], 3)):
            for k in range(first[f], 3):
                angles[f][k] = max(lo[k], angles[f][k] - math.radians(step))
            apply()
    cur = {f: (3 if f in free or min(gaps_of(f)) < 0 else first[f]) for f in todo}
    touched = {f: f not in free and min(gaps_of(f)) < 0.0005 for f in todo}
    st = math.radians(step)
    while any(cur[f] < 3 for f in todo):
        moving = [f for f in todo if cur[f] < 3]
        before = {f: list(angles[f]) for f in moving}
        for f in moving:
            j = cur[f]
            angles[f][j] = min(angles[f][j] + st, math.radians(rng[f][j][1]))
        apply()
        for f in moving:
            g = gaps_of(f)
            hit = [k for k in range(3) if g[k] < 0]
            j = cur[f]
            if hit:
                touched[f] = True
                angles[f] = before[f]               # undo the step that went in
                cur[f] = max(hit) + 1 if max(hit) >= j else j + 1
            elif angles[f][j] >= math.radians(rng[f][j][1]) - 1e-6:
                cur[f] = j + 1
        apply()
    for f in todo:
        if f in free or not touched[f]:
            angles[f] = [math.radians(relax[k]) for k in range(3)]
    apply()
    for f in todo:                       # a relaxed finger must not end in the ball either: straighten it out
        if not (f in free or not touched[f]):
            continue
        lo = [math.radians(rng[f][k][0]) for k in range(3)]
        while min(gaps_of(f)) < 0 and any(angles[f][k] > lo[k] for k in range(first[f], 3)):
            for k in range(first[f], 3):
                angles[f][k] = max(lo[k], angles[f][k] - math.radians(step))
            apply()
        if f == "thumb" and tb and min(gaps_of(f)) < 0:
            base = tb[1]
            for d in range(5, 95, 5):
                hitfree = False
                for sgn in (1, -1):
                    tb[1] = base + sgn * d
                    apply()
                    if min(gaps_of(f)) >= 0:
                        hitfree = True
                        break
                if hitfree:
                    break
    gaps = {f: gaps_of(f) for f in todo}
    if key:
        for f in todo:
            for n in ctrl_names(side, f):
                pbs[n].keyframe_insert("rotation_euler", frame=frame)
    return gaps


PAD = Vector((0.0, 0.0, 1.0))            # pad side of a finger's DEF bone on MPFB/Rigify bodies; the nail is on -Z


def pad_angles(rig, side, c, fingers=FINGERS, pad=PAD):
    """{finger: [degrees per segment]}: how far the pad of each segment is turned away from the ball. 0 = pad flat on
    the ball, 90 = lying on its side. grip() only measures distance, so a thumb can pass it while twisted: look at
    the last thumb segment here as well."""
    out = {}
    for f in fingers:
        o = []
        for n in def_names(side, f):
            pb = rig.pose.bones[n]
            h, t = rig.matrix_world @ pb.head, rig.matrix_world @ pb.tail
            ax = (t - h).normalized()
            v = c - (h + t) / 2
            v = v - ax * v.dot(ax)
            o.append(math.degrees((rig.matrix_world.to_3x3() @ pb.matrix.to_3x3() @ pad).angle(v)))
        out[f] = o
    return out


def flat_thumb(rig, side, c, frame, radii, spread_deg=55.0, R=BALL_R, pad=PAD, key=True):
    """Turn the thumb until its pad, not its edge, lies on the ball. Run it after grip().

    spread_deg: angle round the ball from the index fingertip to the thumb tip (Curry about 55, off close-ups).
    Returns (pad angles per thumb segment, gaps per segment in metres)."""
    from scipy.optimize import minimize
    bpy.context.scene.frame_set(frame)
    pbs = rig.pose.bones
    ctl, dfn = ctrl_names(side, "thumb"), def_names(side, "thumb")
    mir = 1 if side == "R" else -1
    sg = []
    for k, n in enumerate(ctl):             # bend sign asked of the thumb's own pad: "toward the palm" is wrong for a thumb
        pb = pbs[n]
        pb.rotation_mode = "XYZ"
        d = pbs[dfn[k]]
        bpy.context.view_layer.update()
        ax, p = (d.tail - d.head).copy(), d.matrix.to_3x3() @ pad
        old = pb.rotation_euler.copy()
        pb.rotation_euler.x += .15
        bpy.context.view_layer.update()
        sg.append(1 if ((d.tail - d.head) - ax).dot(p) > 0 else -1)
        pb.rotation_euler = old
        bpy.context.view_layer.update()
    tip = rig.matrix_world @ pbs[def_names(side, "index")[2]].tail - c

    def put(q):
        pbs[ctl[0]].rotation_euler = (sg[0] * q[0], mir * q[1], mir * q[2])
        pbs[ctl[1]].rotation_euler = (sg[1] * q[3], mir * q[1] * .35, 0)
        pbs[ctl[2]].rotation_euler = (sg[2] * q[4], mir * q[1] * .2, 0)
        bpy.context.view_layer.update()

    def read():
        return (pad_angles(rig, side, c, ("thumb",), pad)["thumb"],
                [seg_gap(rig, n, c, radii["thumb"][k], R) for k, n in enumerate(dfn)],
                math.degrees((rig.matrix_world @ pbs[dfn[2]].tail - c).angle(tip)))

    lim = np.array([(-.5, .7), (-1.1, 1.1), (-1.1, 1.1), (-.15, .7), (-.15, .6)])

    def cost(q):
        put(q)
        a, g, sp = read()
        out = np.maximum(0, np.maximum(lim[:, 0] - q, q - lim[:, 1])).sum()
        return ((a[2] / 12) ** 2 + (a[1] / 18) ** 2 + (a[0] / 45) ** 2 + .5 * (max(0, g[2]) / .001) ** 2
                + (max(0, g[1] - .002) / .003) ** 2 + sum((min(0, x) / .0004) ** 2 for x in g)
                + ((sp - spread_deg) / 5) ** 2 + 60 * out + .3 * (q[1] ** 2 + q[3] ** 2 + q[4] ** 2))

    best = None
    for y0 in (-.6, .6):
        for z0 in (.1, .5):
            r = minimize(cost, [.17, y0, z0, .15, .15], method="Nelder-Mead", options=dict(maxfev=260))
            best = r if best is None or r.fun < best.fun else best
    best = minimize(cost, best.x, method="Nelder-Mead", options=dict(maxfev=250))
    put(best.x)
    if key:
        for n in ctl:
            pbs[n].keyframe_insert("rotation_euler", frame=frame)
    a, g, _ = read()
    return a, g


def check_grip(gaps, touching=("index", "middle", "ring"), tol=0.003):
    """(ok, notes): no segment inside the ball by more than tol, and the distal pad of each touching finger
    within tol of the surface."""
    notes = []
    for f, g in gaps.items():
        for k, v in enumerate(g):
            if v < -tol:
                notes.append("%s seg %d is %.1f mm inside the ball" % (f, k + 1, -v * 1000))
    for f in touching:
        if f in gaps and min(gaps[f]) > tol:
            notes.append("%s does not touch the ball (%.1f mm off)" % (f, min(gaps[f]) * 1000))
    return (not notes), notes
