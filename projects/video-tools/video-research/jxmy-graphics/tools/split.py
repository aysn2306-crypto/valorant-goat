import os, sys
d = sys.argv[1]; size = 16*1024*1024
for n in ("jxmy-graphs-view.zip", "jxmy-graphs-frames.zip"):
    with open(os.path.join(d, n), "rb") as f:
        i = 1
        while True:
            b = f.read(size)
            if not b: break
            open(os.path.join(d, f"{n}.{i:03d}"), "wb").write(b); i += 1
    os.remove(os.path.join(d, n)); print(n, i-1, "parts")
