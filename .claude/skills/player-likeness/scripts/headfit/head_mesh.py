"""The base head the fit moves: MPFB's free human mesh (MakeHuman assets, CC0), its face sliders, and where each of the 478 face points sits on
it. All of it is in base_head.npz, so the fit needs no Blender. Everything runs on a 1.88 m base body; scale the finished head afterwards."""
import json, os
import numpy as np
HEIGHT = 1.8796
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "base_head.npz")


class Basis:
    def __init__(self, path=BASE):
        f = np.load(path)
        self.z = z = {k: f[k] for k in f.files}
        self.basis = z["basis"].astype(np.float64)
        self.names = [str(s) for s in z["t_names"]]
        cut = np.cumsum(z["t_len"])[:-1]
        self.t_idx = np.split(z["t_idx"].astype(np.int64), cut)
        self.t_dl = np.split(z["t_dl"] * float(z["t_unit"]), cut)
        self.vg = {k[3:]: z[k].astype(np.int64) for k in z if k.startswith("vg_")}
        self.flen, self.fidx, self.uv = z["flen"].astype(int), z["fidx"].astype(np.int64), z["uv"]
        self.ix = {n.split("/")[1]: k for k, n in enumerate(self.names)}
        self.body = self.vg["body"]
        h = self.basis[self.body, 2]
        self.h0 = float(h.max() - h.min())

    def delta(self, name):
        k = self.ix[name]
        return self.t_idx[k], self.t_dl[k]

    def faces(self):
        off = 0
        for n in self.flen:
            yield self.fidx[off:off + n]
            off += n

    def hair_area(self):
        """0 to 1 per point: the scalp, softened at its edge. The fit does not trust an outline where hair covers the skin."""
        s = np.zeros(len(self.basis))
        s[self.vg["scalp"]] = 1.0
        nb = [set() for _ in s]
        for f in self.faces():
            for a in f:
                nb[a].update(f.tolist())
        nb = [np.array(sorted(n)) for n in nb]
        for _ in range(3):
            s = np.array([s[n].mean() if len(n) else s[i] for i, n in enumerate(nb)])
        s[self.vg["ears"]] = 0
        return s


def fitted(B, fit_json):
    """All mesh points in metres, with the fitted sliders and the smooth correction. Eyeballs move as rigid balls, so they stay round."""
    fit = json.load(open(fit_json))
    s = HEIGHT / B.h0
    co = B.basis * s
    z0 = co[B.body, 2].min()
    for n, w in fit["weights"].items():
        i, d = B.delta(n)
        co[i] += s * w * d
    co[:, 2] -= z0
    extra = fit_json.replace("_fit.json", "_shape.npz")
    if os.path.exists(extra):
        u = np.load(extra)["u"].astype(np.float64)
        for h in ("helper-l-eye", "helper-r-eye"):
            i = B.vg[h]
            u[i] = u[i][co[i, 1] < np.median(co[i, 1])].mean(0)
        co = co + u
    return co
