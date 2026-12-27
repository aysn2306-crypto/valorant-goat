"""blackhole.py: a black hole that is right for the camera. Light rays are bent round the hole (Schwarzschild) and cross a flat,
turning disc of gas; the side that turns toward us is faster and brighter. Outside Blender it paints one picture per frame
(needs numba and opencv); inside Blender the picture sits on a card that faces the camera.

    H = HoleCard(F, cam, at=lambda t: (0, 0, 6), size=lambda t: .5, look=lambda t: dict(flare=0, white=0, yy=0, rout=6.5))
size = radius of the hole itself, in scene units (0 = not there). look: rout = outer edge of the disc in hole radii,
flare = extra heat, yy 0..1 = turns into two arms of black and white wound into each other, rot = their angle, white = 1: a white hole.
The picture only fits the camera it was painted for: camera, place or size changed = paint again (delete the cards folder).
"""
import math
import os

import numpy as np

HALF = 8.2  # half the width of the card, in hole radii
TOP = 20.0  # brightness that white in the saved picture stands for
TW, TH = 2048, 256


def gas(seed=5):
    """streaky gas that wraps round"""
    r = np.random.default_rng(seed)
    o = np.zeros((TH, TW), np.float32)
    f = np.fft.rfft2(r.standard_normal((TH, TW)))
    ky, kx = np.fft.fftfreq(TH)[:, None] * TH, np.fft.rfftfreq(TW)[None] * TW
    for sx, sy, w in ((3, 14, 1.0), (8, 34, 0.75), (20, 70, 0.5), (5, 110, 0.35)):
        g = np.exp(-((kx / sx) ** 2) - (ky / sy) ** 2) * (1 - np.exp(-((kx / (sx * 0.25)) ** 2) - (ky / (sy * 0.3)) ** 2))
        n = np.fft.irfft2(f * g, (TH, TW))
        o += w * n / n.std()
    return (1 / (1 + np.exp(-1.5 * o / o.std()))).astype(np.float32)


def _tracer():
    from numba import njit, prange

    @njit(fastmath=True)
    def samp(tex, u, v):
        u = (u - math.floor(u)) * TW
        v = min(max(v, 0.0), 0.9999) * (TH - 1)
        i, j = int(u), int(v)
        a, b = u - i, v - j
        i1, i, j1 = (i + 1) % TW, i % TW, min(j + 1, TH - 1)
        return (tex[j, i] * (1 - a) + tex[j, i1] * a) * (1 - b) + (tex[j1, i] * (1 - a) + tex[j1, i1] * a) * b

    @njit(fastmath=True)
    def disc(tex, x, y, t, rin, rout, flare, vx, vy, white):
        r = math.sqrt(x * x + y * y)
        ph, v = math.atan2(y, x) / (2 * math.pi), (r - rin) / (rout - rin)
        if v < 0 or v > 1:
            return 0.0, 0.0, 0.0, 0.0
        om, period, n = 0.42 * (3.0 / r) ** 1.5, 3.2, 0.0
        for k in range(2):  # inner gas laps outer gas; two pictures that fade into each other keep it from winding up
            q = t / period + 0.5 * k
            c = math.floor(q)
            f = q - c
            w, tt = 1 - abs(2 * f - 1), (f - 0.5) * period
            vo = v - white * tt * 0.16
            n += w * (0.62 * samp(tex, ph - om * tt - 0.10 * t + c * 0.37 + k * 0.21, abs(vo)) + 0.38 * samp(tex, ph * 3 - om * tt * 3 - 0.3 * t + c * 0.61, abs(vo) * 0.97))
        n = max(0.0, (n - 0.30) * 1.9)
        d = min(1.0, v / 0.05) * (1 - v) ** 1.25 * (0.18 + 1.25 * n**1.7)
        s = -y / r * vx + x / r * vy
        dop = (1 + 0.42 * s / math.sqrt(r / 2.2)) ** 3
        h = (1 - v) ** 1.6 * (0.55 + 0.6 * n) * (1 + flare * 0.5)
        light = (0.60 + 3.6 * h * h) * dop * (1 + flare)
        a = min(1.0, d * 1.55)
        if white > 0.5:
            q = 0.45 + 1.1 * h
            return 0.72 * q * light * a, 0.86 * q * light * a, 1.12 * q * light * a, a * 0.75
        return light * a, min(1.0, 0.07 + 0.36 * h + 0.42 * h**3) * light * a, min(1.0, 0.005 + 0.02 * h + 0.50 * h**4) * light * a, a

    @njit(parallel=True, fastmath=True)
    def trace(tex, c, a, b, half, size, t, rin, rout, flare, steps, white):
        o = np.zeros((size, size, 4), np.float32)
        vl = math.sqrt(c[0] * c[0] + c[1] * c[1]) + 1e-6
        vx, vy = c[0] / vl, c[1] / vl
        side = 1.0 if c[2] >= 0 else -1.0  # seen from below, everything is upside down
        for j in prange(size):
            for i in range(size):
                u, v = ((i + 0.5) / size * 2 - 1) * half, (1 - (j + 0.5) / size * 2) * half
                dx, dy, dz = a[0] * u + b[0] * v - c[0], a[1] * u + b[1] * v - c[1], a[2] * u + b[2] * v - c[2]
                ln = math.sqrt(dx * dx + dy * dy + dz * dz)
                dx, dy, dz = dx / ln, dy / ln, dz / ln
                x, y, z = c[0], c[1], c[2]
                far = ln - half * 1.6
                if far > 0:  # straight up to near the hole
                    x, y, z = x + dx * far, y + dy * far, z + dz * far
                hx, hy, hz = y * dz - z * dy, z * dx - x * dz, x * dy - y * dx
                h2 = hx * hx + hy * hy + hz * hz
                through, cr, cg, cb, hit, seen = 1.0, 0.0, 0.0, 0.0, 0, 0
                for s in range(steps):
                    r2 = x * x + y * y + z * z
                    r = math.sqrt(r2)
                    if r < 1.0:
                        hit = 1
                        break
                    if s > 8 and r > half * 1.9 and x * dx + y * dy + z * dz > 0:
                        break
                    st = 0.045 * r if r < 6 else 0.1 * r - 0.33
                    k = -1.5 * h2 / (r2 * r2 * r)
                    mx, my, mz = dx + k * x * st * 0.5, dy + k * y * st * 0.5, dz + k * z * st * 0.5
                    px, py, pz = x + dx * st * 0.5, y + dy * st * 0.5, z + dz * st * 0.5
                    q2 = px * px + py * py + pz * pz
                    k2 = -1.5 * h2 / (q2 * q2 * math.sqrt(q2))
                    nx, ny, nz = x + mx * st, y + my * st, z + mz * st
                    dx, dy, dz = dx + k2 * px * st, dy + k2 * py * st, dz + k2 * pz * st
                    if (z > 0) != (nz > 0):
                        f = z / (z - nz)
                        cr1, cg1, cb1, al = disc(tex, x + (nx - x) * f, y + (ny - y) * f, t, rin, rout, flare, vx, vy, white)
                        if al > 0:
                            seen += 1
                        if seen > 2 and v * side < 0:  # the third picture of the disc is thinner than a pixel: here it is only a dotted line
                            cr1 = cg1 = cb1 = al = 0.0
                        cr += through * cr1
                        cg += through * cg1
                        cb += through * cb1
                        through *= 1 - al
                        if through < 0.01:
                            break
                    x, y, z = nx, ny, nz
                o[j, i, 0], o[j, i, 1], o[j, i, 2] = cr, cg, cb
                o[j, i, 3] = 1.0 if hit else 1 - through
        return o

    return trace


_CACHE = {}


def paint(cam, right, up, t, size=640, rin=2.35, rout=6.5, flare=0.0, yy=0.0, rot=0.0, white=0.0, ss=2):
    """one picture: (rgb linear, alpha). cam, right, up = the camera seen from the hole, in hole radii"""
    if not _CACHE:
        _CACHE["gas"], _CACHE["trace"] = gas(), _tracer()
    v = [np.array([float(x) for x in q]) for q in (cam, right, up)]
    o = _CACHE["trace"](_CACHE["gas"], *v, HALF, size * ss, float(t), rin, rout, float(flare), 260, float(white))
    if yy > 0:
        o = _two_arms(o, yy, rot)
    if ss > 1:
        o = o.reshape(size, ss, size, ss, 4).mean((1, 3))
    if white > 0:
        o = _boil(o, t, white)
    return _smooth_ring(o, 1 if v[0][2] >= 0 else -1) if yy <= 0 and rout > 3 else o


def _polar(n):
    g = ((np.arange(n) + 0.5) / n * 2 - 1) * HALF
    x, y = np.meshgrid(g, -g)
    return np.hypot(x, y), np.arctan2(y, x)


def _smooth_ring(o, side=1, r0=2.62, wide=0.055, deg=5.0):
    """the innermost ring of light is thinner than a pixel and comes out dotted: even it out along the circle, over the dark half only"""
    import cv2

    n = o.shape[0]
    c, rm, na = (n - 1) / 2.0, int(n * 0.4), 2880
    p = cv2.warpPolar(o.astype(np.float32), (rm * 2, na), (c, c), rm, cv2.WARP_POLAR_LINEAR | cv2.INTER_LINEAR | cv2.WARP_FILL_OUTLIERS)
    k = na // 8
    q = cv2.GaussianBlur(np.concatenate([p[-k:], p, p[:k]]), (0, 0), sigmaX=1.0, sigmaY=na * deg / 360)[k:-k]
    b = cv2.warpPolar(q, (n, n), (c, c), rm, cv2.WARP_INVERSE_MAP | cv2.WARP_POLAR_LINEAR | cv2.INTER_LINEAR | cv2.WARP_FILL_OUTLIERS)
    r, a = _polar(n)
    s = np.clip((side * np.sin(a) + 0.10) / 0.22, 0, 1)
    w = (np.exp(-(((r - r0) / wide) ** 4)) * s * s * (3 - 2 * s))[..., None].astype(np.float32)
    return o * (1 - w) + b * w


def _two_arms(o, yy, rot):
    """black and white chase each other round the middle, each arm with an eye of the other"""
    import cv2

    n = o.shape[0]
    r, ang = _polar(n)
    size = 2.62 * (1 + 0.12 * yy)
    q = r / size
    a = ang - rot + 2.4 * 1.15 * np.maximum(q - 0.92, 0) ** 0.75
    x, y = q * np.cos(a), q * np.sin(a)
    px = 2.2 * HALF / n / size

    def st(d):
        return np.clip(d / px + 0.5, 0, 1)

    top, low = st(0.5 - np.hypot(x, y - 0.5)), st(0.5 - np.hypot(x, y + 0.5))
    w = (st(x) * (1 - top) + top) * (1 - low) * (1 - st(0.15 - np.hypot(x, y - 0.5)))
    w = np.maximum(w, st(0.15 - np.hypot(x, y + 0.5)))
    fade = np.where(q < 1, 1, np.clip(1 - (q - 1) / 1.35, 0, 1) ** 1.6)
    k = (yy * fade).astype(np.float32)
    g = np.roll(_CACHE["gas"], int(rot * 90) % TW, 1)
    gx = ((a / (2 * np.pi)) % 1 * (TW - 1)).astype(np.float32)
    ga = cv2.remap(g, gx, (np.clip(q / 2.4, 0, 0.999) * (TH - 1)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    lum = w * (3.2 + 5 * yy) * np.where(q < 1, 1, 0.55) * np.where(q < 1, 0.8 + 0.2 * ga, np.clip((ga - 0.25) * 1.7, 0, 1.2))
    ring = np.exp(-(((q - 1) / 0.022) ** 2)) * 2.2 * yy
    c = np.stack([lum * 0.95 + ring, lum * 0.98 + ring * 0.95, lum * 1.04 + ring * 0.9], -1)
    p = o.copy()
    p[..., :3] = o[..., :3] * (1 - k[..., None]) + c * k[..., None]
    p[..., 3] = o[..., 3] * (1 - k) + k * np.where(q < 1, 1, np.maximum(0.85, w))
    return p.astype(np.float32)


def _boil(o, t, w, size=2.60):
    """the white hole: light boils up out of the middle and leaves in long rays, blue white. A plain white disc reads as a lamp"""
    import cv2

    n = o.shape[0]
    r, ang = _polar(n)
    q, a = r / size, (ang / (2 * np.pi)) % 1

    def cells(s, seed, speed):
        g = np.random.default_rng(seed).random((64, s)).astype(np.float32)
        g = np.concatenate([g, g[:, :1]], 1)
        d = np.log(np.maximum(q, 0.02)) * 1.25 * s / 12
        return cv2.remap(g, (a * s).astype(np.float32), ((d - t * speed + 640) % 62).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)

    c = np.clip((0.30 * cells(22, 1, 2.4) + 0.38 * cells(53, 2, 5.0) + 0.32 * cells(113, 3, 9.0) - 0.26) / 0.48, 0, 1)
    inside = np.clip((1 - q) / (2.2 * HALF / n / size) + 0.5, 0, 1)[..., None]
    v = 0.75 + 2.6 * c**1.6 + 3.2 * np.exp(-((q / 0.42) ** 2)) + 1.6 * np.clip(q, 0, 1) ** 6
    hot = np.minimum(1, v / 3.2)
    col = np.stack([v * (0.30 + 0.62 * hot), v * (0.56 + 0.40 * hot), v * 1.10], -1)
    p = o.copy()
    p[..., :3] = o[..., :3] * (1 - inside * w) + col * inside * w

    def rays(seed, count, turn):
        s = np.random.default_rng(seed).random(count)
        return np.interp(((a + turn) % 1) * count, np.arange(count + 1), np.append(s, s[0]))

    ray = np.clip(rays(9, 97, 0.012 * t) * rays(10, 41, -0.02 * t) * 1.9 - 0.42, 0, 1) ** 1.5
    fl = ray * np.exp(-np.clip(q - 1, 0, 9) * 1.15) * (q > 1) * np.clip(1 - (r / HALF) ** 4, 0, 1) * (0.8 + 0.4 * c)
    p[..., :3] += (fl * w * 1.5)[..., None] * np.array([0.5, 0.72, 1.1])
    p[..., :3] *= 1 + (np.array([0.80, 0.95, 1.16]) - 1) * w * (1 - inside)
    return p.astype(np.float32)


class HoleCard:
    """the picture in the scene, and two lamps that carry its light onto everything else"""

    def __init__(self, film, cam, at, size, look=lambda t: {}, power=1.0, gain=lambda t: 1.0):
        import bpy
        from film import Mat, aloc, anim, aquat, ascale, aval, lamp, mesh, mix, show
        from mathutils import Matrix
        from mathutils import Vector as V

        self.film, self.cam, self.at, self.size, self.look = film, cam, at, size, look
        m = Mat("hole")
        uv = m.uv()
        self.rgb, self.alpha = m.n("TexImage", {0: uv}, extension="CLIP"), m.n("TexImage", {0: uv}, extension="CLIP")
        col = m.blend(1.0, self.rgb.outputs[0], self.rgb.outputs[0], "MULTIPLY")  # saved as a square root
        see = m.math("SUBTRACT", 1.0, m.n("RGBToBW", {0: self.alpha.outputs[0]}).outputs[0])
        path = m.n("LightPath").outputs
        eye = m.math("ADD", path["Is Camera Ray"], path["Is Transmission Ray"], clamp=True)
        m.done(m.add(m.n("BsdfTransparent", {0: m.comb(see, see, see)}).outputs[0], m.emit(col, m.mul(m.val("gain", TOP), eye))))
        aval(m, "gain", lambda t: TOP * gain(t))
        self.card = mesh("HoleCard", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)])
        self.card.visible_shadow = False
        aloc(self.card, at)
        ascale(self.card, lambda t: max(1e-4, HALF * size(t)))

        def turn(t):
            return Matrix(self.axes(t)).transposed().to_quaternion()

        aquat(self.card, turn)
        show(self.card, lambda t: size(t) > 1e-4)

        def white(t):
            return look(t).get("white", 0.0)

        def energy(t):  # a lamp that grows with the hole: four times the light at twice the size
            return power * size(t) ** 2 * (1 + 0.8 * look(t).get("flare", 0.0))

        self.down = lamp("AREA", "HoleDown", (1, 0.5, 0.19), lambda t: 5200 * energy(t), 1.0)
        self.down.data.shape = "DISK"
        ascale(self.down, lambda t: max(0.01, 9 * size(t)))
        aloc(self.down, at)
        self.all = lamp("POINT", "HoleAll", (1, 0.46, 0.15), lambda t: (4000 + 2900 * white(t)) * energy(t))
        aloc(self.all, lambda t: V(at(t)) + V((0, 0, 1.5 * size(t))))
        anim(self.all.data, "shadow_soft_size", lambda t: max(0.01, 1.8 * size(t)))
        for o in (self.down, self.all):
            anim(o.data, "color", lambda t: tuple(mix(a, b, white(t)) for a, b in zip((1.0, 0.47, 0.17), (0.80, 0.90, 1.0))), 3)
        film.make_cards = self.make
        film.before_frame.append(self.load)
        self.bpy = bpy

    def axes(self, t):
        from mathutils import Vector as V

        f = (V(self.at(t)) - V(self.cam(t)[0])).normalized()
        r = f.cross(V((0, 0, 1))).normalized()
        return r, r.cross(f), -f

    def make(self, frames, folder, n):
        import cv2
        from mathutils import Vector as V

        os.makedirs(folder, exist_ok=True)
        for f in frames:
            t, name = f / self.film.fps, f"{folder}/h{f:04d}"
            if os.path.exists(name + "a.jpg"):
                continue
            if self.size(t) <= 1e-4:
                rgb, a = np.zeros((8, 8, 3), np.uint8), np.zeros((8, 8), np.uint8)
            else:
                r, u, _ = self.axes(t)
                o = paint((V(self.cam(t)[0]) - V(self.at(t))) / self.size(t), r, u, t, n, **self.look(t))
                rgb = (np.sqrt(np.clip(o[..., :3] / TOP, 0, 1)) * 255 + 0.5).astype(np.uint8)
                a = (np.clip(o[..., 3], 0, 1) * 255 + 0.5).astype(np.uint8)
            cv2.imwrite(name + ".jpg", rgb[..., ::-1], [1, 93])
            cv2.imwrite(name + "a.jpg", a, [1, 90])

    def load(self, f):
        for node, end in ((self.rgb, ""), (self.alpha, "a")):
            old = node.image
            im = self.bpy.data.images.load(f"{self.film.cdir}/h{f:04d}{end}.jpg")
            im.colorspace_settings.name = "Non-Color"
            node.image = im
            if old:
                self.bpy.data.images.remove(old)
