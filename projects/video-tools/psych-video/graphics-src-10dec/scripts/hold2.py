import sys, json, os, subprocess, numpy as np
FPS,W,H=30,320,180
tl=json.load(open(sys.argv[1])); pub=sys.argv[2]; segs=tl["segs"]
def fr(p,t):
    r=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{max(0,t):.3f}","-i",p,"-frames:v","1","-vf",f"scale={W}:{H}","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(H,W).astype(np.int16) if len(r)==W*H else None
i=0; rows=[]
while i<len(segs):
    v=segs[i].get("visual",{})
    if v.get("type")!="graphic": i+=1; continue
    j=i
    while j+1<len(segs) and segs[j+1].get("visual",{}).get("src")==v["src"]: j+=1
    last=segs[j]; lv=last["visual"]; extra=0
    if j+1<len(segs) and segs[j+1].get("visual",{}).get("type")=="image": extra=segs[j+1]["dur"]
    p=os.path.realpath(os.path.join(pub,lv["src"])); rate=lv.get("rate",1.0)
    tend=lv.get("start",0)+(last["dur"]-1)/FPS*rate
    a=fr(p,tend); b=fr(p,tend-max(0,(30-extra))/FPS*rate)
    if a is not None and b is not None:
        d=(np.abs(a-b)>24).mean()*100
        rows.append((d,(last["from"]+last["dur"]+extra)/FPS,last["id"],os.path.basename(lv["src"]),tend))
    i=j+1
for d,t,idd,src,te in sorted(rows,reverse=True):
    print(f"{d:6.2f}% {int(t//60)}:{t%60:05.2f} {idd} {src} src_t={te:.2f}")
