import re,sys,glob
for f in glob.glob("*.vtt"):
    out=[];last=""
    t=None
    for line in open(f,encoding="utf-8"):
        m=re.match(r"(\d\d:\d\d:\d\d)\.\d+ -->",line)
        if m: t=m.group(1);continue
        s=re.sub(r"<[^>]+>","",line).strip()
        if not s or s==last or "-->" in s or s.startswith(("WEBVTT","Kind:","Language:")): continue
        last=s; out.append(f"[{t}] {s}")
    # dedupe rolling lines
    res=[];seen=set()
    for o in out:
        k=o.split("] ",1)[1]
        if k in seen: continue
        seen.add(k);res.append(o)
    open(f.replace(".en.vtt",".txt"),"w",encoding="utf-8").write("\n".join(res))
