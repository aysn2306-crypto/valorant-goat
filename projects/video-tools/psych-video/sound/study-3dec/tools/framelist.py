"""List the PC frames-2s files to fetch for each effect/drop (frame n is at about (n-1)*2 s)."""
import sys, json
d = json.load(open(sys.argv[1])); slug = sys.argv[2]; kinds = sys.argv[3].split(",") if len(sys.argv) > 3 else None
base = rf"C:\Users\<user>\Documents\psych-video-refs\{slug}\frames-2s"
out = []
for e in d["effects"]:
    if e["kind"] == "music entry" or (kinds and e["kind"] not in kinds): continue
    n = int(round(e["t"]/2)) + 1
    out.append(f"{base}\\f{n:05d}.jpg")
print(json.dumps(sorted(set(out))))
