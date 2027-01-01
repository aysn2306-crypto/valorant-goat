"""film.py: the small kit a Blender film is written with. Everything in the scene is a function of the time t in seconds,
so any moment can be rendered alone, in any order, on any machine.

    from film import *
    F = Film(length=9.0, cuts=dict(wide=0, close=3.2, end=6.0))   # reads the command line, empties Blender
    ... build the scene with Geo, Mat, lamp, camera, aloc, ascale, show ...
    F.render()

    python3 scene.py -- t=1.2,5 w=960 s=16 out=DIR     stills at these seconds
    python3 scene.py -- f=0,270,6 out=DIR skip=1       every 6th frame, frames that exist are kept
    python3 scene.py -- list=0-99,140-150 part=0,2     the first of two processes that share a list of frames
    more: h=816 gpu=1 blur=0 cards=0 (don't make the black hole pictures) only=cards n=640 (their size) cdir=DIR

Runs with `python3` and the bpy package, or with `blender -b --factory-startup -P scene.py -- ...`. Needs numpy only.
Units are yours; z is up.
"""
import math
import os
import random
import sys
import time

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

V = Vector
FPS = 30


# ---------------------------------------------------------------- time curves
def lin(a, b, x):
    return min(1.0, max(0.0, (x - a) / (b - a))) if a != b else float(x >= b)


def smooth(a, b, x):
    u = lin(a, b, x)
    return u * u * (3 - 2 * u)


def ez(a, b, x):
    """softest start and stop: for cameras and for things that grow"""
    u = lin(a, b, x)
    return u * u * u * (u * (6 * u - 15) + 10)


def out(a, b, x, p=3):
    """starts fast, settles"""
    return 1 - (1 - lin(a, b, x)) ** p


def inn(a, b, x, p=3):
    """starts slow, arrives at full speed: for everything that falls into something"""
    return lin(a, b, x) ** p


def back(a, b, x, k=1.7):
    """shoots a little past its end and comes back"""
    u = lin(a, b, x) - 1
    return 1 + u * u * ((k + 1) * u + k) if x > a else 0.0


def mix(a, b, u):
    return a + (b - a) * u


def hit(t, t0, fall):
    """1 at t0, then gone: light and shake after a hit"""
    return math.exp(-(t - t0) * fall) if t >= t0 else 0.0


def keys(t, ks, ease=smooth):
    """ks = [(time, number or tuple), ...]"""
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t <= b:
            u = ease(a, b, t)
            return tuple(mix(p, q, u) for p, q in zip(va, vb)) if isinstance(va, (tuple, list)) else mix(va, vb, u)
    return ks[-1][1]


def wobble(t, seed=0):
    """soft noise over time, about -1 to 1: hand-held camera, hovering things"""
    return sum(a * math.sin(t * f * 2 * math.pi + seed * 12.9 + i * 4.1) for i, (f, a) in enumerate(((1.7, 0.5), (3.9, 0.3), (8.3, 0.2))))


# ---------------------------------------------------------------- the film: command line, shots, render loop
def _game():
    """the name of a game being played on this PC, or None. Asks Windows directly: no subprocess, no window"""
    if sys.platform != "win32":
        return None
    import ctypes as C
    import re
    from ctypes import wintypes as T
    u, k = C.WinDLL("user32", use_last_error=True), C.WinDLL("kernel32", use_last_error=True)

    class Entry(C.Structure):
        _fields_ = [("size", T.DWORD), ("usage", T.DWORD), ("pid", T.DWORD), ("heap", C.c_size_t), ("module", T.DWORD), ("threads", T.DWORD),
                    ("parent", T.DWORD), ("prio", T.LONG), ("flags", T.DWORD), ("exe", T.WCHAR * 260)]

    Each = C.WINFUNCTYPE(T.BOOL, T.HWND, T.LPARAM)
    for f, res, args in (
            (k.CreateToolhelp32Snapshot, T.HANDLE, (T.DWORD, T.DWORD)), (k.Process32FirstW, T.BOOL, (T.HANDLE, C.POINTER(Entry))),
            (k.Process32NextW, T.BOOL, (T.HANDLE, C.POINTER(Entry))), (k.OpenProcess, T.HANDLE, (T.DWORD, T.BOOL, T.DWORD)),
            (k.QueryFullProcessImageNameW, T.BOOL, (T.HANDLE, T.DWORD, T.LPWSTR, C.POINTER(T.DWORD))), (k.CloseHandle, T.BOOL, (T.HANDLE,)),
            (u.EnumWindows, T.BOOL, (Each, T.LPARAM)), (u.GetWindow, T.HWND, (T.HWND, T.UINT)), (u.IsWindowVisible, T.BOOL, (T.HWND,)),
            (u.GetWindowThreadProcessId, T.DWORD, (T.HWND, C.POINTER(T.DWORD))), (u.GetForegroundWindow, T.HWND, ()),
            (u.GetWindowRect, T.BOOL, (T.HWND, C.POINTER(T.RECT))), (u.GetSystemMetrics, C.c_int, (C.c_int,))):
        f.restype, f.argtypes = res, args

    names, e = {}, Entry()
    e.size = C.sizeof(Entry)
    snap = k.CreateToolhelp32Snapshot(2, 0)
    if snap == C.c_void_p(-1).value:
        raise C.WinError(C.get_last_error())
    more = k.Process32FirstW(snap, C.byref(e))
    while more:
        names[e.pid] = re.sub(r"\.exe$", "", e.exe, flags=re.I)
        more = k.Process32NextW(snap, C.byref(e))
    k.CloseHandle(snap)

    def owner(h):
        p = T.DWORD()
        u.GetWindowThreadProcessId(h, C.byref(p))
        return p.value

    shown = set()  # programs with a main window: visible and owned by no other window. A game in the tray has none

    def each(h, _):
        if u.IsWindowVisible(h) and not u.GetWindow(h, 4):
            shown.add(owner(h))
        return True

    u.EnumWindows(Each(each), 0)

    def path(pid):
        h = k.OpenProcess(0x1000, False, pid)
        if not h:
            return ""
        b, n = C.create_unicode_buffer(1024), T.DWORD(1024)
        ok = k.QueryFullProcessImageNameW(h, 0, b, C.byref(n))
        k.CloseHandle(h)
        return b.value if ok else ""

    for pid, name in names.items():
        if re.match(r"(League of Legends|VALORANT-Win64-Shipping|Brawlhalla.*|cs2|csgo)$", name, re.I):
            return name
        if pid in shown:
            if name.lower() == "robloxplayerbeta":
                return name
            if re.search(r"\\steamapps\\common\\", path(pid), re.I) and not re.search("wallpaper", name, re.I):
                return name
    h = u.GetForegroundWindow()
    if h:
        name, r = names.get(owner(h)), T.RECT()
        u.GetWindowRect(h, C.byref(r))
        if name and (r.left, r.top, r.right, r.bottom) == (0, 0, u.GetSystemMetrics(0), u.GetSystemMetrics(1)) and not re.match(
                r"(explorer|chrome|msedge|firefox|claude|Discord|LockApp|SearchHost|ShellExperienceHost|StartMenuExperienceHost|RobloxStudioBeta|vlc|Obsidian)$", name, re.I):
            return name + " (full screen)"
    return None


def _wait_no_game():
    g = _game()
    if g:
        print("PAUSED", time.strftime("%H:%M:%S"), "game:", g, flush=True)
        while _game():
            time.sleep(30)
        print("RESUMED", time.strftime("%H:%M:%S"), "game gone", flush=True)


class Film:
    def __init__(self, length, cuts, fps=30, ratio=816 / 1920, view="Standard"):
        """cuts = {shot name: second it starts}, in order"""
        global FPS
        FPS = fps
        self.length, self.cuts, self.fps, self.view = length, cuts, fps, view
        self.frames = int(round(length * fps))
        a = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
        self.opt = dict(x.split("=", 1) for x in a if "=" in x)
        self.w = int(self.opt.get("w", 960))
        self.h = int(self.opt.get("h", round(self.w * ratio / 2) * 2))
        self.out = os.path.abspath(self.opt.get("out", "frames"))
        self.cdir = os.path.abspath(self.opt.get("cdir", "cards"))
        self.before_frame = []  # functions f(frame) called before each render: change a picture, load a cache
        self.make_cards = None  # function f(frames, folder, size): pictures that are made outside Blender first
        self.solo = {}  # {name: function()}: solo=name renders one plate with everything else taken out
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.scene.render.fps = fps
        self.scene.unit_settings.system = "NONE"
        self.scene.world = bpy.data.worlds.new("World")
        _RANGE[:] = [0, self.frames]
        _COL.clear()

    def shot(self, t):
        name = next(iter(self.cuts))
        for n, a in self.cuts.items():
            if t >= a - 1e-4:
                name = n
        return name

    def into(self, t):
        """how far shot(t) is, 0 to 1"""
        n = self.shot(t)
        starts = [*self.cuts.values(), self.length]
        i = list(self.cuts).index(n)
        return lin(starts[i], starts[i + 1], t)

    def wanted(self):
        o = self.opt
        if "t" in o:
            return [round(float(x) * self.fps) for x in o["t"].split(",")]
        if "list" in o:
            f = [i for x in o["list"].split(",") for i in range(int(x.split("-")[0]), int(x.split("-")[-1]) + 1)]
        else:
            f = list(range(*[int(x) for x in o.get("f", f"0,{self.frames},1").split(",")]))
        k, n = [int(x) for x in o.get("part", "0,1").split(",")]
        return [x for x in f if x < self.frames][k::n]

    def setup(self):
        o, s = self.opt, self.scene
        r, c = s.render, s.cycles
        r.engine, r.resolution_x, r.resolution_y = "CYCLES", self.w, self.h
        c.samples, c.use_adaptive_sampling, c.adaptive_threshold = int(o.get("s", 24)), True, 0.03
        c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 5, 2, 2, 1
        c.transparent_max_bounces, c.sample_clamp_indirect = 24, 4  # glow cards stand behind each other; the clamp stops white dots
        c.caustics_reflective = c.caustics_refractive = False
        r.motion_blur_shutter, r.use_persistent_data = 0.5, True
        if o.get("gpu") == "1":
            p = bpy.context.preferences.addons["cycles"].preferences
            for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
                try:
                    p.compute_device_type = kind
                    p.get_devices()
                except TypeError:
                    continue
                if any(d.type == kind for d in p.devices):
                    for d in p.devices:
                        d.use = d.type == kind
                    c.device, c.denoising_use_gpu = "GPU", True
                    print("GPU", kind, [d.name for d in p.devices if d.use], flush=True)
                    break
            else:
                sys.exit("gpu=1, but Blender finds no graphics card it can use")
        s.view_settings.view_transform = self.view
        i = r.image_settings
        i.file_format, i.color_depth, i.exr_codec = "OPEN_EXR", "16", "DWAA"

    def render(self):
        o, s = self.opt, self.scene
        self.setup()
        fr = self.wanted()
        if self.make_cards and o.get("cards", "1") == "1":
            self.make_cards(fr, self.cdir, int(o.get("n", 640)))
        if o.get("only") == "cards":
            return
        os.makedirs(self.out, exist_ok=True)
        plate = o.get("solo")
        for f in fr:
            fn = os.path.join(self.out, f"{plate or 'f'}{f:04d}.exr")
            if o.get("skip") == "1" and os.path.exists(fn):
                continue
            _wait_no_game()
            t0, t = time.time(), f / self.fps
            for b in self.before_frame:
                b(f)
            # no motion blur beside a cut, or two shots smear into each other
            near = 1.05 / self.fps
            s.render.use_motion_blur = o.get("blur", "1") == "1" and not plate and self.shot(t - near) == self.shot(t + near)
            s.frame_set(f)
            if plate:
                self.solo[plate]()
            s.render.filepath = fn
            bpy.ops.render.render(write_still=True)
            print("FRAME", f, "%.1fs" % (time.time() - t0), flush=True)


# ---------------------------------------------------------------- objects
_COL = {}


def link(o, col=None):
    c = bpy.context.scene.collection
    if col:
        if col not in _COL:
            _COL[col] = bpy.data.collections.new(col)
            c.children.link(_COL[col])
        c = _COL[col]
    c.objects.link(o)
    return o


def objects(col):
    return list(_COL[col].objects)


def empty(name, col=None):
    return link(bpy.data.objects.new(name, None), col)


def mesh(name, verts, faces, mat=None, uv=None, uv2=None, col=None, soft=False):
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    for nm, u in (("uv", uv), ("uv2", uv2)):
        if u is not None:
            idx = np.empty(len(m.loops), np.int32)
            m.loops.foreach_get("vertex_index", idx)
            m.uv_layers.new(name=nm).data.foreach_set("uv", np.asarray(u, np.float32)[idx].ravel())
    if soft:
        m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
    if mat:
        m.materials.append(getattr(mat, "m", mat))
    m.update()
    return link(bpy.data.objects.new(name, m), col)


class Geo:
    """collects many pieces into ONE mesh (hundreds of objects are slow, one mesh is not).
    uv = (along, around); uv2 = two numbers per piece, so one material can move every piece at its own time"""

    def __init__(self):
        self.v, self.f, self.u, self.w, self.n = [], [], [], [], 0

    def add(self, verts, faces, uv=None, tag=(0, 0)):
        verts = np.asarray(verts, float)
        self.v.append(verts)
        self.f += [tuple(i + self.n for i in f) for f in faces]
        self.u.append(np.zeros((len(verts), 2)) if uv is None else np.asarray(uv, float))
        self.w.append(np.tile(np.asarray(tag, float), (len(verts), 1)))
        self.n += len(verts)

    def tube(self, path, r, sides=6, tag=(0, 0), closed=False):
        """a round line through the points; r is one number or one per point"""
        p = np.asarray(path, float)
        n = len(p)
        tan = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-9
        up = np.array([0, 0, 1.0]) if abs(tan[0][2]) < 0.9 else np.array([1.0, 0, 0])
        nor = np.cross(tan[0], up)
        r = np.broadcast_to(np.asarray(r, float), (n,))
        vs, us, fs = [], [], []
        for i in range(n):
            nor = nor - tan[i] * nor.dot(tan[i])
            nor /= np.linalg.norm(nor) + 1e-9
            bi = np.cross(tan[i], nor)
            for k in range(sides):
                a = 2 * math.pi * k / sides
                vs.append(p[i] + r[i] * (math.cos(a) * nor + math.sin(a) * bi))
                us.append((i / max(1, n - 1), k / sides))
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            for k in range(sides):
                q = (k + 1) % sides
                fs.append((i * sides + k, i * sides + q, j * sides + q, j * sides + k))
        self.add(vs, fs, us, tag)

    def box(self, size, at=(0, 0, 0), turn=(0, 0, 0), tag=(0, 0)):
        m = Matrix.Translation(at) @ Euler(turn).to_matrix().to_4x4()
        x, y, z = [q / 2 for q in size]
        vs = [tuple(m @ Vector((a * x, b * y, c * z))) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
        self.add(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], None, tag)

    def ball(self, at, r, tag=(0, 0), seg=24, rings=16, squash=(1, 1, 1)):
        vs, us, fs = [], [], []
        for i in range(rings + 1):
            la = math.pi * i / rings
            for k in range(seg):
                lo = 2 * math.pi * k / seg
                d = (math.sin(la) * math.cos(lo), math.sin(la) * math.sin(lo), math.cos(la))
                vs.append([at[q] + r * d[q] * squash[q] for q in range(3)])
                us.append((k / seg, 1 - i / rings))
        for i in range(rings):
            for k in range(seg):
                q = (k + 1) % seg
                fs.append((i * seg + k, (i + 1) * seg + k, (i + 1) * seg + q, i * seg + q))
        self.add(vs, fs, us, tag)

    def make(self, name, mat, col=None, soft=False):
        return mesh(name, np.concatenate(self.v), self.f, mat, np.concatenate(self.u), np.concatenate(self.w), col, soft)


def rock(name, mat, r=1.0, seed=0, col=None, detail=4, rough=0.34):
    """a stone: a ball pushed in and out by noise, with flat cuts"""
    import bmesh
    from mathutils import noise

    q = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
    stretch = V((q.uniform(0.9, 1.5), q.uniform(0.8, 1.1), q.uniform(0.6, 0.95)))
    cuts = [(V([q.gauss(0, 1) for _ in range(3)]).normalized(), q.uniform(0.55, 0.85)) for _ in range(7)]
    move = V((q.uniform(-50, 50), q.uniform(-50, 50), q.uniform(-50, 50)))
    for v in bm.verts:
        p = v.co.normalized()
        for n, d in cuts:  # flat faces, as broken stone has
            if p.dot(n) > d:
                p = p - n * (p.dot(n) - d) * 0.9
        k = 1 + rough * noise.noise(p * 1.1 + move) + rough * 0.35 * noise.noise(p * 3.4 + move) + rough * 0.12 * noise.noise(p * 9 + move)
        v.co = V([p[i] * k * stretch[i] for i in range(3)]) * r
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    m.materials.append(getattr(mat, "m", mat))
    return link(bpy.data.objects.new(name, m), col)


# ---------------------------------------------------------------- materials: a tiny node language
class Mat:
    """M = Mat('stone'); M.done(M.pbr(M.ramp(M.noise(M.uv(), 4), [(0,(.1,.1,.1)),(1,(.6,.5,.4))]), .8))
    M.val('glow') is a number you can move over time with aval(M, 'glow', lambda t: ...)"""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.o = self.t.nodes.new("ShaderNodeOutputMaterial")

    def n(self, kind, inp=None, **settings):
        d = self.t.nodes.new("ShaderNode" + kind)
        for k, v in settings.items():
            setattr(d, k, v)
        for k, v in (inp or {}).items():
            if hasattr(v, "node"):
                self.t.links.new(v, d.inputs[k])
            else:
                d.inputs[k].default_value = v
        return d

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        return self.n("Math", {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]

    def mul(self, a, *more):
        for b in more:
            a = self.math("MULTIPLY", a, b)
        return a

    def val(self, name, v=0.0):
        d = self.t.nodes.new("ShaderNodeValue")
        d.name = name
        d.outputs[0].default_value = v
        return d.outputs[0]

    def uv(self, name="uv"):
        return self.n("UVMap", uv_map=name).outputs[0]

    def obj(self):
        return self.n("TexCoord").outputs["Object"]

    def sep(self, v):
        return self.n("SeparateXYZ", {0: v}).outputs

    def comb(self, x=0.0, y=0.0, z=0.0):
        return self.n("CombineXYZ", {0: x, 1: y, 2: z}).outputs[0]

    def noise(self, v, scale=1.0, detail=3.0, rough=0.5, dist=0.0):
        return self.n("TexNoise", {"Vector": v, "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist}).outputs[0]

    def ramp(self, f, stops):
        d = self.n("ValToRGB", {0: f})
        e = d.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for q, (p, c) in zip(e, stops):
            q.position, q.color = p, (*c, 1)
        return d.outputs[0]

    def rgb(self, c):
        return c if hasattr(c, "node") else (*c, 1)

    def blend(self, f, a, b, how="MIX"):
        return self.n("MixRGB", {0: f, 1: self.rgb(a), 2: self.rgb(b)}, blend_type=how).outputs[0]

    def bump(self, height, strength=0.6, distance=0.1):
        return self.n("Bump", {"Height": height, "Strength": strength, "Distance": distance}).outputs[0]

    def emit(self, col, strength):
        return self.n("Emission", {0: self.rgb(col), 1: strength}).outputs[0]

    def pbr(self, col, rough=0.5, metal=0.0, **k):
        return self.n("BsdfPrincipled", {"Base Color": self.rgb(col), "Roughness": rough, "Metallic": metal, **k}).outputs[0]

    def clear(self):
        return self.n("BsdfTransparent").outputs[0]

    def mix(self, f, a, b):
        return self.n("MixShader", {0: f, 1: a, 2: b}).outputs[0]

    def add(self, a, b):
        return self.n("AddShader", {0: a, 1: b}).outputs[0]

    def img(self, file, v=None, data=False, ext="REPEAT"):
        im = bpy.data.images.load(os.path.abspath(file), check_existing=True)
        im.colorspace_settings.name = "Non-Color" if data else "sRGB"
        return self.n("TexImage", {0: v} if v is not None else {}, image=im, extension=ext).outputs[0]

    def done(self, shader, lamp=False):
        """lamp=True: Cycles aims light at it. Only for a few big glowing things; thin glowing lines get real lamps instead"""
        self.t.links.new(shader, self.o.inputs[0])
        self.m.cycles.emission_sampling = "AUTO" if lamp else "NONE"
        return self



def painted(name, dark, light, stroke=1.0, turn=0.45, rough=0.75, edge=0.25, metal=0.0, stretch=(1, 1, 0.45), wet=0.0):
    """a surface that looks painted by hand: every brush stroke catches the light in its own way, colour jumps from stroke to stroke,
    worn edges are lighter. The strokes sit ON the object, so they never swim or flicker when camera or object move. A paint
    filter over the finished picture does, on every frame. stroke = strokes per unit, turn = how much each one tilts the light.
    The material is not finished: add to it, then M.done(M.shader). dark, light = the two colours the strokes run between"""
    m = Mat(name)
    p = m.n("Mapping", {"Vector": m.obj(), "Scale": tuple(stroke * q for q in stretch)}).outputs[0]
    bent = m.n("MixRGB", {0: 0.22, 1: p, 2: m.n("TexNoise", {"Vector": p, "Scale": 0.9, "Detail": 2.0}).outputs[1]}).outputs[0]
    bent = m.n("MixRGB", {0: 0.05, 1: bent, 2: m.n("TexNoise", {"Vector": p, "Scale": 11.0, "Detail": 3.0}).outputs[1]}).outputs[0]  # ragged ends
    big = m.n("TexVoronoi", {"Vector": bent, "Scale": 2.2}).outputs[1]
    small = m.n("TexVoronoi", {"Vector": bent, "Scale": 6.5}).outputs[1]
    tiny = m.n("TexVoronoi", {"Vector": bent, "Scale": 17.0}, feature="SMOOTH_F1").outputs[1]
    cell = m.n("MixRGB", {0: 0.5, 1: big, 2: small}).outputs[0]
    cell = m.n("MixRGB", {0: 0.36, 1: cell, 2: tiny}).outputs[0]
    hair = m.noise(m.n("Mapping", {"Vector": bent, "Scale": (34, 34, 5)}).outputs[0], 1.0, 2)  # the bristles
    lean = m.n("VectorMath", {0: cell, 1: (0.5, 0.5, 0.5)}, operation="SUBTRACT").outputs[0]
    lean = m.n("VectorMath", {0: lean, 3: turn * 2}, operation="SCALE").outputs[0]
    nor = m.n("NewGeometry").outputs["Normal"]
    nor = m.n("VectorMath", {0: m.n("VectorMath", {0: nor, 1: lean}, operation="ADD").outputs[0]}, operation="NORMALIZE").outputs[0]
    tone = m.math("ADD", m.mul(m.sep(cell)[0], 0.55), m.mul(m.noise(m.obj(), 0.5 * stroke, 4, 0.6), 0.45))
    tone = m.math("ADD", tone, m.mul(hair, 0.14), clamp=True)
    col = m.ramp(tone, [(0.25, dark), (0.8, light)])
    if edge:
        soft = m.n("Bevel", {"Radius": 0.09 / stroke}, samples=4).outputs[0]
        flat = m.n("VectorMath", {0: soft, 1: m.n("NewGeometry").outputs["True Normal"]}, operation="DOT_PRODUCT").outputs[1]
        worn = m.math("MULTIPLY", m.math("SUBTRACT", 1.0, flat), m.mul(m.sep(small)[1], 6.0), clamp=True)
        col = m.blend(m.mul(worn, edge), col, [min(1, q * 2.2 + 0.05) for q in light])
    r = m.math("SUBTRACT", rough, m.mul(m.sep(big)[2], wet), clamp=True)
    m.colour = col
    m.shader = m.pbr(col, r, metal, Normal=m.n("Bump", {"Height": hair, "Strength": 0.22, "Distance": 0.03 / stroke, "Normal": nor}).outputs[0])
    return m


# ---------------------------------------------------------------- movement: any property as a function of time
_RANGE = [0, 1]


def anim(idb, path, fn, n=1):
    """bakes fn(t) on every frame. n > 1: fn gives a tuple"""
    if not idb.animation_data:
        idb.animation_data_create()
    ad = idb.animation_data
    if not ad.action:
        ad.action = bpy.data.actions.new(idb.name)
    fr = np.arange(_RANGE[0] - 1, _RANGE[1] + 2)
    vals = np.array([fn(f / FPS) for f in fr], np.float32).reshape(len(fr), n)
    for k in range(n):
        fc = ad.action.fcurve_ensure_for_datablock(idb, path, index=k)
        fc.keyframe_points.clear()
        fc.keyframe_points.add(len(fr))
        fc.keyframe_points.foreach_set("co", np.stack([fr.astype(np.float32), vals[:, k]], 1).ravel())
        fc.keyframe_points.foreach_set("interpolation", [1] * len(fr))  # straight between frames
        fc.update()


def aval(mat, name, fn):
    anim(mat.t, f'nodes["{name}"].outputs[0].default_value', fn)


def aloc(o, fn):
    anim(o, "location", lambda t: tuple(fn(t)), 3)


def arot(o, fn):
    o.rotation_mode = "XYZ"
    anim(o, "rotation_euler", fn, 3)


def aquat(o, fn):
    o.rotation_mode = "QUATERNION"
    last = [None]

    def q(t):  # the short way round, or it spins once between two frames
        x = fn(t).copy()
        if last[0] and last[0].dot(x) < 0:
            x.negate()
        last[0] = x
        return tuple(x)

    anim(o, "rotation_quaternion", q, 4)


def ascale(o, fn):
    def s(t):
        x = fn(t)
        return tuple(x) if hasattr(x, "__len__") else (x,) * 3

    anim(o, "scale", s, 3)


def show(o, fn):
    """fn(t) true = in the picture. Hide what has become tiny: a swallowed piece still shows as a speck of light"""
    anim(o, "hide_render", lambda t: 0.0 if fn(t) else 1.0)


# ---------------------------------------------------------------- camera and light
def look_at(pos, target, roll=0.0):
    return (V(target) - V(pos)).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(roll))


def camera(fn, focus=None):
    """fn(t) -> (position, looks at, lens in mm, roll in degrees)
    focus(t) -> (distance, blur): blur is the size on a 36 mm film of something far behind, in mm: .02 sharp, .3 soft"""
    c = bpy.data.cameras.new("cam")
    o = link(bpy.data.objects.new("cam", c))
    bpy.context.scene.camera = o
    c.clip_start, c.clip_end, c.sensor_width = 0.05, 5000, 36
    aloc(o, lambda t: fn(t)[0])
    aquat(o, lambda t: look_at(*fn(t)[:2], fn(t)[3]))
    anim(c, "lens", lambda t: fn(t)[2])
    if focus:
        c.dof.use_dof = True
        anim(c, "dof.focus_distance", lambda t: focus(t)[0])
        anim(c, "dof.aperture_fstop", lambda t: max(0.02, (fn(t)[2] / 1000) ** 2 / (max(0.01, focus(t)[0]) * focus(t)[1] / 1000)))
    return o


def face(o, at, cam):
    """a flat card at at(t) that always looks into the camera"""
    aloc(o, at)
    aquat(o, lambda t: (V(cam(t)[0]) - V(at(t))).to_track_quat("Z", "Y"))


def lamp(kind, name, col, energy, size=1.0, at=(0, 0, 0), to=None, seen=False):
    """kind POINT, AREA, SUN or SPOT; energy is a number or a function of t; seen=False hides the lamp itself"""
    d = bpy.data.lights.new(name, kind)
    d.color = col
    o = link(bpy.data.objects.new(name, d))
    o.location = at
    if kind == "AREA":
        d.size = size
    elif kind == "SUN":
        d.angle = size
    else:
        d.shadow_soft_size = size
    if to is not None:
        o.rotation_euler = look_at(at, to).to_euler()
    if callable(energy):
        anim(d, "energy", energy)
    else:
        d.energy = energy
    o.visible_camera = o.visible_glossy = o.visible_transmission = seen
    return o


# ---------------------------------------------------------------- things nearly every film needs
def sky(film, on, dark=(0.0035, 0.0035, 0.007), clouds=((0.05, 0.012, 0.05), (0.16, 0.035, 0.03), (0.05, 0.05, 0.16)), size=900):
    """stars in two sizes and thin clouds in two colours. on(t) 0 = not there, 1 = there"""
    m = Mat("sky")
    p = m.obj()

    def stars(scale, r, power):
        d = m.n("TexVoronoi", {"Vector": p, "Scale": scale})
        rnd = m.sep(d.outputs[1])
        point = m.math("POWER", m.n("MapRange", {0: d.outputs[0], 1: 0.0, 2: r, 3: 1.0, 4: 0.0}).outputs[0], 2.5)
        return m.mul(point, m.math("ADD", 0.12, m.mul(m.math("POWER", rnd[0], 6.0), power))), m.blend(rnd[1], (1, 0.72, 0.5), (0.62, 0.76, 1))

    k = 900 / size
    big, c1 = stars(0.030 * k, 0.075, 9.0)
    small, c2 = stars(0.085 * k, 0.10, 2.2)
    n1, n2 = m.noise(p, 0.0032 * k, 8, 0.62, 0.9), m.noise(p, 0.0060 * k, 8, 0.6, 0.5)
    cloud = m.mul(m.math("POWER", m.math("MULTIPLY", n1, 1.42, clamp=True), 5.0), n2, 0.5)
    glow = m.add(m.emit(dark, 1.0), m.emit(m.ramp(n2, [(0.3, clouds[0]), (0.5, clouds[1]), (0.7, clouds[2])]), cloud))
    m.done(m.mix(m.val("on"), m.clear(), m.add(glow, m.add(m.emit(c1, m.mul(big, 3.0)), m.emit(c2, m.mul(small, 1.6))))))
    aval(m, "on", on)
    g = Geo()
    g.ball((0, 0, 0), size, seg=64, rings=32)
    o = g.make("Sky", m, "sky")
    o.visible_shadow = o.visible_diffuse = False  # a ball round the scene blocks every sun lamp: this line gives the light back
    show(o, lambda t: on(t) > 0.001)
    return o


def fog(at, size, col, power, cam, on=lambda t: 1.0, seed=1):
    """one big faint cloud that faces the camera. A few of them between near and far things give depth"""
    m = Mat(f"fog{seed}")
    q = m.sep(m.uv())
    x, y = m.math("SUBTRACT", m.mul(q[0], 2.0), 1.0), m.math("SUBTRACT", m.mul(q[1], 2.0), 1.0)
    r = m.math("SQRT", m.math("ADD", m.mul(x, x), m.mul(y, y)))
    soft = m.math("POWER", m.math("SUBTRACT", 1.0, r, clamp=True), 1.3)
    tm = m.val("time")
    n = m.noise(m.comb(m.math("ADD", x, m.mul(tm, 0.2)), y, m.math("ADD", tm, seed * 3.1)), 1.7, 7, 0.6, 0.5)
    k = m.mul(soft, m.math("POWER", m.math("MULTIPLY", n, 1.55, clamp=True), 3.2), m.val("on", 1.0))
    veil = m.n("BsdfTransparent", {0: m.blend(m.math("MULTIPLY", k, 0.6, clamp=True), (1, 1, 1), (0.12, 0.1, 0.12))}).outputs[0]
    m.done(m.add(veil, m.emit(col, m.mul(k, power))))
    aval(m, "time", lambda t: t * 0.10)
    aval(m, "on", on)
    o = mesh("Fog", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)], None, "fog")
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    o.scale = (size[0], size[1], 1)
    face(o, at if callable(at) else (lambda t: at), cam)
    show(o, lambda t: on(t) > 0.001)
    return o


def light_lines(name, paths, r, col, power, on, speed=0.3, tail=3.2, seed=0, parent=None):
    """thin lines of light: each has a head that runs along it and a tail that fades. on(t) = brightness.
    paths = list of point lists; every line starts at its own moment"""
    q = random.Random(seed)
    m = Mat(name)
    u, own = m.sep(m.uv())[0], m.sep(m.uv("uv2"))
    head = m.math("FRACT", m.math("ADD", m.val("time"), own[0]))
    d = m.math("SUBTRACT", head, u)
    fade = m.math("POWER", m.math("SUBTRACT", 1.0, m.math("MULTIPLY", d, tail, clamp=True)), 2.0)
    ends = m.math("MULTIPLY", m.mul(u, m.math("SUBTRACT", 1.0, u)), 12.0, clamp=True)  # never a square tip
    m.done(m.add(m.clear(), m.emit(col, m.mul(m.math("GREATER_THAN", d, 0.0), fade, ends, m.val("on"), power))))
    aval(m, "on", on)
    aval(m, "time", speed if callable(speed) else (lambda t: t * speed))
    g = Geo()
    for p in paths:
        n = len(p)
        g.tube(p, [r * (0.3 + 0.7 * math.sin(math.pi * i / (n - 1))) for i in range(n)], 4, (q.random(), 0))
    o = g.make(name, m)
    o.visible_shadow = o.visible_diffuse = False
    if parent:
        o.parent = parent
    show(o, lambda t: on(t) > 0.001)
    return o
