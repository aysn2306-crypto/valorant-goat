"""vo11.py [ids]: voice lines from draft-v9/v97/changes97.json (all if no ids) with Kokoro into draft-v9/vo11, merge
vo11/timing.csv, update vo_p9.json (gfx) and scratch-vo/lines-11.json."""
import json, subprocess, sys, csv, os, shutil
S = "/tmp/claude-0/-home-user/34a3d96b-fb26-54b6-8d9f-75005aa1ec4b/scratchpad"
D = "/mnt/project-files/psych-video/draft-v9"
txt = json.load(open(os.environ.get("CH", D + "/v97/changes97.json")))
ids = sys.argv[1:] or list(txt)
tmp = S + "/vo11tmp"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
json.dump([{"id": i, "text": txt[i]} for i in ids], open(tmp + "/in.json", "w"))
subprocess.run([S + "/kvenv/bin/python", "/home/user/valorant-goat/projects/psych-scratch-vo/make_vo_kokoro.py", tmp + "/in.json", tmp,
                S + "/kmodel/kokoro-v1.0.onnx", S + "/kmodel/voices-v1.0.bin"], check=True, cwd=S)
new = {r["id"]: float(r["seconds"]) for r in csv.DictReader(open(tmp + "/timing.csv"))}
for i in ids: shutil.copy(f"{tmp}/{i}.mp3", f"{D}/vo11/{i}.mp3")
rows = {r["id"]: float(r["seconds"]) for r in csv.DictReader(open(D + "/vo11/timing.csv"))}
rows.update(new)
open(D + "/vo11/timing.csv", "w").write("id,seconds\n" + "".join(f"{k},{v:.3f}\n" for k, v in rows.items()))
vp = S + "/gfx/projects/psych-video/video/src/data/vo_p9.json"
V = json.load(open(vp))
for i in ids: V[i] = {"text": txt[i], "sec": new[i]}
json.dump(V, open(vp, "w"), indent=1)
lp = D + "/scratch-vo/lines-11.json"
LL = json.load(open(lp)) if os.path.exists(lp) else json.load(open(D + "/scratch-vo/lines-10.json"))
have = {x["id"]: x for x in LL}
for i in ids:
    if i in have: have[i]["text"] = txt[i]
    else: LL.append({"id": i, "text": txt[i]})
json.dump(LL, open(lp, "w"), indent=1)
print("voiced", {i: round(new[i], 2) for i in ids})
