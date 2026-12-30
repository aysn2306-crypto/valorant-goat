"""What does a ward (or champion, turret, minion) see from a spot on Summoner's Rift?

Walls and brush come from the game's own navigation grid (50 unit cells), so the shape is the map's, not a drawing.
  python ward_sight.py setup                         get the two map files (needs git), once
  python ward_sight.py show 2014 9900,4790 --out a.png          one 2014 stealth ward
  python ward_sight.py show 2014 9900,4790 6400,1141:champion   several sources, x,y or x,y:kind or x,y:radius
  python ward_sight.py show 2014 9900,4790:trinket              the free yellow ward saw less far
  python ward_sight.py sees 2014 9900,4790 8300,2600            can the first spot see the second? prints why not
Coordinates are Riot's own: (0,0) is the blue corner, the red corner is near (14000,14000). They are the numbers in Riot's
match timelines, so a position from a timeline can be typed in as it is.
Maps: 2014 = old Rift (until patch 4.19). 2015 = the rebuilt Rift as it shipped in patch 4.20.
Rules (VISION.md has the sources): sight is a circle, walls stop it, brush stops it from outside, a source inside a brush
sees that whole patch and out of it. Needs numpy and pillow.
"""

import argparse
import pathlib
import struct
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HOME = pathlib.Path(__file__).resolve().parent
DATA = HOME / "data"
REPO = "https://github.com/LeagueSandbox/LeagueSandbox-Default"
MAPS = {"2014": "Map1", "2015": "Map11"}
# today's numbers are in VISION.md. Both maps here are too old for today
# "ward" = bought in the shop or from a Sightstone, "trinket" = the free yellow one. In a Riot timeline they are SIGHT_WARD and YELLOW_TRINKET
RADIUS = {
    "2014": {"ward": 1100, "trinket": 900, "pink": 1100, "champion": 1200, "minion": 1200, "turret": 1095},
    "2015": {"ward": 1100, "trinket": 900, "pink": 1100, "champion": 1200, "minion": 1200, "turret": 1095},
}
SOFT = 60  # units: the blur that turns our sharp edge into the game's (half bright at the radius, dark about 100 units further)
BRUSH, WALL, SEE_THROUGH = 1, 2, 0x40


class Rift:
    def __init__(self, year="2014", path=None):
        self.year = year
        raw = pathlib.Path(path or DATA / f"{MAPS[year]}.aimesh_ngrid").read_bytes()
        if raw[0] not in (3, 5):
            raise SystemExit(f"map file version {raw[0]}: only 3 and 5 are read here")
        x0, _, z0, x1, _, z1, self.cell, nx, nz = struct.unpack_from("<6ffII", raw, 3)
        cells = np.frombuffer(raw, np.uint8, 56 * nx * nz, 39).reshape(nz, nx, 56)
        self.flags = cells[..., 50:52].copy().view("<u2")[..., 0]
        self.x0, self.z0, self.nx, self.nz = x0, z0, nx, nz
        solid = (self.flags & WALL) > 0
        self.wall = solid & ((self.flags & SEE_THROUGH) == 0)
        self.walk = ~solid
        self.brush = self._patches((self.flags & BRUSH) > 0)

    @staticmethod
    def _patches(mask):
        """number each brush patch (cells that touch, corners too)"""
        out, n = np.zeros(mask.shape, int), 0
        for start in zip(*np.nonzero(mask)):
            if out[start]:
                continue
            n += 1
            todo = [start]
            out[start] = n
            while todo:
                r, c = todo.pop()
                for a in range(max(r - 1, 0), min(r + 2, mask.shape[0])):
                    for b in range(max(c - 1, 0), min(c + 2, mask.shape[1])):
                        if mask[a, b] and not out[a, b]:
                            out[a, b] = n
                            todo.append((a, b))
        return out

    def to_cell(self, x, z):
        return int((z - self.z0) // self.cell), int((x - self.x0) // self.cell)

    def centre(self, r, c):
        return self.x0 + (c + 0.5) * self.cell, self.z0 + (r + 0.5) * self.cell

    def trace(self, x, z, tx, tz, step=12.5):
        """None if (x,z) sees (tx,tz), otherwise 'wall' or 'brush' and where the line stops"""
        home = self.brush[self.to_cell(x, z)]
        n = max(2, int(np.hypot(tx - x, tz - z) / step))
        t = np.linspace(0, 1, n + 1)
        c = ((x + (tx - x) * t - self.x0) // self.cell).astype(int).clip(0, self.nx - 1)
        r = ((z + (tz - z) * t - self.z0) // self.cell).astype(int).clip(0, self.nz - 1)
        start = (r == r[0]) & (c == c[0])
        w = self.wall[r, c] & ~start
        b = (self.brush[r, c] > 0) & (self.brush[r, c] != home)
        stop = np.nonzero(w | b)[0]
        if not len(stop):
            return None
        i = stop[0]
        return ("wall" if w[i] else "brush"), (x + (tx - x) * t[i], z + (tz - z) * t[i])

    def sight(self, x, z, radius, walls=True, brush=True):
        """bool grid of the cells seen from (x,z)"""
        seen = np.zeros(self.flags.shape, bool)
        r0, c0 = self.to_cell(x, z)
        k = int(radius // self.cell) + 2
        rr, cc = np.mgrid[max(r0 - k, 0) : min(r0 + k + 1, self.nz), max(c0 - k, 0) : min(c0 + k + 1, self.nx)]
        tx, tz = self.x0 + (cc + 0.5) * self.cell, self.z0 + (rr + 0.5) * self.cell
        ok = np.hypot(tx - x, tz - z) <= radius
        rr, cc, tx, tz = rr[ok], cc[ok], tx[ok], tz[ok]
        t = np.linspace(0, 1, int(radius / 20) + 1)[:, None]
        c = ((x + (tx - x) * t - self.x0) // self.cell).astype(int).clip(0, self.nx - 1)
        r = ((z + (tz - z) * t - self.z0) // self.cell).astype(int).clip(0, self.nz - 1)
        home = self.brush[r0, c0]
        stop = np.zeros(r.shape, bool)
        if walls:
            stop |= self.wall[r, c] & ~((r == r0) & (c == c0))
        if brush:
            stop |= (self.brush[r, c] > 0) & (self.brush[r, c] != home)
        good = ~stop.any(0)
        seen[rr[good], cc[good]] = True
        return seen


def soften(seen, ground, blur):
    """0 to 1: the lit area with the game's soft edge. blur in cells; walls take no part, so ground along a wall stays bright"""

    def g(a):
        return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)), float)

    return np.where(ground, g(seen & ground) / np.maximum(g(ground), 1), 0).clip(0, 1)


def picture(m, sources, box=None, zoom=None, soft=SOFT):
    """top view: lit = seen by at least one source, dim = not seen, dark = wall, green = brush. soft=0 draws the sharp edge"""
    seen = np.zeros(m.flags.shape, bool)
    for x, z, radius, _ in sources:
        seen |= m.sight(x, z, radius)
    dark, lit = np.zeros(m.flags.shape + (3,)), np.zeros(m.flags.shape + (3,))
    dark[m.walk], lit[:] = (74, 80, 86), (222, 206, 160)
    dark[m.brush > 0], lit[m.brush > 0] = (38, 84, 50), (96, 200, 90)
    x0, z0, x1, z1 = box or (m.x0, m.z0, m.x0 + m.nx * m.cell, m.z0 + m.nz * m.cell)
    (r0, c0), (r1, c1) = m.to_cell(x0, z0), m.to_cell(x1 - 1, z1 - 1)
    r0, c0, r1, c1 = max(r0, 0), max(c0, 0), min(r1, m.nz - 1), min(c1, m.nx - 1)
    k = zoom or max(3, round(1100 / (c1 - c0 + 1)))

    def big(a):
        return a[r0 : r1 + 1, c0 : c1 + 1][::-1].repeat(k, 0).repeat(k, 1)

    wall = big(m.wall)
    light = soften(big(seen), ~wall, soft / m.cell * k) if soft else big(seen)
    im = big(dark) + (big(lit) - big(dark)) * light[..., None]
    im[wall] = (24, 27, 30)
    pic = Image.fromarray(im.astype(np.uint8))
    d = ImageDraw.Draw(pic)
    for x, z, radius, kind in sources:
        px = ((x - m.x0) / m.cell - c0) * k
        py = (r1 + 1 - (z - m.z0) / m.cell) * k
        rad = radius / m.cell * k
        d.ellipse((px - rad, py - rad, px + rad, py + rad), outline=(120, 128, 136))
        d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=(255, 90, 150) if kind in ("pink",) else (63, 216, 184))
    return pic, seen


def source(text, year):
    """'9900,4790' or '9900,4790:champion' or '9900,4790:700'"""
    spot, _, kind = text.partition(":")
    x, z = map(float, spot.split(","))
    kind = kind or "ward"
    if kind.replace(".", "").isdigit():
        return x, z, float(kind), "radius"
    if kind not in RADIUS[year]:
        raise SystemExit(f"{kind}: use one of {', '.join(RADIUS[year])}, or a number")
    return x, z, RADIUS[year][kind], kind


def setup():
    """the two map files are Riot's, so they are fetched from a public copy, never kept in our repo"""
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", REPO, tmp], check=True)
        subprocess.run(["git", "-C", tmp, "sparse-checkout", "set", "AIMesh/Map1", "AIMesh/Map11"], check=True)
        DATA.mkdir(exist_ok=True)
        for name in MAPS.values():
            (DATA / f"{name}.aimesh_ngrid").write_bytes((pathlib.Path(tmp) / "AIMesh" / name / "AIPath.aimesh_ngrid").read_bytes())
    print("saved in", DATA)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("setup")
    a = s.add_parser("show")
    a.add_argument("year", choices=list(MAPS))
    a.add_argument("sources", nargs="+")
    a.add_argument("--out", default="sight.png")
    a.add_argument("--sharp", action="store_true", help="the sharp edge we calculate, not the soft one the game draws")
    a.add_argument("--box", help="x0,z0,x1,z1: only this part of the map")
    b = s.add_parser("sees")
    b.add_argument("year", choices=list(MAPS))
    b.add_argument("source")
    b.add_argument("target", help="x,y")
    o = p.parse_args()
    if o.cmd == "setup":
        return setup()
    if not (DATA / f"{MAPS[o.year]}.aimesh_ngrid").exists():
        raise SystemExit("map file missing: run `ward_sight.py setup` first")
    m = Rift(o.year)
    if o.cmd == "show":
        src = [source(t, o.year) for t in o.sources]
        for x, z, radius, kind in src:
            c = m.to_cell(x, z)
            where = "INSIDE A WALL, move it" if m.wall[c] else "in brush" if m.brush[c] else "open ground"
            print(f"{kind} at {x:.0f},{z:.0f}: {where}, sight {radius:.0f}")
        pic, seen = picture(m, src, tuple(map(float, o.box.split(","))) if o.box else None, soft=0 if o.sharp else SOFT)
        pic.save(o.out)
        print(f"lights {(seen & m.walk).sum() / m.walk.sum():.1%} of the walkable map, picture: {o.out}")
    else:
        x, z, radius, kind = source(o.source, o.year)
        tx, tz = map(float, o.target.split(","))
        far = float(np.hypot(tx - x, tz - z))
        stop = m.trace(x, z, tx, tz)
        if far > radius:
            print(f"no: {far:.0f} units away, a {kind} sees {radius:.0f}")
        elif stop:
            print(f"no: a {stop[0]} is in the way at {stop[1][0]:.0f},{stop[1][1]:.0f} ({far:.0f} units apart)")
        else:
            print(f"yes: {far:.0f} units apart, nothing in the way")


if __name__ == "__main__":
    main()
