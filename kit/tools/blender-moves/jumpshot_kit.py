"""jumpshot_kit.py: Blender 5.x helpers for a jump shot on a Rigify rig (MPFB body or any Rigify human).

Run inside Blender (headless is fine):  blender -b shot.blend -P your_script.py
In your script:  import sys; sys.path.append("<folder of this file>"); import jumpshot_kit as jk

What it does (each function is independent):
  aim_at_target()      head + neck Damped Track to the rim, eyes too (Rigify "eyes" control or eye bones)
  palm_frame()         where a hand's palm is and which way it faces, from the rig's own bones
  place_hand()         key a hand control so its palm sits at a point, facing a direction, fingers along a direction
  ball_from_hand()     key the ball ON the shooting palm until release (kills single-camera depth drift),
                       then a ballistic arc to the rim with backspin
  finger_peel()        key the shooting fingers rolling off the ball in order (pinky first, index last)
  make_garment()       cut a jersey/shorts/sleeve from the body's own faces, push it out, same weights, Shrinkwrap
                       "outside" after the Armature so it can't sink into the skin, mask the body under it
  qa_report()          numbers that can say no: ball-hand gap, guide palm vs shot line, head aim error,
                       garment verts inside the skin, joint pops per frame

Bone names default to Rigify's generated rig (head, neck, eyes, hand_ik.R, f_index.01.R ...). Tested 15 Dec 2026 on
bpy 5.2.6 LTS with a Rigify human metarig rig (recipes/test_kit.py). MPFB's "Rigify" export uses the same generator,
so the names should match; print rig.pose.bones.keys() once and adjust the NAMES dict if not.
"""
import math
import bpy
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

NAMES = dict(head="head", neck="neck", eyes="eyes",
             hand_def="DEF-hand.{s}", hand_ik="hand_ik.{s}", hand_fk="hand_fk.{s}",
             finger="f_{f}.0{i}.{s}", thumb="thumb.0{i}.{s}",
             index_base="ORG-f_index.01.{s}", pinky_base="ORG-f_pinky.01.{s}", middle_base="ORG-f_middle.01.{s}")
BALL_R = 0.1194          # NBA size-7 ball, 29.5 in circumference -> 0.1194 m radius
RIM_H = 3.048            # 10 ft


def _scene():
    return bpy.context.scene


def _rest_world(rig, name):
    return rig.matrix_world @ rig.data.bones[name].matrix_local


def _pose_world(rig, name):
    return rig.matrix_world @ rig.pose.bones[name].matrix


def best_track_axis(rig, bone, world_dir):
    """Which local axis of `bone` (at rest) points closest to world_dir -> Damped Track enum, alignment."""
    m = _rest_world(rig, bone).to_3x3().normalized()
    best = None
    for i, ax in enumerate("XYZ"):
        for sgn, pre in ((1, "TRACK_"), (-1, "TRACK_NEGATIVE_")):
            d = (m.col[i] * sgn).dot(world_dir.normalized())
            if best is None or d > best[1]:
                best = (pre + ax, d)
    return best


def _key_influence(con, keys):
    for f, v in keys:
        con.influence = v
        con.keyframe_insert("influence", frame=f)


def aim_at_target(rig, target, front=Vector((0, -1, 0)), keys=None, head_inf=0.55, neck_inf=0.25, eyes=True):
    """Damped Track on neck (a share of the turn) and head (more) to `target` (an Empty on the rim); the EYES do
    the rest. Defaults are partial on purpose: full head tracking lifts the chin at a rim 1+ m above the eyes
    (seen in a review of a first draft: the chin went up while the eyes should be on the rim).
    keys: [(frame, 0..1), ...] fades the whole aim in/out (e.g. 0 while dribbling, 1 from the pickup)."""
    made = []
    for bone, inf in ((NAMES["neck"], neck_inf), (NAMES["head"], head_inf)):
        if bone not in rig.pose.bones:
            continue
        axis, align = best_track_axis(rig, bone, front)
        if align < 0.7:   # head bone points up; its face axis is the one closest to the character's front
            print(f"[aim] warning: {bone} best axis {axis} only {align:.2f} aligned with front")
        con = rig.pose.bones[bone].constraints.new("DAMPED_TRACK")
        con.name, con.target, con.track_axis = "aim_rim", target, axis
        if keys:
            _key_influence(con, [(f, v * inf) for f, v in keys])
        else:
            con.influence = inf
        made.append((bone, axis, round(align, 2)))
    if eyes:
        if NAMES["eyes"] in rig.pose.bones:          # Rigify face: the eyes already look at this control
            con = rig.pose.bones[NAMES["eyes"]].constraints.new("COPY_LOCATION")
            con.name, con.target = "eyes_on_rim", target
            if keys:
                _key_influence(con, keys)
            made.append((NAMES["eyes"], "COPY_LOCATION", 1.0))
        else:                                          # plain eye bones (MPFB default rig etc.)
            for pb in rig.pose.bones:
                n = pb.name.lower()
                if "eye" in n and not n.startswith(("def-", "org-", "mch-")) and "lid" not in n:
                    axis, align = best_track_axis(rig, pb.name, front)
                    con = pb.constraints.new("DAMPED_TRACK")
                    con.name, con.target, con.track_axis = "eye_rim", target, axis
                    if keys:
                        _key_influence(con, keys)
                    made.append((pb.name, axis, round(align, 2)))
    return made


def palm_frame(rig, side, posed=True):
    """(palm_centre, palm_normal, finger_dir) in world space for side 'L'/'R'.
    Normal sign is fixed at REST so it points down for a T/A pose with palms down (MPFB and Rigify default)."""
    s = side
    get = _pose_world if posed else _rest_world
    hand = get(rig, NAMES["hand_def"].format(s=s))
    idx = get(rig, NAMES["index_base"].format(s=s)).translation
    pky = get(rig, NAMES["pinky_base"].format(s=s)).translation
    mid = get(rig, NAMES["middle_base"].format(s=s)).translation
    y = hand.to_3x3().col[1].normalized()
    n = y.cross(idx - pky).normalized()
    # sign from the rest pose
    rh = _rest_world(rig, NAMES["hand_def"].format(s=s))
    ry = rh.to_3x3().col[1].normalized()
    ri = _rest_world(rig, NAMES["index_base"].format(s=s)).translation
    rp = _rest_world(rig, NAMES["pinky_base"].format(s=s)).translation
    if ry.cross(ri - rp).z > 0:
        n = -n
    centre = (hand.translation + mid) * 0.5 + n * 0.02   # middle of the palm, skin depth ~2 cm
    return centre, n, y


def place_hand(rig, side, palm_point, palm_normal, finger_dir, frame, ctrl=None, rest_offset=False):
    """Key the hand control (IK by default) so the palm centre sits on palm_point, palm faces palm_normal and the
    fingers run along finger_dir. Use for the guide hand: palm on the side of the ball, fingers UP, not at the rim.
    rest_offset=True takes the control-to-palm offset from the REST pose. The default reads it from the posed hand,
    which is wrong whenever the arm cannot reach its control (the call then never settles); use True when the
    target may be out of reach, and clamp the target to the arm's length yourself."""
    sc = _scene()
    sc.frame_set(frame)
    ctrl = ctrl or NAMES["hand_ik"].format(s=side)
    c0, n0, y0 = palm_frame(rig, side, posed=not rest_offset)
    yd = (finger_dir - finger_dir.project(palm_normal)).normalized()
    nd = palm_normal.normalized()
    B0 = Matrix((y0, n0, y0.cross(n0))).transposed()
    Bd = Matrix((yd, nd, yd.cross(nd))).transposed()
    R = Bd @ B0.inverted()
    pb = rig.pose.bones[ctrl]
    w = rig.matrix_world @ (rig.data.bones[ctrl].matrix_local if rest_offset else pb.matrix)
    rot = R @ w.to_3x3()
    loc = palm_point + R @ (w.translation - c0)
    pb.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(loc) @ rot.to_4x4())
    bpy.context.view_layer.update()
    pb.keyframe_insert("location", frame=frame)
    pb.keyframe_insert("rotation_quaternion" if pb.rotation_mode == "QUATERNION" else "rotation_euler", frame=frame)


def ball_from_hand(rig, ball, side, f_from, f_release, rim, launch_deg=50.0, spin_rps=2.0, f_end=None, roll=None):
    """Ball sits on the shooting palm from f_from to f_release (one key per frame, from the POSED hand, so the
    ball can never drift off to the side of the head), then flies a ballistic arc through the rim centre.
    launch_deg: release angle; measure it from your slow-mo rep (shooters are usually somewhere in the 45-55 range).
    spin_rps: backspin, turns per second (a guess unless measured).
    roll: [(frame, metres), ...] how far the contact has rolled from the palm centre toward the fingers. A real
    last touch is on the fingers, which puts the ball further from the wrist than a palm hold can. Keep it at or
    under 0.08: qa_report allows the ball 3 cm off the palm, and 8 cm of roll is 2.4 cm on that check."""
    sc = _scene()
    fps = sc.render.fps / sc.render.fps_base
    ball.rotation_mode = "XYZ"
    for f in range(f_from, f_release + 1):
        sc.frame_set(f)
        c, n, y = palm_frame(rig, side)
        if roll:
            fs = [r[0] for r in roll]
            if f <= fs[0]:
                a = roll[0][1]
            elif f >= fs[-1]:
                a = roll[-1][1]
            else:
                j = max(i for i in range(len(fs)) if fs[i] <= f)
                a = roll[j][1] + (roll[j + 1][1] - roll[j][1]) * (f - fs[j]) / float(fs[j + 1] - fs[j])
            c = c + y * a
        ball.location = c + n * BALL_R
        ball.keyframe_insert("location", frame=f)
    p0 = ball.location.copy()
    tgt = rim.matrix_world.translation
    flat = Vector((tgt.x - p0.x, tgt.y - p0.y, 0))
    d, dz, th, g = flat.length, tgt.z - p0.z, math.radians(launch_deg), 9.81
    denom = 2 * math.cos(th) ** 2 * (d * math.tan(th) - dz)
    if denom <= 0:
        raise ValueError("launch angle too flat to reach the rim from this release point")
    v = math.sqrt(g * d * d / denom)
    t_fl = d / (v * math.cos(th))
    hdir = flat.normalized()
    f_end = f_end or f_release + int(math.ceil(t_fl * fps)) + 2
    spin_axis = hdir.cross(Vector((0, 0, 1)))   # backspin: top of the ball rolls back toward the shooter
    for f in range(f_release, f_end + 1):
        t = (f - f_release) / fps
        ball.location = p0 + hdir * (v * math.cos(th) * t) + Vector((0, 0, v * math.sin(th) * t - 0.5 * g * t * t))
        ball.rotation_euler = (Matrix.Rotation(-2 * math.pi * spin_rps * t, 3, spin_axis)).to_euler()
        ball.keyframe_insert("location", frame=f)
        ball.keyframe_insert("rotation_euler", frame=f)
    return dict(speed_ms=round(v, 2), flight_s=round(t_fl, 2), release=tuple(round(x, 3) for x in p0))


def _curl_sign(rig, side):
    """+1 if rotating a finger segment +X curls it toward the palm on this rig, else -1."""
    sc = _scene()
    seg = rig.pose.bones[NAMES["finger"].format(f="index", i=2, s=side)]
    tipname = NAMES["finger"].format(f="index", i=3, s=side)
    _, n, _ = palm_frame(rig, side)
    before = _pose_world(rig, tipname).translation.copy()
    old = seg.rotation_mode
    seg.rotation_mode = "XYZ"
    seg.rotation_euler = (math.radians(20), 0, 0)
    bpy.context.view_layer.update()
    after = _pose_world(rig, tipname).translation.copy()
    seg.rotation_euler = (0, 0, 0)
    seg.rotation_mode = old
    bpy.context.view_layer.update()
    return 1 if (after - before).dot(n) > 0 else -1


def _key_curl(pb, deg, frame, sign):
    e = Euler((math.radians(deg) * sign, 0, 0))
    if pb.rotation_mode == "QUATERNION":
        pb.rotation_quaternion = e.to_quaternion()
        pb.keyframe_insert("rotation_quaternion", frame=frame)
    else:
        pb.rotation_euler = e
        pb.keyframe_insert("rotation_euler", frame=frame)


def finger_peel(rig, side, f_release, grip_deg=18, flick_deg=-8, relax_deg=40,
                order=(("pinky", -3), ("ring", -2), ("middle", -1), ("index", 0)), f_set=None, thumb_off=-2,
                flick_frames=3):
    """Key the shooting fingers: cupped on the ball (grip) -> roll off in order, index last (Human Kinetics
    excerpt: the ball leaves off the index finger pads) -> flick straight at the rim -> relax down (gooseneck).
    Offsets are in frames at 30 fps; at 60 fps double them."""
    sign = _curl_sign(rig, side)
    f_set = f_set or f_release - 8
    for name, off in list(order) + [("thumb", thumb_off)]:
        segs = [NAMES["thumb"].format(i=i, s=side) if name == "thumb" else NAMES["finger"].format(f=name, i=i, s=side)
                for i in (1, 2, 3)]
        for k, sname in enumerate(segs):
            if sname not in rig.pose.bones:
                continue
            pb = rig.pose.bones[sname]
            g = grip_deg * (1.0 if k else 0.6)
            _key_curl(pb, g, f_set, sign)                       # cupped on the ball at the set point
            _key_curl(pb, g, f_release + off - 1, sign)         # still on the ball
            _key_curl(pb, flick_deg, f_release + off - 1 + flick_frames, sign)  # this finger leaves: flicks straight
            _key_curl(pb, relax_deg * (0.5 if k == 0 else 1.0), f_release + off + 9, sign)  # relaxed, hanging
    return sign


def guide_hand_release(rig, f_release, side="L", lead=2):
    """Guide hand fingers: relaxed and open (never a claw), coming off `lead` frames before the shooting hand,
    staying open in the follow-through (a first draft had the left hand clawing at the rim like the shooting
    hand). Place the palm itself with place_hand (on the side of / under the ball as the REFERENCE shows)."""
    return finger_peel(rig, side, f_release - lead, grip_deg=12, flick_deg=2, relax_deg=8,
                       order=(("pinky", 0), ("ring", 0), ("middle", 0), ("index", 0)), thumb_off=0)


def ball_in_head_frame(rig, ball, front=Vector((0, -1, 0))):
    """Ball centre relative to the head at the current frame, in metres: (right, forward, up). Right is the
    character's right. Compare with the same numbers measured on the real rep's FRONT and SIDE frames (a first
    draft put the ball beside the head in the front view and too close to the face in the side view)."""
    hm = _pose_world(rig, NAMES["head"])
    axis, _ = best_track_axis(rig, NAMES["head"], front)
    ai, sg = "XYZ".index(axis[-1]), (-1 if "NEGATIVE" in axis else 1)
    fwd = hm.to_3x3().col[ai] * sg
    fwd.z = 0
    fwd.normalize()
    up = Vector((0, 0, 1))
    right = fwd.cross(up)
    d = ball.matrix_world.translation - hm.translation
    return d.dot(right), d.dot(fwd), d.dot(up)


def make_garment(body, rig, vgroup, name, offset=0.006, shrink_offset=0.004, hide_body=True, hide_threshold=0.5):
    """Jersey/shorts/sleeve from the body's own faces in `vgroup` (paint or assign it once in the .blend).
    Same topology = same weights, so it bends exactly with the skin; Shrinkwrap OUTSIDE after the Armature
    lifts any vertex that sinks under the posed skin back out by `shrink_offset`; a Mask hides skin under it."""
    import bmesh
    gi = body.vertex_groups[vgroup].index
    me = body.data.copy()
    me.name = name
    bm = bmesh.new()
    bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    keep = {v for v in bm.verts if v[dl].get(gi, 0.0) >= hide_threshold}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v in keep for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * offset
    bm.to_mesh(me)
    bm.free()
    g = bpy.data.objects.new(name, me)
    for col in body.users_collection:
        col.objects.link(g)
    g.matrix_world = body.matrix_world.copy()
    for vg in body.vertex_groups:
        if g.vertex_groups.get(vg.name) is None:
            g.vertex_groups.new(name=vg.name)
    arm = g.modifiers.new("Armature", "ARMATURE")
    arm.object = rig
    # Shrinkwrap must see the WHOLE posed skin. The body gets a Mask below, so wrap to an unmasked twin that
    # shares the body's mesh and only deforms (hidden in viewport and render).
    twin = bpy.data.objects.get(body.name + "_collide")
    if twin is None:
        twin = bpy.data.objects.new(body.name + "_collide", body.data)
        for col in body.users_collection:
            col.objects.link(twin)
        twin.matrix_world = body.matrix_world.copy()
        twin.modifiers.new("Armature", "ARMATURE").object = rig
        twin.hide_render = True
        twin.display_type = "BOUNDS"   # do NOT hide it in the viewport: hidden objects are not evaluated, so
                                       # the Shrinkwrap would wrap to the un-posed body (tested 15 Dec)
    sw = g.modifiers.new("KeepOutside", "SHRINKWRAP")
    sw.target, sw.wrap_method, sw.wrap_mode, sw.offset = twin, "NEAREST_SURFACEPOINT", "ABOVE_SURFACE", shrink_offset
    # ABOVE_SURFACE only lifts verts that sank below the skin (15 Dec test: OUTSIDE made clipping worse, 0% -> 3.7%)
    if hide_body:   # hide skin that is fully covered; edge ring stays so no gap shows at the hem
        hide = body.vertex_groups.get(vgroup + "_hide") or body.vertex_groups.new(name=vgroup + "_hide")
        core = []
        for v in body.data.vertices:
            w = next((e.weight for e in v.groups if e.group == gi), 0.0)
            if w >= 0.99:
                core.append(v.index)
        hide.add(core, 1.0, "REPLACE")
        m = body.modifiers.new("HideUnder_" + vgroup, "MASK")
        m.vertex_group, m.invert_vertex_group = hide.name, True
    return g


def inside_fraction(body, garment, tol=0.0):
    """Share of garment vertices that sit inside the posed body (current frame). 0.0 = no clipping."""
    dg = bpy.context.evaluated_depsgraph_get()
    be, ge = body.evaluated_get(dg), garment.evaluated_get(dg)
    # measure against the FULL body (masks off) so hidden skin still counts
    masks = [m for m in body.modifiers if m.type == "MASK" and m.show_viewport]
    for m in masks:
        m.show_viewport = False
    dg.update()
    be = body.evaluated_get(dg)
    bm_ = be.to_mesh()
    vn = [v.normal.copy() for v in bm_.vertices]
    polys = [list(pl.vertices) for pl in bm_.polygons]
    be.to_mesh_clear()
    tree = BVHTree.FromObject(be, dg)
    gm = ge.to_mesh()
    inv, mw = be.matrix_world.inverted(), ge.matrix_world
    bad = 0
    for v in gm.vertices:
        p = inv @ (mw @ v.co)
        hit = tree.find_nearest(p)
        if hit[0] is None:
            continue
        # smooth normal of the nearest face (face normals misjudge points near sharp edges)
        nrm = sum((vn[i] for i in polys[hit[2]]), Vector()).normalized()
        if (p - hit[0]).dot(nrm) < -tol:
            bad += 1
    n = len(gm.vertices)
    ge.to_mesh_clear()
    for m in masks:
        m.show_viewport = True
    return bad / max(n, 1)


def qa_report(rig, ball, rim, shoot="R", guide="L", f_from=None, f_release=None, front=Vector((0, -1, 0)),
              garments=(), body=None, pop_deg=25.0, frames=None, ref_ball_head=None, ref_frames=None,
              follow=15, chin_extra_deg=10.0, claw_deg=35.0, garment_skin=None, head_from=None, garment_tol=0.0):
    """Numbers that can say no (lesson from earlier AI animation work: a QA step that can block is what makes AI motion
    shippable). Returns dict; prints FAIL lines.
    ref_ball_head: {frame: (right, forward, up)} measured on the real rep at the set point and release (metres).
    ref_frames: {"pickup": n, "release": n} of the real rep at the SAME fps: game speed check (1 frame tolerance)
    plus the animation's own {"pickup_anim": n} if it differs from f_from.
    garment_tol: metres a cloth point may sit under the skin before it counts (default 0). Where low-poly skin
    folds onto itself (armpit, hip crease) no position is outside both folds. If you set this, say so in the report
    and print the zero-tolerance number beside it.
    head_from: first frame the head must be on the rim (default f_from, the pickup). Give the frame his chest has
    turned to the rim when he picks the ball up side-on: the head turns with the body, not 70 degrees ahead of it.
    garment_skin: {garment name: object}, the skin each garment is measured against (the body faces under it)
    instead of the whole body. Against the whole body, cloth that an arm or the other thigh presses on counts as
    "inside the skin" although nothing comes through it."""
    sc = _scene()
    frames = frames or range(sc.frame_start, sc.frame_end + 1)
    out = dict(fail=[])
    tgt = rim.matrix_world.translation
    head_axis, _ = best_track_axis(rig, NAMES["head"], front)
    ai = "XYZ".index(head_axis[-1])
    sg = -1 if "NEGATIVE" in head_axis else 1
    gaps, aims, prev = [], [], {}
    pops = []
    for f in frames:
        sc.frame_set(f)
        if f_from is not None and (head_from if head_from is not None else f_from) <= f <= f_release:
            c, n, _ = palm_frame(rig, shoot)
            gaps.append(abs((ball.matrix_world.translation - c).length - BALL_R))
            hm = _pose_world(rig, NAMES["head"])
            fwd = hm.to_3x3().col[ai] * sg
            aims.append(math.degrees(fwd.angle(tgt - hm.translation)))
        for pb in rig.pose.bones:
            if not pb.name.startswith("DEF-"):
                continue
            # parent-relative turn, so a fingertip isn't blamed for its whole finger's curl
            m = pb.matrix if pb.parent is None else pb.parent.matrix.inverted() @ pb.matrix
            q = m.to_quaternion()
            if pb.name in prev:
                a = math.degrees(prev[pb.name].rotation_difference(q).angle)
                a = min(a, 360.0 - a)   # q and -q are the same turn
                if a > pop_deg:
                    pops.append((f, pb.name, round(a, 1)))
            prev[pb.name] = q
    if gaps:
        out["ball_hand_gap_max_cm"] = round(max(gaps) * 100, 2)
        if max(gaps) > 0.03:
            out["fail"].append("ball leaves the palm before release")
        out["head_aim_err_deg_max"] = round(max(aims), 1)
        if max(aims) > 20:
            out["fail"].append("head not on the rim from pickup to release")
    if f_release is not None:
        sc.frame_set(f_release)
        shot = tgt - ball.matrix_world.translation
        shot.z = 0
        shot.normalize()
        worst_palm, worst_claw, chin = -1.0, 0.0, []
        for f in range(f_release, f_release + follow + 1):      # release AND follow-through
            sc.frame_set(f)
            _, n, y = palm_frame(rig, guide)
            worst_palm = max(worst_palm, n.dot(shot))
            for fn in ("index", "middle", "ring", "pinky"):
                for i in (2, 3):
                    bn = "DEF-f_%s.0%d.%s" % (fn, i, guide)
                    if bn in rig.pose.bones:
                        pb = rig.pose.bones[bn]
                        a = math.degrees((pb.parent.matrix.inverted() @ pb.matrix).to_quaternion().angle)
                        worst_claw = max(worst_claw, min(a, 360 - a))
        out["guide_palm_dot_shot_max"] = round(worst_palm, 2)    # ~0 = palm to the side (good), 1 = facing rim
        out["guide_finger_curl_max_deg"] = round(worst_claw, 1)
        if worst_palm > 0.5:
            out["fail"].append("guide palm faces the rim at release or in the follow-through")
        if worst_claw > claw_deg:
            out["fail"].append("guide fingers curl like a claw (should be relaxed and open)")
        for f in range(f_from if f_from is not None else f_release, f_release + 1):
            sc.frame_set(f)
            hm = _pose_world(rig, NAMES["head"])
            fwd = hm.to_3x3().col[ai] * sg
            to_rim = tgt - hm.translation
            el_head = math.degrees(math.asin(max(-1, min(1, fwd.normalized().z))))
            el_rim = math.degrees(math.asin(max(-1, min(1, to_rim.normalized().z))))
            chin.append(el_head - el_rim)
        out["chin_above_rim_line_deg_max"] = round(max(chin), 1)
        if max(chin) > chin_extra_deg:
            out["fail"].append("chin lifted: head points above the rim (let the eyes look up, not the chin)")
    if ref_ball_head:
        worst = 0.0
        for f, ref in ref_ball_head.items():
            sc.frame_set(int(f))
            got = ball_in_head_frame(rig, ball, front)
            worst = max(worst, max(abs(a - b) for a, b in zip(got, ref)))
            out.setdefault("ball_vs_head", {})[int(f)] = [round(x, 3) for x in got]
        out["ball_vs_head_err_cm_max"] = round(worst * 100, 1)
        if worst > 0.08:
            out["fail"].append("ball position vs head differs from the real rep by more than 8 cm (set point/release)")
    if ref_frames and f_from is not None and f_release is not None:
        anim = f_release - ref_frames.get("pickup_anim", f_from)
        real = ref_frames["release"] - ref_frames["pickup"]
        out["pickup_to_release_frames"] = dict(anim=anim, real=real)
        if abs(anim - real) > 1:
            out["fail"].append("not game speed: pickup-to-release takes %d frames, the real rep %d" % (anim, real))
    out["pops"] = pops[:20]
    if pops:
        out["fail"].append(f"{len(pops)} joint pops over {pop_deg} deg/frame (Euler flips? unroll rotations)")
    if body is not None:
        worst = {}
        for gname in garments:
            g = bpy.data.objects[gname]
            vals = []
            for f in frames:
                sc.frame_set(f)
                vals.append(inside_fraction((garment_skin or {}).get(gname, body), g, tol=garment_tol))
            worst[gname] = max(vals)
            if worst[gname] > 0.001:
                out["fail"].append(f"{gname}: {worst[gname]*100:.1f}% of verts inside the skin at worst")
        out["garment_inside_worst"] = worst
    print("[qa]", out)
    return out


def _wpt(rig, bone, tail=False):
    pb = rig.pose.bones[bone]
    return rig.matrix_world @ (pb.tail if tail else pb.head)


def _leg_and_follow(rig, events, front, shoot, lock_deg, fps):
    """knee lock, feet at the release and follow-through hold, for move_checks."""
    sc = _scene()
    val = {}
    run = best = 0
    for f in range(events["pickup"], events["landing"] + 1):
        sc.frame_set(f)
        locked = False
        for s in ("L", "R"):
            th, sh = "ORG-thigh." + s, "ORG-shin." + s
            if th not in rig.pose.bones or sh not in rig.pose.bones:
                continue
            a = _wpt(rig, th, True) - _wpt(rig, th)
            b = _wpt(rig, sh, True) - _wpt(rig, sh)
            if 180.0 - math.degrees(a.angle(b)) >= lock_deg:
                locked = True
        run = run + 1 if locked else 0
        best = max(best, run)
    val["knee_locked_s"] = round(best / fps, 3)
    sc.frame_set(events["release"])
    if "ORG-foot.L" in rig.pose.bones and "ORG-foot.R" in rig.pose.bones:
        d = _wpt(rig, "ORG-foot.L") - _wpt(rig, "ORG-foot.R")
        d.z = 0
        fw = Vector((front.x, front.y, 0)).normalized()
        val["feet_width_release_cm"] = round(d.length * 100, 1)
        val["feet_stagger_release_cm"] = round(abs(d.dot(fw)) * 100, 1)
    hold = None
    wrist = "ORG-hand." + shoot
    for f in range(events["release"], sc.frame_end + 1):
        sc.frame_set(f)
        if _wpt(rig, wrist).z < _wpt(rig, NAMES["head"]).z:
            hold = f - events["release"]
            break
    val["follow_hold_s"] = round((hold if hold is not None else sc.frame_end - events["release"]) / fps, 3)
    return val


def _sizes(bones, length, head, tail, scale=1.0):
    """height and wingspan from any bone collection (metarig edit bones or a generated rig's ORG bones)."""
    zs = [p.z for b in bones.values() for p in (head(b), tail(b))]
    out = dict(height_m=(max(zs) - min(zs)) * scale)
    reach = {}
    for s in ("L", "R"):
        hand = (tail(bones["f_middle.03." + s]) - head(bones["hand." + s])).length    # wrist to fingertip
        reach[s] = (length(bones["upper_arm." + s]) + length(bones["forearm." + s]) + hand) * scale
        out["arm_%s_m" % s] = round(reach[s], 3)
    shoulders = (head(bones["upper_arm.L"]) - head(bones["upper_arm.R"])).length * scale
    out["shoulder_width_m"] = round(shoulders, 3)
    out["wingspan_m"] = round(shoulders + reach["L"] + reach["R"], 3)
    for n in ("thigh", "shin", "upper_arm", "forearm"):
        out[n + "_m"] = round(length(bones[n + ".L"]) * scale, 3)
    out["height_m"] = round(out["height_m"], 3)
    # not a gate: a combine standing reach is taken with the shoulder shrugged up, about 15 cm above this
    out["reach_up_m"] = round(max(head(bones["upper_arm." + s]).z for s in ("L", "R")) * scale -
                              min(zs) * scale + max(reach.values()), 3)
    return out


def rig_proportions(rig):
    """Rest sizes of a generated Rigify rig in metres: height, wingspan (shoulder joints plus both arms to the
    middle fingertip), arm reach per side, and thigh, shin, upper arm and forearm lengths."""
    org = {b.name[4:]: b for b in rig.data.bones if b.name.startswith("ORG-")}
    return _sizes(org, lambda b: b.length, lambda b: b.head_local, lambda b: b.tail_local, rig.scale.z)


def fit_metarig(meta, height_m, wingspan_m):
    """Before rigify_generate: scale the metarig to his real height, then scale each arm (with its hand and
    fingers) about the shoulder joint so fingertip to fingertip matches his real wingspan. A rig scaled by height
    alone keeps default arms (and the body mesh must get the same arm length, e.g. MPFB's arm length modifiers)."""
    bpy.context.view_layer.objects.active = meta
    bpy.ops.object.mode_set(mode="EDIT")
    eb = meta.data.edit_bones
    cur = _sizes(eb, lambda b: b.length, lambda b: b.head, lambda b: b.tail)
    bpy.ops.object.mode_set(mode="OBJECT")
    meta.scale *= height_m / cur["height_m"]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = meta.data.edit_bones
    cur = _sizes(eb, lambda b: b.length, lambda b: b.head, lambda b: b.tail)
    k = (wingspan_m - cur["shoulder_width_m"]) / (cur["arm_L_m"] + cur["arm_R_m"])
    for s in ("L", "R"):
        root = eb["upper_arm." + s]
        pivot = root.head.copy()
        for b in [root] + list(root.children_recursive):
            b.head = pivot + (b.head - pivot) * k
            b.tail = pivot + (b.tail - pivot) * k
    bpy.ops.object.mode_set(mode="OBJECT")
    return k


def check_proportions(rig, measured, tol=0.02):
    """measured: {"height_m": .., "wingspan_m": .., optional "thigh_m", "shin_m", "upper_arm_m", "forearm_m"}
    from a real source (listed height, combine wingspan) or the median bone lengths of his 3D capture.
    Fails anything more than tol (2%) off. Returns {"values", "fail"}."""
    got = rig_proportions(rig)
    fail = []
    for k, v in measured.items():
        if k in got and abs(got[k] - v) > tol * v:
            fail.append("%s is %.3f m, he measures %.3f m" % (k, got[k], v))
    for line in fail:
        print("[proportions] FAIL", line)
    return dict(values=got, fail=fail)


def move_checks(rig, ball, events, ranges, head_offset=(0.0, 0.0, 0.0), root_bone="DEF-spine", guide="L",
                front=Vector((0, -1, 0)), off_gap=0.03, shoot="R", lock_deg=175.0):
    """Range checks from a table measured over MANY reps of the same move (qa_report compares with one rep).
    events: {"pickup", "set", "feet_off", "release", "landing"} in frames; "release" is the first frame the ball
        is FREE (the last touch is one frame earlier: a ball flies about 11 cm a frame at 60 fps).
    ranges: {name: (low, high)}; None on either side leaves it open. Only the names given are judged:
        set_up_cm, release_up_cm            ball centre above the head CENTRE at the set point and the release
        ball_right_min_cm                   least "to his right of the head" from the set point to the release
                                            (0 as the low end = the ball is never on the guide-hand side of the head)
        feet_off_to_release_s, air_s, pickup_to_release_s
        guide_off_lead_frames               how many frames before the release the guide palm leaves the ball
        run_up_m                            floor distance the hips travel before the pickup (a game move, not a
                                            standing shot)
        landing_drift_m                     floor distance from take-off to landing (use the measured rep's own
                                            drift as the range when he really drifts)
        set_forward_cm                      ball centre in front of the head centre at the set point (a ball
                                            set above the head instead of in front of the forehead shows here)
        knee_locked_s                       longest run, pickup to landing, with either knee within
                                            180 - lock_deg degrees of straight (a leg snapping straight because
                                            its foot target is out of reach shows here; a real jump only
                                            straightens for a frame or two at take-off)
        feet_width_release_cm               floor distance between the ankles at the release
        feet_stagger_release_cm             how far one ankle is ahead of the other along `front` at the release
        follow_hold_s                       seconds from the release until the shooting wrist drops below the
                                            base of the head (measure the real rep the same way: Wrist vs Head
                                            points in the .trc)
    head_offset: head bone to head centre (right, forward, up) in metres; the table is from the head centre.
    Returns {"values": {...}, "fail": [...]} and prints the FAIL lines."""
    sc = _scene()
    fps = sc.render.fps / sc.render.fps_base
    val = {}

    def rel(f):
        sc.frame_set(f)
        r, fw, up = ball_in_head_frame(rig, ball, front)
        return (r - head_offset[0]) * 100, (fw - head_offset[1]) * 100, (up - head_offset[2]) * 100

    val["set_up_cm"] = round(rel(events["set"])[2], 1)
    val["set_forward_cm"] = round(rel(events["set"])[1], 1)
    val.update(_leg_and_follow(rig, events, front, shoot, lock_deg, fps))
    val["release_up_cm"] = round(rel(events["release"])[2], 1)
    val["ball_right_min_cm"] = round(min(rel(f)[0] for f in range(events["set"], events["release"] + 1)), 1)
    val["feet_off_to_release_s"] = round((events["release"] - events["feet_off"]) / fps, 3)
    val["air_s"] = round((events["landing"] - events["feet_off"]) / fps, 3)
    val["pickup_to_release_s"] = round((events["release"] - events["pickup"]) / fps, 3)
    lead = None
    for f in range(events["set"], events["release"] + 1):
        sc.frame_set(f)
        c, n, _ = palm_frame(rig, guide)
        if abs((ball.matrix_world.translation - c).length - BALL_R) > off_gap:
            lead = events["release"] - f
            break
    val["guide_off_lead_frames"] = lead if lead is not None else 0
    pts = []
    for f in range(sc.frame_start, events["landing"] + 1):
        sc.frame_set(f)
        p = rig.matrix_world @ rig.pose.bones[root_bone].head
        pts.append(Vector((p.x, p.y, 0)))
    k0 = sc.frame_start
    val["run_up_m"] = round(sum((pts[i + 1] - pts[i]).length for i in range(events["pickup"] - k0)), 2)
    val["landing_drift_m"] = round((pts[events["landing"] - k0] - pts[events["feet_off"] - k0]).length, 2)
    fail = []
    for name, (lo, hi) in ranges.items():
        v = val.get(name)
        if v is None:
            fail.append("%s: not measured" % name)
        elif (lo is not None and v < lo) or (hi is not None and v > hi):
            fail.append("%s = %s is outside %s to %s" % (name, v, lo, hi))
    for line in fail:
        print("[move_checks] FAIL", line)
    return dict(values=val, fail=fail)


# ---- 1:1 joint angles against the real 3D capture (Pose2Sim .trc names) -------------------------------------------
POINT_BONES = dict(RHip="ORG-thigh.R", RKnee="ORG-shin.R", RAnkle="ORG-foot.R", LHip="ORG-thigh.L",
                   LKnee="ORG-shin.L", LAnkle="ORG-foot.L", RShoulder="ORG-upper_arm.R", RElbow="ORG-forearm.R",
                   RWrist="ORG-hand.R", LShoulder="ORG-upper_arm.L", LElbow="ORG-forearm.L", LWrist="ORG-hand.L",
                   Neck="ORG-spine.004", Head="ORG-spine.006")


def rig_points(rig):
    """The rig's joints at the current frame, named like Pose2Sim's points (Hip = midpoint of the hips)."""
    pts = {k: _wpt(rig, b) for k, b in POINT_BONES.items() if b in rig.pose.bones}
    if "RHip" in pts and "LHip" in pts:
        pts["Hip"] = (pts["RHip"] + pts["LHip"]) / 2
    return pts


def joint_angles(p):
    """Degrees from named 3D points: knees and elbows (180 = straight), hips and shoulders (trunk to thigh or upper
    arm), spine lean from vertical. Works the same on the rig and on his real capture."""
    def ang(a, b):
        return round(math.degrees(a.angle(b)), 1) if a.length and b.length else None
    out = {}
    trunk = p["Neck"] - p["Hip"] if "Neck" in p and "Hip" in p else None
    for s in "RL":
        h, k, a = p.get(s + "Hip"), p.get(s + "Knee"), p.get(s + "Ankle")
        sh, e, w = p.get(s + "Shoulder"), p.get(s + "Elbow"), p.get(s + "Wrist")
        if h and k and a:
            out[s + "_knee"] = ang(h - k, a - k)
            if trunk:
                out[s + "_hip"] = ang(trunk, k - h)
        if sh and e and w:
            out[s + "_elbow"] = ang(sh - e, w - e)
            if trunk:
                out[s + "_shoulder"] = ang(-trunk, e - sh)
    if trunk:
        out["spine_lean"] = ang(trunk, Vector((0, 0, 1)))
    return out


def pose_match(rig, real, anim_events, tol_deg=10.0):
    """real: {event: {point name: Vector}} from his 3D capture (Pose2Sim .trc in the same court frame) at each
    event of the move (pickup, dip, feet_off, set, release, landing, follow end...). anim_events: {event: frame}
    in the animation. Every joint angle must be within tol_deg of the real one at every event."""
    sc = _scene()
    fail, table = [], {}
    for ev, pts in real.items():
        if ev not in anim_events:
            fail.append("%s: no animation frame for this event" % ev)
            continue
        sc.frame_set(anim_events[ev])
        got, want = joint_angles(rig_points(rig)), joint_angles(pts)
        for j, v in want.items():
            g = got.get(j)
            table.setdefault(ev, {})[j] = (g, v)
            if v is not None and g is not None and abs(g - v) > tol_deg:
                fail.append("%s at %s: %.0f deg, real %.0f" % (j, ev, g, v))
    for line in fail:
        print("[pose_match] FAIL", line)
    return dict(table=table, fail=fail)


def phase_timing(real_events, anim_events, tol_frames=1):
    """Frames between each pair of consecutive events (same fps on both sides). Every phase, not only pickup to
    release, must match the real rep within tol_frames: dip, rise, flight, follow-through, landing."""
    order = sorted(real_events, key=real_events.get)
    fail, table = [], {}
    for a, b in zip(order, order[1:]):
        if a in anim_events and b in anim_events:
            r, g = real_events[b] - real_events[a], anim_events[b] - anim_events[a]
            table["%s->%s" % (a, b)] = (g, r)
            if abs(g - r) > tol_frames:
                fail.append("%s to %s takes %d frames, real %d" % (a, b, g, r))
        else:
            fail.append("%s or %s not marked in the animation" % (a, b))
    for line in fail:
        print("[phase_timing] FAIL", line)
    return dict(table=table, fail=fail)


# ---- 1:1 against ONE calibrated camera, for the moments no second angle shows ------------------------------------
def project_points(pts, P):
    """3D points (court metres) through a 3x4 camera matrix (triangulate_court's "P") -> {name: (u, v)} pixels."""
    out = {}
    for k, p in pts.items():
        x = [sum(P[r][c] * q for c, q in enumerate((p[0], p[1], p[2], 1.0))) for r in range(3)]
        out[k] = (x[0] / x[2], x[1] / x[2])
    return out


def picture_angles(px):
    """Degrees between limbs as they look in ONE picture, from named pixel points: knees and elbows (180 = straight
    in the picture), hips (trunk to thigh) and shoulders (trunk to upper arm) with the trunk taken from the middle of
    the hips to the neck, and trunk_lean (signed, plus = the neck is right of the hips in the picture). A point that
    is missing leaves its angles out, so mark only what the frame really shows."""
    def ang(a, b):
        la, lb = math.hypot(*a), math.hypot(*b)
        if not la or not lb:
            return None
        return round(math.degrees(math.acos(max(-1.0, min(1.0, (a[0] * b[0] + a[1] * b[1]) / (la * lb))))), 1)

    def d(a, b):
        return (px[a][0] - px[b][0], px[a][1] - px[b][1])
    out, trunk = {}, None
    if all(k in px for k in ("RHip", "LHip", "Neck")):
        hip = ((px["RHip"][0] + px["LHip"][0]) / 2, (px["RHip"][1] + px["LHip"][1]) / 2)
        trunk = (px["Neck"][0] - hip[0], px["Neck"][1] - hip[1])
        out["trunk_lean"] = round(math.degrees(math.atan2(trunk[0], -trunk[1])), 1)
    for s in "RL":
        if all(s + k in px for k in ("Hip", "Knee", "Ankle")):
            out[s + "_knee"] = ang(d(s + "Hip", s + "Knee"), d(s + "Ankle", s + "Knee"))
        if trunk and s + "Knee" in px:
            out[s + "_hip"] = ang(trunk, (px[s + "Knee"][0] - hip[0], px[s + "Knee"][1] - hip[1]))
        if all(s + k in px for k in ("Shoulder", "Elbow", "Wrist")):
            out[s + "_elbow"] = ang(d(s + "Shoulder", s + "Elbow"), d(s + "Wrist", s + "Elbow"))
        if trunk and all(s + k in px for k in ("Shoulder", "Elbow")):
            out[s + "_shoulder"] = ang((-trunk[0], -trunk[1]), d(s + "Elbow", s + "Shoulder"))
    return out


def pose_match_view(rig, real_px, anim_events, P, tol_deg=10.0):
    """pose_match for the events only ONE camera shows (no second angle about 90 degrees away, so no 3D capture):
    the rig's joints go through that camera's matrix and are compared with his joints marked in the same picture,
    as angles in the picture. real_px: {event: {point name: (u, v)}} in the pixels of the frame the camera was
    calibrated on (move marks from another frame of a panning camera there first). P: that camera's 3x4 matrix in
    the animation's world frame. A side-on camera proves knees, hips, lean and timing; it cannot prove how far a
    limb sits across the picture's depth, so say that when you report it."""
    sc = _scene()
    fail, table = [], {}
    for ev, marks in real_px.items():
        if ev not in anim_events:
            fail.append("%s: no animation frame for this event" % ev)
            continue
        sc.frame_set(anim_events[ev])
        mine = project_points(rig_points(rig), P)
        got = picture_angles({k: v for k, v in mine.items() if k in marks})
        want = picture_angles(marks)
        for j, v in want.items():
            g = got.get(j)
            table.setdefault(ev, {})[j] = (g, v)
            if v is None or g is None:
                continue
            diff = abs(g - v) if j != "trunk_lean" else abs((g - v + 180) % 360 - 180)
            if diff > tol_deg:
                fail.append("%s at %s in the picture: %.0f deg, real %.0f" % (j, ev, g, v))
    for line in fail:
        print("[pose_match_view] FAIL", line)
    return dict(table=table, fail=fail)
