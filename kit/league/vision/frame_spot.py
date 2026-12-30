"""Where on Summoner's Rift is this gameplay frame, and where on the map is a pixel in it?

  python frame_spot.py fit 2014 frame.png --near 6600,3800 --out check.png       finds the camera, draws walls and brush over the frame
  python frame_spot.py spot 2014 --cam 6640,3780,2200 115,29                     map position of pixel 115,29 (of a 320 x 180 frame)

fit slides the map file's walls and brush under the frame until the tall grass and the dark trees line up. LOOK at check.png: if
the yellow brush isn't on the real brush, the fit is wrong, so give a better --near (the white box on the minimap says roughly where).
Works from 160 x 90 preview frames up. Two frames of the same ward gave spots 60 to 170 units apart; say about 200 to be safe.
The camera is League's usual one (pitch 56, field of view 40), any zoom. Ground only: point at a ward's foot, not its health bar.
Needs numpy, pillow, scipy and the map file (ward_sight.py setup).
"""

import argparse

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from ward_sight import MAPS, Rift

W, H, PITCH, HALF = 320, 180, np.radians(56), np.tan(np.radians(20))
SIN, COS = np.sin(PITCH), np.cos(PITCH)
# the part of the frame that is game, not score bar, player icons, stats or minimap
GAME = np.zeros((H, W), bool)
GAME[14:140, 18:300] = True
GAME[125:, 268:] = False


def ground(px, py, cam, height=0.0):
    """map x,z of a pixel, on a flat ground at this height"""
    cx, cz, dist = cam
    a, b = (np.asarray(px) - W / 2) / (H / 2) * HALF, (H / 2 - np.asarray(py)) / (H / 2) * HALF
    dy, dz = b * COS - SIN, b * SIN + COS
    t = (height - dist * SIN) / dy
    return cx + a * t, cz - dist * COS + dz * t


def layers(m, cam, height, scale=1):
    yy, xx = np.mgrid[0 : H * scale, 0 : W * scale]
    x, z = ground((xx + 0.5) / scale, (yy + 0.5) / scale, cam, height)
    c, r = ((x - m.x0) / m.cell).astype(int), ((z - m.z0) / m.cell).astype(int)
    ok = (c >= 0) & (r >= 0) & (c < m.nx) & (r < m.nz)
    c, r = c.clip(0, m.nx - 1), r.clip(0, m.nz - 1)
    return m.wall[r, c] & ok, (m.brush[r, c] > 0) & ok


def match(a, b):
    a, b = a[GAME] - a[GAME].mean(), b[GAME] - b[GAME].mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-9))


def score(m, cam, grass, dark):
    wall, brush = layers(m, cam, 60)
    return match(gaussian_filter(brush * 1.0, 1.5), grass) + 0.5 * match(gaussian_filter(wall * 1.0, 2), dark)


def fit(m, frame, near, reach):
    im = np.asarray(frame.convert("RGB").resize((W, H), 3)).astype(float)
    grass = gaussian_filter(im[..., 1] - im[..., [0, 2]].mean(-1), 1.5)
    dark = -gaussian_filter(im.mean(-1), 1.5)
    x, z = near
    best = max(
        (score(m, (x + dx, z + dz, 2300), grass, dark), x + dx, z + dz, 2300)
        for dx in range(-reach, reach + 1, 120)
        for dz in range(-reach, reach + 1, 120)
    )
    _, x, z, _ = best
    return max(
        (score(m, (x + dx, z + dz, d), grass, dark), x + dx, z + dz, d)
        for dx in range(-120, 121, 40)
        for dz in range(-120, 121, 40)
        for d in (2050, 2200, 2350, 2500)
    )


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("fit")
    a.add_argument("year", choices=list(MAPS))
    a.add_argument("frame")
    a.add_argument("--near", required=True, help="x,z of the middle of the screen, a guess")
    a.add_argument("--reach", type=int, default=720)
    a.add_argument("--out", default="check.png")
    b = s.add_parser("spot")
    b.add_argument("year", choices=list(MAPS))
    b.add_argument("pixels", nargs="+", help="px,py in a 320 x 180 frame")
    b.add_argument("--cam", required=True, help="x,z,distance from fit")
    o = p.parse_args()
    m = Rift(o.year)
    if o.cmd == "fit":
        frame = Image.open(o.frame)
        got, x, z, d = fit(m, frame, tuple(map(float, o.near.split(","))), o.reach)
        print(f"--cam {x:.0f},{z:.0f},{d}   match {got:.2f} (good fits of small frames were 0.35 to 0.60)")
        im = np.asarray(frame.convert("RGB").resize((W * 3, H * 3), 3)).astype(float)
        wall, brush = layers(m, (x, z, d), 0, 3)
        im[wall] = im[wall] * 0.7 + np.array([255, 0, 0]) * 0.3
        im[brush] = im[brush] * 0.6 + np.array([255, 255, 0]) * 0.4
        Image.fromarray(im.astype(np.uint8)).save(o.out)
        print("look at", o.out)
    else:
        cam = tuple(map(float, o.cam.split(",")))
        for t in o.pixels:
            x, z = ground(*map(float, t.split(",")), cam)
            r, c = m.to_cell(x, z)
            on = "wall" if m.wall[r, c] else "brush" if m.brush[r, c] else "open ground"
            print(f"{t}: {x:.0f},{z:.0f} ({on})")


if __name__ == "__main__":
    main()
