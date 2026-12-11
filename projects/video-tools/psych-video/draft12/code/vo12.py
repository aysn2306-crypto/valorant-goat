"""vo12.py CH.json: voice the lines in CH.json ({id: text}) with Kokoro (bm_george 1.2 en-gb, same as vo11) into
/home/user/work/vo12 (a copy of draft-v9/vo11), merge vo12/timing.csv, update the graphics voice clock (gfx vo_p9.json)
and /home/user/work/lines-12.json."""
import json, subprocess, sys, csv, os, shutil
W = "/home/user/work"; VO = W + "/vo12"
txt = json.load(open(sys.argv[1])); ids = list(txt)
tmp = W + "/vo12tmp"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
json.dump([{"id": i, "text": txt[i]} for i in ids], open(tmp + "/in.json", "w"))
subprocess.run(["/tmp/kok/bin/python", "/mnt/project-files/psych-video/graphics-src-10dec/scripts/make_vo_kokoro.py", tmp + "/in.json", tmp,
                "/tmp/kokm/kokoro-v1.0.onnx", "/tmp/kokm/voices-v1.0.bin"], check=True, cwd=tmp)
new = {r["id"]: float(r["seconds"]) for r in csv.DictReader(open(tmp + "/timing.csv"))}
for i in ids: shutil.copy(f"{tmp}/{i}.mp3", f"{VO}/{i}.mp3")
rows = {r["id"]: float(r["seconds"]) for r in csv.DictReader(open(VO + "/timing.csv"))}
rows.update(new)
open(VO + "/timing.csv", "w").write("id,seconds\n" + "".join(f"{k},{v:.3f}\n" for k, v in rows.items()))
vp = W + "/gfx/src/data/vo_p9.json"; V = json.load(open(vp))
for i in ids: V[i] = {"text": txt[i], "sec": new[i]}
json.dump(V, open(vp, "w"), indent=1)
lp = W + "/lines-12.json"; LL = json.load(open(lp)); have = {x["id"]: x for x in LL}
for i in ids:
    if i in have: have[i]["text"] = txt[i]
    else: LL.append({"id": i, "text": txt[i]})
json.dump(LL, open(lp, "w"), indent=1)
print("voiced", {i: round(new[i], 2) for i in ids})
