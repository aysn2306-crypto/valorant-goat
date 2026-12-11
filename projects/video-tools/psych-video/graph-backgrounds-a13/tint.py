# Rough look test (not a build): repaint the dark neutral ground of one of our graph frames with a tinted ground,
# keeping its texture (scaled by the pixel's own luminance) and leaving text, data, faces and logos untouched.
import sys, numpy as np
from PIL import Image
src, dst, r, g, b = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
a = np.asarray(Image.open(src).convert("RGB")).astype(float)
L = a @ [0.2126, 0.7152, 0.0722]; mx = a.max(2); mn = a.min(2); s = (mx - mn) / (mx + 1e-6)
base = np.median(L[(L < 40) & (s < 0.15)])
w = np.clip((44 - L) / 12, 0, 1) * np.clip((0.22 - s) / 0.08, 0, 1)
tint = np.array([r, g, b], float)[None, None, :] * (L / base)[:, :, None]
# grid lines and axis text (grey 40-110) pick up a little of the tint so they sit in the new ground
w2 = np.clip((110 - L) / 70, 0, 1) * np.clip((0.15 - s) / 0.08, 0, 1) * 0.35
out = a * (1 - w[..., None]) + tint * w[..., None]
grey = out * (1 - w2[..., None]) + (out * (np.array([r, g, b]) / max(r, g, b, 1)) * 1.0 + out) / 2 * w2[..., None]
Image.fromarray(np.clip(np.where((w > 0)[..., None], out, grey), 0, 255).astype(np.uint8)).save(dst)
