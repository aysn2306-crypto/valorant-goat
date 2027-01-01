"""Put the background out of focus after the render, when models at the back look like toys up close. Two steps:
1. Masks. A copy of the scene file ends with this instead of F.render():
       import soft_back; soft_back.mask(F, {"Seats", "Crowd", "Heads"}); F.render()
   Everything made of those materials turns white, the rest black, fog and light beams go. Few samples and half the width are enough.
   Render it like the scene, with f=0,300,1 w=960 s=8 skip=1 out=masks
2. Blur, in linear light, before the grade. Radius in pixels at the width of the frames, one number or two with the seconds between which it changes:
       python soft_back.py FRAMES MASKS OUT_FOLDER r=7.5,4.9 t=6.7,9.15 [only=90,165]
   Writes 00000.png on, for ffmpeg. The sharp frames stay, so undoing it costs nothing. 309 frames at 1080p took 75 s on 4 cores."""
import os
import sys

import numpy as np

FPS = 30


def mask(F, back, also=(), hide=("Fog", "Beam", "Key beam")):
    """back: material names. also: objects that belong to the background but share a material with something in front"""
    import bpy

    def flat(name, v):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        e, o = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
        e.inputs[0].default_value = (v, v, v, 1)
        t.links.new(e.outputs[0], o.inputs[0])
        return m

    for o in [o for o in bpy.data.objects if o.name.startswith(tuple(hide))]:
        bpy.data.objects.remove(o, do_unlink=True)
    white, black = flat("mask white", 1.0), flat("mask black", 0.0)
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.hide_render = True
        far = o in also or any(s.material and s.material.name.split(".")[0] in back for s in o.material_slots)
        for s in o.material_slots:
            s.link = "DATA"
            s.material = white if far else black
    sky = F.scene.world.node_tree.nodes["Background"]  # the empty air behind the last row is background too
    sky.inputs[0].default_value, sky.inputs[1].default_value = (1, 1, 1, 1), 1

    def cheap(f):
        c = F.scene.cycles
        c.use_denoising, c.use_adaptive_sampling, c.max_bounces, c.volume_bounces = False, False, 0, 0

    F.before_frame.append(cheap)


def disk(r):
    n = int(np.ceil(r))
    y, x = np.mgrid[-n:n + 1, -n:n + 1]
    k = np.clip(r + 0.5 - np.hypot(x, y), 0, 1).astype("f4")
    return k / k.sum()


def one(a):
    import cv2
    from grade import look, read
    cv2.setNumThreads(1)
    n, first, src, mk, out, r, t = a
    x = read("%s/f%04d.exr" % (src, n))[..., :3]
    h, w = x.shape[:2]
    m = cv2.resize(np.clip(read("%s/f%04d.exr" % (mk, n))[..., 0], 0, 1), (w, h), interpolation=cv2.INTER_LINEAR)
    u = np.clip((n / FPS - t[0]) / max(t[1] - t[0], 1e-6), 0, 1)
    k = disk(r[0] + (r[-1] - r[0]) * u * u * (3 - 2 * u))
    inside, core = np.clip(m * 1.02 - 0.02, 0, 1)[..., None], (m > 0.97).astype("f4")
    b = cv2.filter2D(np.minimum(x, 6.0) * core[..., None], -1, k)  # only the background is mixed, so nothing in front leaks into it
    q = cv2.filter2D(core, -1, k)[..., None]
    b = np.where(q > 0.02, b / np.maximum(q, 0.02), x)
    cv2.imwrite("%s/%05d.png" % (out, n - first), look(x * (1 - inside) + b * inside, n))


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    src, mk, out = sys.argv[1:4]
    o = dict(v.split("=", 1) for v in sys.argv[4:])
    nums = lambda s: [float(v) for v in s.split(",")]
    have = lambda d: sorted(int(f[1:5]) for f in os.listdir(d) if f.startswith("f") and f.endswith(".exr") and f[1:5].isdigit())
    every = have(src)
    want = [int(v) for v in o["only"].split(",")] if "only" in o else every
    gone = sorted(set(want) - set(have(mk)))
    if gone:
        sys.exit("no mask for %d frames, first %d" % (len(gone), gone[0]))
    os.makedirs(out, exist_ok=True)
    jobs = [(n, every[0], src, mk, out, nums(o.get("r", "6")), nums(o.get("t", "0,0"))) for n in want]
    with ProcessPoolExecutor() as e:
        list(e.map(one, jobs, chunksize=4))
    print("wrote", len(want), "pictures to", out)
