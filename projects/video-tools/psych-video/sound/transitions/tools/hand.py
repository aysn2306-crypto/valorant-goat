# handover numbers around given times. usage: hand.py slug vocals no_vocals mix "t|label" ...
import sys,numpy as np,librosa,soundfile as sf,pyloudnorm as pyln,json
slug,vp,mp,xp=sys.argv[1:5]; pts=sys.argv[5:]
SR=16000;HOP=160;FPS=100
v=librosa.load(vp,sr=SR)[0]; m=librosa.load(mp,sr=SR)[0]; x,xsr=sf.read(xp); me=pyln.Meter(xsr)
db=lambda a:20*np.log10(np.maximum(a,1e-6))
rv=db(librosa.feature.rms(y=v,frame_length=640,hop_length=HOP)[0]); rm=db(librosa.feature.rms(y=m,frame_length=640,hop_length=HOP)[0])
mix=db(librosa.feature.rms(y=librosa.to_mono(x.T) if x.ndim>1 else x,frame_length=int(xsr*0.04),hop_length=int(xsr/100))[0])
vthr=np.percentile(rv,90)-22
def lu(a,b):
    s=x[int(max(0,a)*xsr):int(b*xsr)]
    try: r=me.integrated_loudness(s); return round(r,1) if np.isfinite(r) else None
    except: return None
out=[]
for p in pts:
    t,lab=p.split('|',1); t=float(t)
    i0,i1=int((t-1.5)*FPS),int((t+1.5)*FPS)
    low=rv[i0:i1]<vthr
    # runs of low voice
    runs=[];s=None
    for k,b in enumerate(low):
        if b and s is None: s=k
        if (not b or k==len(low)-1) and s is not None: runs.append((s,k)); s=None
    best=None
    for a,b in runs:
        c=(a+b)/2/FPS+t-1.5
        if best is None or abs(c-t)<abs(best[2]-t) or (b-a)>(best[1]-best[0])*2 and abs(c-t)<1: best=(a,b,c)
    if best and best[1]-best[0]>=5:
        gs=t-1.5+best[0]/FPS; ge=t-1.5+best[1]/FPS
    else: gs=ge=t
    # mix level in gap vs narration
    gapmix=float(np.median(mix[int(gs*100):int(ge*100)+1])) if ge>gs else None
    nar=float(np.percentile(mix[int(ge*100):int((ge+5)*100)],50))
    r=dict(t=t,label=lab,gap_s=round(ge-gs,2),gap_start=round(gs,2),narr_word=round(ge,2),
       clip_lufs_4s=lu(gs-4,gs),narr_lufs_5s=lu(ge,ge+5),
       gap_mix_vs_narr_median_db=round(gapmix-nar,1) if gapmix is not None else None,
       otherstem_clip_last1s=round(float(np.median(rm[int((gs-1)*FPS):int(gs*FPS)])),1),
       otherstem_gap=round(float(np.median(rm[int(gs*FPS):int(ge*FPS)+1])),1),
       otherstem_0_1s=round(float(np.median(rm[int(ge*FPS):int((ge+1)*FPS)])),1),
       otherstem_1_3s=round(float(np.median(rm[int((ge+1)*FPS):int((ge+3)*FPS)])),1),
       otherstem_5_15s=round(float(np.median(rm[int((ge+5)*FPS):int((ge+15)*FPS)])),1))
    r['clip_minus_narr_LU']=round(r['clip_lufs_4s']-r['narr_lufs_5s'],1) if r['clip_lufs_4s'] and r['narr_lufs_5s'] else None
    out.append(r); print(json.dumps(r))
json.dump(out,open(f'/tmp/w/an/{slug}_hand.json','w'),indent=1)
