"""The real Rift in 3D with fog of war: a still from above where only what the wards see is lit.

  python rift3d.py spec.json out.png --scale .5 --samples 16      a look (about 40 s on 4 cores)
  python rift3d.py spec.json out.png                              1920 x 1080, 40 samples (about 2 minutes)

spec.json: {"year": "2014", "view": {"centre": [7650, 3720], "pitch": 60, "dist": 112},
            "sources": [{"kind": "pink", "at": [8180, 4480]}, {"kind": "ward", "at": [6110, 4480]}],
            "points": {"camp": [7950, 2450]}}
Walls, brush, river and ground height come from the game's own map file (ward_sight.py setup), so the shape is the map's. Trees and
rocks are only dressing on the walls. out.json holds the picture position of every source and point, for titles and labels on top.
Lit = inside the sight radius with no wall or brush in the way, the same rule as ward_sight.py, on a 10 unit grid with walls rounded, then
blurred by 60 units, because the game's own edge is soft too (VISION.md, "How exact is it").
Text goes on afterwards, in the video's own fonts. Needs: pip install bpy numpy scipy pillow (bpy 5.3.1 with Python 3.13 worked).
"""

import argparse
import json
import math
import warnings

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view as wc
from mathutils import Vector
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, map_coordinates
from ward_sight import DATA, MAPS, RADIUS, SOFT, Rift

warnings.filterwarnings("ignore", category=DeprecationWarning)
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("spec")
ap.add_argument("out")
ap.add_argument("--scale", type=float, default=1)
ap.add_argument("--samples", type=int, default=40)
o_ = ap.parse_args()
SPEC = json.load(open(o_.spec))
out, sc, sp = o_.out, o_.scale, o_.samples
if not out.startswith("/"):
    import os

    out = os.path.abspath(out)
YEAR = SPEC.get("year", "2014")
VIEW = SPEC["view"]
SRC = [(s["kind"], *s["at"], s.get("radius", RADIUS[YEAR].get(s["kind"], 1100))) for s in SPEC["sources"]]

# ---- fine grids: 10 unit cells, walls rounded from the 50 unit file
r = Rift(YEAR)
raw = (DATA / f"{MAPS[YEAR]}.aimesh_ngrid").read_bytes()
h = np.frombuffer(raw, np.uint8, 56 * r.nx * r.nz, 39).reshape(r.nz, r.nx, 56)[..., 0:4].copy().view("<f4")[..., 0]
cx, cz = VIEW["centre"]
wide = VIEW["dist"] * 36
X0, X1, Z0, Z1, S = (int(round(v / 10) * 10) for v in (cx - wide, cx + wide, cz - wide * 0.95, cz + wide * 1.05, 10))
xs = np.arange(X0 + S / 2, X1, S)
zs = np.arange(Z0 + S / 2, Z1, S)
G = np.meshgrid(zs, xs, indexing="ij")
ij = [((G[0] - r.z0) / 50 - 0.5), ((G[1] - r.x0) / 50 - 0.5)]
f = lambda a, s=1.6, m="nearest": gaussian_filter(map_coordinates(a.astype(float), ij, order=1, mode=m), s)
wall = f(r.wall, 3) > 0.5
brush = np.zeros(wall.shape, int)
for b in np.unique(r.brush)[1:]:
    q = f(r.brush == b, 3) > 0.45
    brush[q & ~wall] = b
build = f((r.flags & 0x40) > 0) > 0.5
hh = h.copy()
hh[~r.walk] = np.nan
i = edt(~r.walk, return_distances=False, return_indices=True)
hh = h[i[0], i[1]]
H = gaussian_filter(map_coordinates(hh.astype(float), ij, order=1, mode="nearest"), 4)


def sight(x, z, R=1100):
    """polar walk outwards from the ward on the 10 unit grid"""
    c0 = int((x - X0) / S), int((z - Z0) / S)
    home = brush[c0[1], c0[0]]
    a = np.linspace(0, 2 * np.pi, 2880, endpoint=False)
    d = np.arange(0, R + 1, 5.0)
    c = ((x + np.cos(a)[:, None] * d - X0) / S).astype(int).clip(0, wall.shape[1] - 1)
    q = ((z + np.sin(a)[:, None] * d - Z0) / S).astype(int).clip(0, wall.shape[0] - 1)
    b = wall[q, c] | ((brush[q, c] > 0) & (brush[q, c] != home))
    b[:, 0:4] = False
    reach = np.where(b.any(1), d[b.argmax(1)], R)
    dx, dz = G[1] - x, G[0] - z
    D = np.hypot(dx, dz)
    A = (np.arctan2(dz, dx) % (2 * np.pi)) / (2 * np.pi) * 2880
    return D <= reach[A.astype(int) % 2880]


V = np.stack([sight(x, z, R) for _, x, z, R in SRC])
U = 0.01
rng = np.random.default_rng(4)
ny, nx = wall.shape
use = V
bpy.ops.wm.read_factory_settings(use_empty=True)
sce = bpy.context.scene
din = edt(wall) * S
noise = gaussian_filter(rng.normal(size=wall.shape), 7)
noise /= noise.std()
n2 = gaussian_filter(rng.normal(size=wall.shape), 2.5)
n2 /= n2.std()
W3 = np.clip(din / 70, 0, 1) ** 0.55 * (135 + 22 * noise + 7 * n2) * (din > 0)
Hg = H + W3 + n2 * 1.2


# ---- pictures the materials read by place on the map
def img(name, a):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    q = np.ones(a.shape[:2] + (4,), np.float32)
    q[..., :3] = a if a.ndim == 3 else a[..., None]
    im.pixels.foreach_set(q.ravel())
    im.pack()
    return im


lit = use.any(0)
d_lit = edt(~lit) * S
# the game's edge is soft: half bright at the radius, dark about 100 units further ("edge": 0 in the spec gives the sharp one)
EDGE = SPEC.get("edge", SOFT) / S
if EDGE:
    ground = gaussian_filter((lit & ~wall).astype(float), EDGE) / np.maximum(gaussian_filter((~wall).astype(float), EDGE), 0.01)
else:
    ground = lit.astype(float)
vis = np.where(wall, np.clip(1 - (d_lit - 25) / 75, 0, 1), ground)
vis = gaussian_filter(vis, 1.6)
river = gaussian_filter((H < -20).astype(float), 3)
col = np.zeros(wall.shape + (3,))
grass = np.array([0.085, 0.15, 0.04])
dirt = np.array([0.165, 0.125, 0.065])
rock = np.array([0.17, 0.165, 0.15])
bed = np.array([0.05, 0.10, 0.10])
moss = np.array([0.06, 0.10, 0.035])
dw = edt(~wall) * S
n3 = gaussian_filter(rng.normal(size=wall.shape), 1)
n3 /= n3.std()
m = np.clip(0.42 + 0.22 * noise + 0.16 * n2 + np.clip((dw - 130) / 260, -0.4, 0.45), 0, 1)[..., None]
col = grass * (1 - m) + dirt * m
col = col * (1 + 0.09 * n2[..., None] + 0.10 * n3[..., None])
rv = np.clip(river, 0, 1)[..., None]
col = col * (1 - rv) + bed * rv
t = np.clip((din - 45) / 50, 0, 1)[..., None]
col = np.where(wall[..., None], rock * (1 - t) * (1 + 0.15 * n2[..., None]) + moss * t, col)
col = np.where(((brush > 0) & ~wall)[..., None], [0.07, 0.15, 0.03], col)
Icol = img("col", np.clip(col, 0.005, 1))
Ivis = img("vis", vis)


def mat(name, base=None, tex=False, rough=0.9, emit=None, alpha=None):
    M = bpy.data.materials.new(name)
    M.use_nodes = True
    N = M.node_tree.nodes
    L = M.node_tree.links
    N.clear()
    o = N.new("ShaderNodeOutputMaterial")
    b = N.new("ShaderNodeBsdfPrincipled")
    L.new(b.outputs[0], o.inputs[0])
    b.inputs["Roughness"].default_value = rough
    geo = N.new("ShaderNodeNewGeometry")
    mp = N.new("ShaderNodeMapping")
    mp.vector_type = "POINT"
    mp.inputs["Location"].default_value = (-X0 / (X1 - X0), -Z0 / (Z1 - Z0), 0)
    mp.inputs["Scale"].default_value = (1 / ((X1 - X0) * U), 1 / ((Z1 - Z0) * U), 1)
    L.new(geo.outputs["Position"], mp.inputs[0])
    v = N.new("ShaderNodeTexImage")
    v.image = Ivis
    v.extension = "EXTEND"
    L.new(mp.outputs[0], v.inputs[0])
    if tex:
        c = N.new("ShaderNodeTexImage")
        c.image = Icol
        c.extension = "EXTEND"
        L.new(mp.outputs[0], c.inputs[0])
        csock = c.outputs[0]
    else:
        rgb = N.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = (*base, 1)
        oi = N.new("ShaderNodeObjectInfo")
        hs = N.new("ShaderNodeHueSaturation")
        L.new(rgb.outputs[0], hs.inputs["Color"])
        mr = N.new("ShaderNodeMapRange")
        mr.inputs[3].default_value = 0.7
        mr.inputs[4].default_value = 1.35
        L.new(oi.outputs["Random"], mr.inputs[0])
        L.new(mr.outputs[0], hs.inputs["Value"])
        csock = hs.outputs[0]
    # fog of war: seen = full colour, not seen = nearly grey slate and dark
    bw = N.new("ShaderNodeRGBToBW")
    L.new(csock, bw.inputs[0])
    fog = N.new("ShaderNodeMix")
    fog.data_type = "RGBA"
    fog.blend_type = "MULTIPLY"
    fog.inputs[0].default_value = 1
    L.new(bw.outputs[0], fog.inputs[6])
    fog.inputs[7].default_value = (0.34, 0.405, 0.46, 1)
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    L.new(v.outputs[0], mx.inputs[0])
    L.new(fog.outputs[2], mx.inputs[6])
    br = N.new("ShaderNodeMix")
    br.data_type = "RGBA"
    br.blend_type = "MULTIPLY"
    br.inputs[0].default_value = 1
    br.clamp_result = False
    br.inputs[7].default_value = (1.55, 1.6, 1.4, 1)
    L.new(csock, br.inputs[6])
    L.new(br.outputs[2], mx.inputs[7])
    L.new(mx.outputs[2], b.inputs["Base Color"])
    return M


def glow(name, c, s):
    M = bpy.data.materials.new(name)
    M.use_nodes = True
    b = M.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Emission Color"].default_value = (*c, 1)
    b.inputs["Emission Strength"].default_value = s
    return M


def mesh(name, v, f, M, smooth=False, link=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(M)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    if link:
        sce.collection.objects.link(o)
    return o


# ---- ground
j, i = np.mgrid[0:ny, 0:nx]
P = np.stack([X0 + (i + 0.5) * S, Z0 + (j + 0.5) * S, Hg], -1).reshape(-1, 3) * U
idx = j * nx + i
q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
me = bpy.data.meshes.new("ground")
me.vertices.add(len(P))
me.vertices.foreach_set("co", P.ravel())
me.loops.add(q.size)
me.loops.foreach_set("vertex_index", q.ravel())
me.polygons.add(len(q))
me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4))
me.update()
me.validate()
me.polygons.foreach_set("use_smooth", [True] * len(q))
me.materials.append(mat("ground", tex=True))
sce.collection.objects.link(bpy.data.objects.new("ground", me))
mesh(
    "water",
    [(X0 * U, Z0 * U, -0.33), (X1 * U, Z0 * U, -0.33), (X1 * U, Z1 * U, -0.33), (X0 * U, Z1 * U, -0.33)],
    [(0, 1, 2, 3)],
    mat("water", (0.03, 0.17, 0.19), rough=0.12),
)


# ---- trees, rocks, grass: a few models, many copies
def tree(k):
    r = np.random.default_rng(k)
    v = []
    f = []
    n = 9
    R = 0.62
    h = r.uniform(2.3, 3.1)
    for t in range(5):
        a = len(v)
        rr = R * (1 - t * 0.19)
        z0 = h * (0.10 + t * 0.165)
        z1 = z0 + h * 0.34
        for s in range(n):
            an = 2 * math.pi * (s + 0.5 * (t % 2)) / n
            q = rr * r.uniform(0.78, 1.12) * (1 if s % 2 else 0.74)
            v.append((math.cos(an) * q, math.sin(an) * q, z0 - r.uniform(0, 0.10)))
        v.append((0, 0, z1))
        f += [(a + s, a + (s + 1) % n, a + n) for s in range(n)]
        f.append(tuple(a + s for s in reversed(range(n))))
    return v, f


def rockm(k):
    r = np.random.default_rng(k)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    o = bpy.context.object
    v = [tuple(np.array(p.co) * r.uniform(0.8, 1.15) * np.array([1, 0.8, 0.75])) for p in o.data.vertices]
    f = [tuple(p.vertices) for p in o.data.polygons]
    bpy.data.objects.remove(o)
    return v, f


def tuft(k):
    r = np.random.default_rng(k)
    v = []
    f = []
    for _ in range(26):
        x, y = r.normal(0, 0.10, 2)
        a = r.uniform(0, 6.28)
        w = 0.022
        h = r.uniform(0.55, 1.05)
        lx, ly = r.normal(0, 0.20, 2)
        b = len(v)
        v += [
            (x - w * math.cos(a), y - w * math.sin(a), 0),
            (x + w * math.cos(a), y + w * math.sin(a), 0),
            (x + lx * 0.4 + w * 0.7, y + ly * 0.4, h * 0.6),
            (x + lx, y + ly, h),
        ]
        f += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    return v, f


def spread(ms, pts, scale, zoff=0):
    for x, z in pts:
        a = int((z - Z0) / S), int((x - X0) / S)
        o = bpy.data.objects.new("c", ms[rng.integers(len(ms))].data)
        o.location = (x * U, z * U, Hg[a] * U + zoff)
        s = scale * rng.uniform(0.78, 1.2)
        o.scale = (s, s, s * rng.uniform(0.9, 1.12))
        o.rotation_euler = (rng.normal(0, 0.04), rng.normal(0, 0.04), rng.uniform(0, 6.28))
        sce.collection.objects.link(o)


def pick(mask, gap):
    k = gap / S
    yy, xx = np.mgrid[0 : ny / k, 0 : nx / k]
    yy = ((yy + rng.uniform(-0.38, 0.38, yy.shape) + 0.5) * k).astype(int).ravel()
    xx = ((xx + rng.uniform(-0.38, 0.38, xx.shape) + 0.5) * k).astype(int).ravel()
    ok = (yy >= 0) & (xx >= 0) & (yy < ny) & (xx < nx)
    yy, xx = yy[ok], xx[ok]
    s = mask[yy, xx]
    return np.stack([X0 + (xx[s] + 0.5) * S, Z0 + (yy[s] + 0.5) * S], 1)


Mt = [mat("t1", (0.035, 0.085, 0.04)), mat("t2", (0.05, 0.10, 0.035)), mat("t3", (0.03, 0.075, 0.055))]
T = [mesh(f"tree{k}", *tree(k), Mt[k % 3], link=False) for k in range(6)]
Rk = [mesh(f"rock{k}", *rockm(k), mat(f"r{k}", (0.18, 0.175, 0.16)), link=False) for k in range(4)]
Gr = [mesh(f"tuft{k}", *tuft(k), mat(f"g{k}", (0.085, 0.20, 0.03)), link=False) for k in range(5)]
spread(T, pick(wall & (din > 48), 92), 0.98, -0.12)
spread(Rk, pick(wall & (din < 44) & (din > 14), 62), 0.36, -0.05)
spread(Gr, pick((brush > 0) & ~wall, 21), 1.12)
# ---- wards
wood = bpy.data.materials.new("wood")
wood.use_nodes = True
wood.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.10, 0.055, 0.03, 1)
GC = {"ward": (0.16, 1.0, 0.30), "trinket": (0.16, 1.0, 0.30), "pink": (1.0, 0.10, 0.42)}
marks = []
for n, (kind, x, z, _) in enumerate(SRC):
    if kind not in GC:
        continue
    a = int((z - Z0) / S), int((x - X0) / S)
    b = Hg[a] * U
    X, Y = x * U, z * U
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=0.13, radius2=0.07, depth=1.7, location=(X, Y, b + 0.85))
    bpy.context.object.data.materials.append(wood)
    for s in range(3):
        an = s * 2.094 + 0.4
        bpy.ops.mesh.primitive_cone_add(
            vertices=5,
            radius1=0.07,
            radius2=0.015,
            depth=0.8,
            location=(X + math.cos(an) * 0.26, Y + math.sin(an) * 0.26, b + 1.85),
            rotation=(math.sin(an) * -0.45, math.cos(an) * 0.45, 0),
        )
        bpy.context.object.data.materials.append(wood)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.42, location=(X, Y, b + 2.0))
    bpy.context.object.data.materials.append(glow("w" + str(n), GC[kind], 1.0))
    ld = bpy.data.lights.new("l", "POINT")
    ld.energy = 260
    ld.color = GC[kind]
    ld.shadow_soft_size = 0.3
    lo = bpy.data.objects.new("l", ld)
    lo.location = (X, Y, b + 2.6)
    sce.collection.objects.link(lo)
    marks.append((X, Y, b + 2.0))
# ---- light, camera
sun = bpy.data.lights.new("sun", "SUN")
sun.energy = 4.2
sun.angle = 0.05
sun.color = (1, 0.93, 0.82)
so = bpy.data.objects.new("sun", sun)
so.rotation_euler = (math.radians(40), math.radians(-28), 0)
sce.collection.objects.link(so)
w = bpy.data.worlds.new("w")
sce.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.52, 0.62, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
pitch, dist, fov = VIEW["pitch"], VIEW["dist"], 28
cam = bpy.data.cameras.new("cam")
cam.angle = math.radians(fov * 1.35)
co = bpy.data.objects.new("cam", cam)
p = math.radians(pitch)
co.location = (cx * U, cz * U - dist * math.cos(p), 0.5 + dist * math.sin(p))
co.rotation_euler = (math.pi / 2 - p, 0, 0)
sce.collection.objects.link(co)
sce.camera = co
R = sce.render
R.engine = "CYCLES"
sce.cycles.device = "CPU"
sce.cycles.samples = sp
sce.cycles.use_denoising = True
sce.cycles.max_bounces = 4
R.resolution_x = 1920
R.resolution_y = 1080
R.resolution_percentage = int(sc * 100)
sce.view_settings.view_transform = "AgX"
sce.view_settings.look = "AgX - Medium High Contrast"
R.filepath = out
R.image_settings.file_format = "PNG"
bpy.context.view_layer.update()


def pr(x, z, h=None):
    a = int((z - Z0) / S), int((x - X0) / S)
    c = wc(sce, co, Vector((x * U, z * U, (Hg[a] * U if h is None else h))))
    return [c.x * 1920, (1 - c.y) * 1080]


pts = {f"source{n}": (lambda c: [c.x * 1920, (1 - c.y) * 1080])(wc(sce, co, Vector(m))) for n, m in enumerate(marks)}
for k, (x, z) in SPEC.get("points", {}).items():
    pts[k] = pr(x, z)
json.dump(pts, open(out.rsplit(".", 1)[0] + ".json", "w"))
bpy.ops.render.render(write_still=True)
