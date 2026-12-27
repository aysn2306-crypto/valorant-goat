"""example_quiet.py: a quiet painted scene, 9 seconds, three shots, hardly any movement. The last lamp of an old street goes out.
python3 example_quiet.py -- t=2,5,8 w=960 s=24 out=DIR
What moves: the camera (slowly, never standing still), a flame, dust in its light, fog, one lantern that swings, windows that go dark."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from film import *  # noqa: F403

F = Film(length=9.0, cuts=dict(street=0, lantern=3.6, dark=6.2))
Q = random.Random(4)
OUT = 7.35  # the lamp dies


def flame(t):
    """1 = burns; it flickers, sinks, flares up once more and is gone"""
    k = 1 + 0.10 * wobble(t * 1.3, 2) + 0.05 * wobble(t * 4, 5)
    return max(0.0, k * keys(t, [(6.4, 1.0), (6.9, 0.45), (7.1, 0.85), (OUT, 0.0)]))


# ---------------------------------------------------------------- the street: crooked houses, all from boxes
stone = painted("stone", (0.050, 0.060, 0.085), (0.20, 0.20, 0.22), stroke=0.9, turn=0.5)
wall = painted("wall", (0.10, 0.085, 0.10), (0.34, 0.27, 0.23), stroke=0.55, turn=0.4)
wood = painted("wood", (0.028, 0.020, 0.022), (0.13, 0.075, 0.050), stroke=1.3, turn=0.5, stretch=(1, 1, 0.16))
roof = painted("roof", (0.030, 0.040, 0.075), (0.10, 0.12, 0.18), stroke=1.2, turn=0.6)
street = painted("street", (0.030, 0.036, 0.055), (0.13, 0.13, 0.15), stroke=1.1, turn=0.28, rough=0.62, wet=0.45, stretch=(1, 1, 1))
cloth = painted("cloth", (0.020, 0.018, 0.030), (0.085, 0.060, 0.080), stroke=1.6, turn=0.7, stretch=(1, 1, 0.3), edge=0.1)
iron = painted("iron", (0.020, 0.020, 0.026), (0.10, 0.085, 0.075), stroke=5, turn=0.5, rough=0.42, metal=0.7, edge=0.6)
for m in (stone, wall, wood, roof, street, cloth, iron):
    m.done(m.shader)

glass = Mat("window")
own = glass.sep(glass.uv("uv2"))
lit = glass.math("GREATER_THAN", own[1], glass.val("off", 0.0))  # each window has its own moment to go dark
spot = glass.noise(glass.obj(), 1.3, 3)
glass.done(glass.add(glass.pbr((0.02, 0.025, 0.05), 0.25), glass.emit(glass.ramp(spot, [(0.3, (1.0, 0.24, 0.04)), (0.7, (1.0, 0.55, 0.16))]), glass.mul(lit, glass.math("ADD", 0.5, own[0]), 2.4))))
aval(glass, "off", lambda t: lin(1.2, 7.0, t))

walls, beams, roofs, panes = Geo(), Geo(), Geo(), Geo()


def house(side, y, w, h, lean):
    """side -1 left, 1 right; the upper floor stands out over the street, everything is a little crooked"""
    x = side * (4.1 + Q.uniform(0, 0.5))
    d = 5.0
    cx = x + side * d / 2
    low = h * 0.42
    walls.box((d, w, low), (cx, y, low / 2), (0, lean * 0.3, 0))
    out_ = 0.55
    ux = cx - side * out_
    walls.box((d, w * 1.02, h - low), (ux, y, low + (h - low) / 2), (0, lean, Q.uniform(-0.02, 0.02)))
    front = ux - side * d / 2
    for z in (low, low + (h - low) * 0.5, h - 0.1):
        beams.box((0.22, w * 1.05, 0.26), (front - side * 0.03, y, z), (Q.uniform(-0.03, 0.03), 0, 0))
    for k in range(4):
        yy = y - w / 2 + w * k / 3
        beams.box((0.2, 0.24, h - low), (front - side * 0.03, yy, low + (h - low) / 2), (Q.uniform(-0.05, 0.05), lean, 0))
    for k in range(3):  # braces
        beams.box((0.16, 0.18, (h - low) * 0.42), (front - side * 0.02, y - w / 3 + w * k / 3, low + (h - low) * 0.27), (Q.choice((-0.6, 0.6)), 0, 0))
    for k in range(3):
        for z in (low + (h - low) * 0.27, low + (h - low) * 0.74):
            if Q.random() < 0.62:
                yy = y - w / 3 + w * k / 3
                panes.box((0.08, w * 0.17, (h - low) * 0.23), (front - side * 0.09, yy, z), tag=(Q.random(), Q.random()))
                for dz in (-1, 0, 1):
                    beams.box((0.14, w * 0.2, 0.08), (front - side * 0.12, yy, z + dz * (h - low) * 0.115))
                beams.box((0.14, 0.06, (h - low) * 0.23), (front - side * 0.12, yy, z))
    for s in (-1, 1):
        roofs.box((d * 1.25, w * 0.72, 0.22), (ux, y + s * w * 0.28, h + w * 0.23), (-s * 0.72, 0, 0))
    roofs.box((0.7, 0.7, 2.2), (ux + side * 0.6, y + w * 0.2, h + w * 0.55), (0.03, 0.05, 0))


for i in range(7):
    house(-1, 3 + i * 5.4, 5.2, Q.uniform(8, 11), Q.uniform(-0.02, 0.05))
    house(1, 1 + i * 5.6, 5.4, Q.uniform(8, 11.5), Q.uniform(-0.05, 0.02))
for y, side in ((4.4, -1), (12.5, 1), (17, -1)):  # doors, steps, barrels: something at eye height
    beams.box((0.3, 1.5, 2.7), (side * 4.15, y, 1.35))
    for k in range(4):
        beams.box((0.12, 0.30, 2.3), (side * 3.97, y - 0.5 + 0.33 * k, 1.2), (Q.uniform(-0.01, 0.01), 0, 0))
    walls.box((0.9, 1.9, 0.3), (side * 3.75, y, 0.12))
for x, y, s in ((3.3, 2.2, 1.0), (2.75, 3.1, 0.8), (-3.2, 8.4, 1.0), (-3.35, 9.5, 1.15)):
    beams.tube([(x, y, 1.15 * s * k / 12) for k in range(13)], [s * (0.36 + 0.10 * math.sin(math.pi * k / 12)) for k in range(13)], 20)
    beams.tube([(x, y, 1.05 * s), (x, y, 1.09 * s)], 0.33 * s, 20)
walls.make("Walls", wall)
beams.make("Beams", wood)
roofs.make("Roofs", roof)
panes.make("Windows", glass)
tower = Geo()  # far away in the haze: a shape with a pointed roof, or it reads as a mistake in the sky
tower.box((3.0, 3.0, 15), (0.6, 47, 7.5), (0, 0.015, 0.2))
spire = Geo()
spire.tube([(0.7, 47, 15), (0.72, 47, 15.3), (0.75, 47, 17), (0.85, 47, 22.5)], [2.5, 2.4, 1.35, 0.05], 4)
tower.make("Tower", stone)
spire.make("Spire", roof)
# paving: a field of flat stones, each at its own height
pave = Geo()
for j in range(70):
    for i in range(16):
        s = 0.55
        if j > 34 and i % 2:
            continue
        pave.box((s * 0.94, s * 0.94, 0.3), ((i - 7.5) * s + (j % 2) * s / 2, -9 + j * s, -0.15 + Q.uniform(-0.03, 0.03)), (Q.uniform(-0.03, 0.03), Q.uniform(-0.03, 0.03), Q.uniform(-0.05, 0.05)))
pave.make("Paving", street)
ground = mesh("Ground", [(-60, -30, -0.12), (60, -30, -0.12), (60, 90, -0.12), (-60, 90, -0.12)], [(0, 1, 2, 3)], street)

# ---------------------------------------------------------------- the figure: a cloak, seen from behind. No face, no hands to act with
body = Geo()
PY = 6.0
SHAPE = [(0.0, 0.66), (0.5, 0.60), (1.2, 0.49), (1.75, 0.45), (2.02, 0.43), (2.16, 0.38), (2.27, 0.29), (2.36, 0.245), (2.46, 0.25), (2.60, 0.275), (2.74, 0.27), (2.88, 0.225), (2.99, 0.14), (3.06, 0.02)]
rings = [(z, keys(z, SHAPE, lin)) for z in [3.06 * i / 90 for i in range(91)]]
rings = [(z, sum(rings[min(90, max(0, i + d))][1] for d in range(-3, 4)) / 7 if i < 88 else r) for i, (z, r) in enumerate(rings)]
vs, fs = [], []
SEG = 96
for z, r in rings:
    for k in range(SEG):
        a = 2 * math.pi * k / SEG
        loose = max(0, 1 - z / 2.25)
        fold = 1 + (0.12 * math.sin(a * 7 + z * 0.8 + math.sin(a * 2)) + 0.05 * math.sin(a * 17 - z)) * loose + 0.012 * math.sin(a * 5 + z * 9)
        vs.append((r * fold * math.cos(a) * 1.08, PY + r * fold * math.sin(a) * 0.86 + 0.10 * (z / 3) ** 2, z))
for i in range(len(rings) - 1):
    fs += [(i * SEG + k, i * SEG + (k + 1) % SEG, (i + 1) * SEG + (k + 1) % SEG, (i + 1) * SEG + k) for k in range(SEG)]
body.add(vs, fs)
arm = [V((0.30, PY + 0.02, 2.02)).lerp(V((0.60, PY - 0.08, 1.70)), u).lerp(V((0.60, PY - 0.08, 1.70)).lerp(V((0.96, PY + 0.03, 1.66)), u), u) for u in [i / 23 for i in range(24)]]
body.tube(arm, [0.19 - 0.075 * i / 23 + 0.012 * math.sin(i * 1.3) for i in range(24)], 28)
man = body.make("Figure", cloth, soft=True)
arot(man, lambda t: (0.004 * wobble(t * 0.18, 8), 0.004 * wobble(t * 0.15, 9), 0))

# ---------------------------------------------------------------- the lantern: hangs from the hand and swings a little
HOOK = V((0.95, PY + 0.03, 1.62))
hang = empty("Swing")
hang.location = HOOK


def swing(t):
    return (0.05 * math.sin(t * 2.3), 0.07 * math.sin(t * 1.9 + 1), 0.55 + 0.15 * math.sin(t * 0.6))


arot(hang, swing)
g = Geo()
g.tube([(0.10 * math.cos(a), 0, -0.10 + 0.10 * math.sin(a)) for a in [i * math.pi / 8 for i in range(17)]], 0.012, 8)
g.box((0.30, 0.30, 0.035), (0, 0, -0.27))
g.box((0.20, 0.20, 0.05), (0, 0, -0.23))
g.box((0.10, 0.10, 0.05), (0, 0, -0.19))
g.box((0.30, 0.30, 0.045), (0, 0, -0.71))
g.box((0.24, 0.24, 0.03), (0, 0, -0.68))
for sx in (-1, 1):
    for sy in (-1, 1):
        g.box((0.026, 0.026, 0.44), (sx * 0.125, sy * 0.125, -0.48))
g.box((0.05, 0.05, 0.06), (0, 0, -0.64))
lan = g.make("Lantern", iron)
lan.parent = hang

fire = Mat("flame")
q = fire.sep(fire.uv())
x = fire.math("ABSOLUTE", fire.math("SUBTRACT", q[0], 0.5))
nz = fire.noise(fire.comb(fire.mul(q[0], 2.2), fire.math("SUBTRACT", fire.mul(q[1], 1.6), fire.val("rise"))), 1.6, 3)
side = fire.mul(fire.math("POWER", q[1], 0.55), fire.math("SUBTRACT", 1.0, q[1]), 0.62)
inner = fire.math("SUBTRACT", side, fire.math("ADD", x, fire.mul(fire.math("SUBTRACT", nz, 0.5), q[1], 0.30)))
heat = fire.n("MapRange", {0: inner, 1: 0.0, 2: 0.13, 3: 0.0, 4: 1.0}).outputs[0]
fire.done(fire.add(fire.clear(), fire.emit(fire.ramp(heat, [(0.0, (1.0, 0.10, 0.01)), (0.45, (1.0, 0.36, 0.05)), (1.0, (1.0, 0.80, 0.42))]), fire.mul(heat, 14.0, fire.val("on")))))
aval(fire, "on", flame)
aval(fire, "rise", lambda t: t * 1.7)
MID = V((0, 0, -0.49))


def lamp_at(t):
    return HOOK + Euler(swing(t)).to_matrix() @ MID


def cam(t):
    k, u = F.shot(t), F.into(t)
    n = V((wobble(t * 0.16, 1), wobble(t * 0.13, 2), wobble(t * 0.14, 3))) * 0.02
    if k == "street":
        return V((-0.75, -7.2, 1.25)).lerp(V((-0.55, -4.6, 1.45)), u) + n, V((0.45, 12, 4.2)).lerp(V((0.5, 12, 3.7)), u), 27, 0
    if k == "lantern":
        return V((2.25, PY - 1.75, 1.02)).lerp(V((2.05, PY - 1.50, 1.08)), u) + n * 0.25, V((0.72, PY + 0.1, 1.28)), 42, 0
    return V((0.75, PY - 4.6, 1.75)).lerp(V((0.65, PY - 4.0, 1.9)), u) + n, V((-0.1, 16, 5.2)), 30, 0


def focus(t):
    k, c = F.shot(t), V(cam(t)[0])
    if k == "lantern":
        return (c - lamp_at(t)).length, 0.32
    if k == "street":
        return (c - V((0, PY, 2))).length, 0.03
    return (c - V((0, PY, 2.4))).length, 0.08


camera(cam, focus)
fl = mesh("Flame", [(-0.075, 0, -0.62), (0.075, 0, -0.62), (0.075, 0, -0.34), (-0.075, 0, -0.34)], [(0, 1, 2, 3)], fire, [(0, 0), (1, 0), (1, 1), (0, 1)])
fl.visible_shadow = fl.visible_diffuse = False
fl.parent = hang
arot(fl, lambda t: (0, 0, math.atan2(cam(t)[0][1] - HOOK.y, cam(t)[0][0] - HOOK.x) + math.pi / 2 - swing(t)[2]))

# ---------------------------------------------------------------- light: the lantern is the only warm thing, the rest is moon
glow = lamp("POINT", "LanternLight", (1.0, 0.50, 0.17), lambda t: 150 * flame(t), 0.05)
aloc(glow, lamp_at)
lamp("SUN", "Moon", (0.36, 0.50, 1.0), lambda t: 0.62 + 0.35 * smooth(OUT - 0.2, OUT + 0.7, t), 0.03, (0, 0, 0), (0.62, -0.95, -0.95))
lamp("AREA", "EndOfStreet", (0.28, 0.46, 1.0), 5200, 9, (1, 40, 15), (0, 4, 0))
lamp("AREA", "Edge", (0.42, 0.58, 1.0), lambda t: 700 * (F.shot(t) != "lantern"), 1.6, (-0.4, PY + 6.0, 6.4), (0, PY, 2.2))
F.scene.world.use_nodes = True
F.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.017, 0.040, 1)
sky(F, lambda t: 1.0, dark=(0.006, 0.011, 0.028), clouds=((0.015, 0.03, 0.09), (0.03, 0.06, 0.14), (0.08, 0.07, 0.13)))
fog((0, 24, 4), (15, 7), (0.10, 0.17, 0.40), 0.42, cam, seed=1)
fog((0, 38, 7), (24, 13), (0.10, 0.18, 0.46), 0.65, cam, seed=2)
fog((0, 11, 0.8), (8, 2.6), (0.12, 0.16, 0.34), 0.20, cam, seed=3)
fog(lambda t: lamp_at(t) + V((0, 0.5, 0)), (1.9, 1.9), (1.0, 0.36, 0.09), 0.16, cam, flame, seed=4)

# dust in the light of the lantern: small, slow, few
motes = Mat("dust")
motes.done(motes.emit((1.0, 0.62, 0.30), motes.mul(motes.val("on"), 1.6)))
aval(motes, "on", flame)
for i in range(46):
    r, a0, z0, s = 0.35 + 1.5 * Q.random() ** 0.7, Q.uniform(0, 6.28), Q.uniform(-1.0, 1.1), Q.uniform(0.004, 0.009)
    d = Geo()
    d.ball((0, 0, 0), s, seg=6, rings=4)
    o = d.make("Dust", motes)
    o.visible_shadow = o.visible_diffuse = False
    aloc(o, lambda t, r=r, a0=a0, z0=z0, i=i: HOOK + V((r * math.cos(a0 + 0.05 * t), r * math.sin(a0 + 0.05 * t), z0 - 0.4 + 0.05 * t)) + 0.05 * V((wobble(t * 0.1, i), wobble(t * 0.1, i + 50), wobble(t * 0.1, i + 90))))
    show(o, lambda t: flame(t) > 0.02 and F.shot(t) != "street")

if __name__ == "__main__":
    F.render()
