"""example_blackhole.py: loud and full of effects, 8 seconds, four shots. A star stands in an old stone arch, its core dies, a black hole opens,
the stones around it fall in, the light turns white, and it is evening again.
python3 example_blackhole.py -- t=1,3,5,7 w=960 s=16 n=640 out=DIR cdir=CARDS
The rules it shows: light comes from the effect, dark comes BEFORE the hit, everything falls inward, a small figure gives the size."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blackhole import HoleCard
from film import *  # noqa: F403

F = Film(length=8.0, cuts=dict(wide=0, star=1.7, hole=3.3, back=6.6))
Q = random.Random(3)
STAR, DIE, OPEN, TURN, HOME = 0.7, 3.12, 3.3, 5.5, 6.75
MID = V((0, 0, 7.2))  # the middle of the arch


def day(t):
    return keys(t, [(0.3, 1.0), (1.5, 0.30), (2.6, 0.10), (3.2, 0.0)]) if t < HOME else smooth(HOME, HOME + 0.10, t)


def size(t):
    """the hole's own radius"""
    if t < OPEN or t > HOME:
        return 0.0
    return (0.62 * back(OPEN, OPEN + 0.55, t, 2.0) + 0.38 * ez(OPEN + 0.5, 4.8, t)) * (1 - 0.75 * inn(TURN - 0.45, TURN - 0.02, t, 2) * (t < TURN)) * (1 - inn(6.0, HOME, t, 2.2))  # it shrinks and goes dark first, then turns


def look(t):
    w = smooth(TURN - 0.02, TURN, t)
    return dict(flare=1.3 * hit(t, OPEN, 2.6) + 1.2 * hit(t, TURN, 2.5) + 0.8 * smooth(5.0, TURN, t) * (1 - w), white=float(t >= TURN), rout=6.5)


def cam(t):
    k, u = F.shot(t), F.into(t)
    shake = 0.22 * hit(t, OPEN, 4) + 0.16 * hit(t, TURN, 4) + 0.25 * hit(t, HOME, 5)
    n = V((wobble(t * 2, 1), wobble(t * 2, 2), wobble(t * 2, 3))) * shake + V((wobble(t * 0.2, 4), wobble(t * 0.2, 5), wobble(t * 0.2, 6))) * 0.05
    if k == "wide":
        return V((-6.2, -30, 1.7)).lerp(V((-5.4, -26.5, 1.9)), ez(-0.3, 2.0, t)) + n, V((0.3, 0, 5.4)), 30, 0
    if k == "star":
        return V((3.6, -11.5, 4.3)).lerp(V((2.6, -9.2, 5.0)), u) + n, MID + V((0, 0, -0.2)), 34, mix(-3, 1, u)
    if k == "hole":
        return V((-7.0, -25.5, 3.4)).lerp(V((-2.2, -21.0, 5.6)), smooth(0, 1, u)) + n, V((0, 0, 6.6)), mix(27, 30, u), mix(3, -2, u)
    return V((-5.6, -27.5, 1.8)).lerp(V((-6.0, -29, 1.8)), u) + n, V((0.3, 0, 5.4)), 30, 0


# ---------------------------------------------------------------- the place
stone = painted("stone", (0.10, 0.085, 0.085), (0.42, 0.33, 0.27), stroke=0.8, turn=0.45)
stone.done(stone.shader)
earth = painted("earth", (0.07, 0.055, 0.055), (0.24, 0.17, 0.13), stroke=0.45, turn=0.22, stretch=(1, 1, 1), edge=0)
earth.done(earth.shader)
cloth = painted("cloth", (0.05, 0.012, 0.012), (0.34, 0.05, 0.03), stroke=2.4, turn=0.5, edge=0.1)
cloth.done(cloth.shader)
rocky = Mat("rock")
h = rocky.noise(rocky.obj(), 1.8, 9, 0.66)
rocky.done(rocky.pbr(rocky.ramp(h, [(0.3, (0.05, 0.04, 0.04)), (0.7, (0.30, 0.23, 0.19))]), 0.9, Normal=rocky.bump(h, 0.9, 0.25)))

N = 90
vs = [((i / N - 0.5) * 150, (j / N - 0.28) * 150, 0.0) for j in range(N + 1) for i in range(N + 1)]
vs = [(x, y, (0.55 * math.sin(x * 0.11 + 1) * math.cos(y * 0.09) + 0.2 * math.sin(x * 0.4) * math.sin(y * 0.33)) * smooth(6, 26, math.hypot(x, y)) + 9 * smooth(45, 100, math.hypot(x, y)) * (0.6 + 0.4 * math.sin(x * 0.07 + y * 0.05))) for x, y, _ in vs]
mesh("Ground", vs, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)], earth, soft=True)

for k in range(17):  # the arch: 17 blocks on a round line, none quite straight
    a = math.pi * (k + 0.5) / 17
    b = Geo()
    b.box((1.55, 1.7, 1.02), (0, 0, 0))
    o = b.make("Arch", stone)
    o.location = (5.0 * math.cos(a) * 1.0, Q.uniform(-0.06, 0.06), 6.2 + 5.0 * math.sin(a))
    o.rotation_euler = (Q.uniform(-0.03, 0.03), -a + Q.uniform(-0.03, 0.03), Q.uniform(-0.05, 0.05))
for s in (-1, 1):
    for k in range(6):
        b = Geo()
        b.box((Q.uniform(1.5, 1.8), Q.uniform(1.6, 1.9), 1.0), (0, 0, 0))
        o = b.make("Pillar", stone)
        o.location, o.rotation_euler = (s * 5.0, 0, 0.5 + k * 1.02), (Q.uniform(-0.02, 0.02), Q.uniform(-0.02, 0.02), Q.uniform(-0.09, 0.09))

man = Geo()  # somebody who watches: 1.8 high, so the arch is six times as tall
SHAPE = [(0.0, 0.36), (0.7, 0.29), (1.15, 0.25), (1.32, 0.20), (1.40, 0.13), (1.48, 0.15), (1.62, 0.165), (1.74, 0.11), (1.80, 0.01)]
man.tube([(-1.7, -9.0, 1.8 * i / 40) for i in range(41)], [keys(1.8 * i / 40, SHAPE, lin) for i in range(41)], 28)
man.make("Figure", cloth, soft=True)


# ---------------------------------------------------------------- stones: they lift, circle, fall in. The white light gives them back
def flight(home, late, turns):
    t0 = OPEN + 0.10 + late

    def at(t):
        if t >= HOME:
            return home
        u = inn(t0, t0 + 1.9, t, 2.0)
        q = home - MID
        a, r = math.atan2(q.y, q.x) + turns * u * 5.0, math.hypot(q.x, q.y) * (1 - u) + 0.3 * u
        lift = 2.2 * math.sin(math.pi * u) * (1 - u)
        return MID + V((r * math.cos(a), r * math.sin(a) * (1 - 0.3 * u), q.z * (1 - u) ** 1.3 + lift))

    def big(t):
        return 1.0 if t >= HOME else 1 - inn(t0 + 0.9, t0 + 1.9, t, 1.6)

    return at, big, lambda t: 0.0 if t >= HOME else inn(t0, t0 + 1.9, t, 1.4)


for i in range(46):
    r, a = Q.uniform(3.5, 17), Q.uniform(0, 6.283)
    if abs(r * math.cos(a) + 1.7) < 1.4 and r * math.sin(a) < 0:
        r += 5  # nothing stands on the figure or in front of the lens
    s = Q.uniform(0.15, 0.8) * (1.4 if r > 9 else 0.8)
    o = rock("Rock", rocky, s, 100 + i, detail=4)
    at, big, spin = flight(V((r * math.cos(a), r * math.sin(a), s * 0.3)), 0.028 * r + 0.25 * Q.random(), Q.uniform(0.8, 1.2))
    w = V((Q.uniform(-4, 4), Q.uniform(-4, 4), Q.uniform(-4, 4)))
    aloc(o, at)
    ascale(o, lambda t, b=big: max(1e-3, b(t)))
    arot(o, lambda t, w=w, sp=spin: tuple(w * sp(t)))
    show(o, lambda t, b=big: b(t) > 0.02)

# ---------------------------------------------------------------- the star, its lines of light, the hole
camera(cam)


def star(t):
    return (0.30 * out(STAR, 2.2, t) + 0.10 * smooth(2.4, DIE, t)) * (1 + 0.05 * wobble(t * 3)) * (1 - inn(DIE - 0.12, DIE + 0.04, t, 2)) if t < DIE + 0.04 else 0.0


core = Mat("star")
core.done(core.emit(core.blend(core.noise(core.n("Mapping", {"Vector": core.obj(), "Scale": (3, 3, 3)}).outputs[0], 2.0, 4), (1.0, 0.45, 0.12), (1.0, 0.86, 0.62)), 26.0))
g = Geo()
g.ball((0, 0, 0), 1, seg=48, rings=32)
o = g.make("Star", core, soft=True)
o.location, o.visible_shadow = MID, False
ascale(o, lambda t: max(1e-3, star(t)))
arot(o, lambda t: (0.3, 0.2, t * 2))
show(o, lambda t: star(t) > 0.004)
sl = lamp("POINT", "StarLight", (1.0, 0.62, 0.30), lambda t: 42000 * star(t) ** 2 * (1 + 0.6 * smooth(2.4, DIE, t)), 0.3)
sl.location = MID
paths = []
for i in range(34):  # curved ways in, wound a little
    a0, el, turn, r0 = Q.uniform(0, 6.283), Q.uniform(-0.5, 0.5), Q.uniform(0.35, 0.8), Q.uniform(3.4, 7)
    p = []
    for k in range(41):
        u = k / 40
        r, a = mix(r0, 0.25, u**0.75), a0 + turn * 6.283 * u**1.7
        p.append(MID + V((r * math.cos(a), r * math.sin(a) * 0.8, r * el * (1 - u))))
    paths.append(p)
light_lines("RunsIn", paths, 0.020, (1.0, 0.36, 0.07), 7.0, lambda t: smooth(0.5, 1.5, t) * (t < DIE), lambda t: 0.45 * t + 0.35 * max(0, t - 2.2) ** 2)

HoleCard(F, cam, lambda t: MID, size, look)
lamp("SUN", "Evening", (1.0, 0.62, 0.36), lambda t: 3.4 * day(t), 0.03, (0, 0, 0), (0.8, 0.75, -0.36))
lamp("AREA", "Sky", (0.55, 0.62, 1.0), lambda t: 9000 * day(t) + 300, 30, (0, -20, 40), (0, 0, 0))
lamp("AREA", "Edge", (0.40, 0.52, 1.0), lambda t: 900 * (1 - day(t)), 6, (14, 16, 12), (0, 0, 5))
F.scene.world.use_nodes = True
bg = F.scene.world.node_tree
bg.nodes["Background"].inputs[0].default_value = (0.34, 0.17, 0.13, 1)
anim(bg, 'nodes["Background"].inputs[1].default_value', lambda t: max(0.004, day(t)))
sky(F, lambda t: 1 - smooth(0.05, 0.75, day(t)))
fog((0, 45, 5), (60, 16), (0.9, 0.36, 0.16), 0.10, cam, lambda t: 0.4 + day(t), seed=1)
fog((-20, 28, 2), (30, 7), (0.6, 0.22, 0.14), 0.10, cam, lambda t: 0.4 + day(t), seed=2)


def plate():
    """for the impact pictures: only arch, stones and figure, white with a black edge"""
    m = Mat("plate")
    m.done(m.emit((1, 1, 1), m.math("LESS_THAN", m.n("LayerWeight", {0: 0.5}).outputs["Facing"], 0.62)))
    for o in F.scene.objects:
        if o.type == "MESH" and o.name.split(".")[0] in ("Arch", "Pillar", "Rock", "Figure"):
            o.data.materials.clear()
            o.data.materials.append(m.m)
        elif o.type in ("MESH", "LIGHT"):
            o.animation_data_clear()
            o.hide_render = True
    anim(bg, 'nodes["Background"].inputs[1].default_value', lambda t: 0.0)


F.solo["plate"] = plate

if __name__ == "__main__":
    F.render()
