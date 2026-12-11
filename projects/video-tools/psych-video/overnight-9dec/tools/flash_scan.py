"""Flash scan (overnight 9 Dec): finds 1-6 frame flashes in a render, i.e. a short run of frames that looks unlike
both the frame before it and the frame after it, while those two look alike (a stale frame, a foreign graphic, a black
blip). Usage: python3 flash_scan.py <render.mp4> [--max 6] [--thr 18]. Prints time, run length, sizes of the jumps."""
import subprocess, sys, numpy as np
mp4 = sys.argv[1]; MAX = int(sys.argv[sys.argv.index("--max")+1]) if "--max" in sys.argv else 6
THR = float(sys.argv[sys.argv.index("--thr")+1]) if "--thr" in sys.argv else 18
W, H = 48, 27
raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", mp4, "-vf", f"fps=30,scale={W}:{H},format=gray",
                      "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H * W).astype(np.float32); n = len(F)
d = lambda a, b: float(np.abs(F[a] - F[b]).mean())
hits = []; i = 1
while i < n - 1:
    if d(i, i - 1) > THR:
        for L in range(1, MAX + 1):
            j = i + L
            if j >= n: break
            if d(j, i - 1) < THR / 3 and d(j, j - 1) > THR:
                hits.append((i, L, d(i, i - 1), d(j, j - 1))); break
    i += 1
for i, L, a, b in hits:
    t = i / 30; print(f"{int(t//60)}:{t%60:05.2f}\t{L} frames\tjump in {a:.0f}\tjump out {b:.0f}")
print(f"{len(hits)} flashes in {n} frames")
