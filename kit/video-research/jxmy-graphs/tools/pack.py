import os, zipfile, sys
root, out = sys.argv[1], sys.argv[2]
def add(z, full):
    z.write(full, os.path.join("jxmy-graphs", os.path.relpath(full, root)))
with zipfile.ZipFile(os.path.join(out, "jxmy-graphs-view.zip"), "w", zipfile.ZIP_STORED) as z:
    for dp, dn, fn in os.walk(root):
        if "frames" in dp.split(os.sep): continue
        for f in fn: add(z, os.path.join(dp, f))
with zipfile.ZipFile(os.path.join(out, "jxmy-graphs-frames.zip"), "w", zipfile.ZIP_STORED) as z:
    for dp, dn, fn in os.walk(root):
        if os.path.basename(dp) == "frames":
            for f in fn: add(z, os.path.join(dp, f))
for n in ("jxmy-graphs-view.zip", "jxmy-graphs-frames.zip"):
    print(n, os.path.getsize(os.path.join(out, n)) // 1048576, "MB")
