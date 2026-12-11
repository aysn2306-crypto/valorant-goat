"""vo10.py id1 id2 ... : voice those lines of SCRIPT-10.md with Kokoro into draft-v9/vo10, merge timing.csv, update
vo_p9.json (gfx) and scratch-vo/lines-10.json. Lines with [DATA are refused."""
import json, re, subprocess, sys, csv, os, shutil
S = "/tmp/claude-0/-home-user/34a3d96b-fb26-54b6-8d9f-75005aa1ec4b/scratchpad"
D = "/mnt/project-files/psych-video/draft-v9"
txt = {}
for l in open(D + "/SCRIPT-10.md"):
    m = re.match(r"\*\*([^*]+?)\.\*\*\s*(.*?)(\s+_\(.*\)_)?\s*$", l)
    if m: txt[m.group(1)] = m.group(2).strip()
ids = sys.argv[1:]
for i in ids:
    assert i in txt, i
    assert "[DATA" not in txt[i], f"{i} still has [DATA"
tmp = S + "/vo10tmp"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
json.dump([{"id": i, "text": txt[i]} for i in ids], open(tmp + "/in.json", "w"))
subprocess.run([S + "/kvenv/bin/python", "/home/user/valorant-goat/projects/psych-scratch-vo/make_vo_kokoro.py", tmp + "/in.json", tmp,
                S + "/kmodel/kokoro-v1.0.onnx", S + "/kmodel/voices-v1.0.bin"], check=True, cwd=S)
new = {r["id"]: float(r["seconds"]) for r in csv.DictReader(open(tmp + "/timing.csv"))}
for i in ids: shutil.copy(f"{tmp}/{i}.mp3", f"{D}/vo10/{i}.mp3")
rows = {r["id"]: float(r["seconds"]) for r in csv.DictReader(open(D + "/vo10/timing.csv"))}
rows.update(new)
open(D + "/vo10/timing.csv", "w").write("id,seconds\n" + "".join(f"{k},{v:.3f}\n" for k, v in rows.items()))
vp = S + "/gfx/projects/psych-video/video/src/data/vo_p9.json"
V = json.load(open(vp))
for i in ids: V[i] = {"text": txt[i], "sec": new[i]}
json.dump(V, open(vp, "w"), indent=1)
lp = D + "/scratch-vo/lines-10.json"
LL = json.load(open(lp)) if os.path.exists(lp) else json.load(open(D + "/scratch-vo/lines-plan9.json"))
have = {x["id"]: x for x in LL}
for i in ids:
    if i in have: have[i]["text"] = txt[i]
    else: LL.append({"id": i, "text": txt[i]})
json.dump(LL, open(lp, "w"), indent=1)
print("voiced", {i: round(new[i], 2) for i in ids})
