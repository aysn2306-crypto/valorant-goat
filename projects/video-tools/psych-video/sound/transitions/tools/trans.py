# Find clip->narration transitions and measure them. usage: trans.py slug vocals.wav novocals.wav mix.wav outdir [narr_ref_start narr_ref_end]
import sys, json, numpy as np, soundfile as sf, librosa, pyloudnorm as pyln
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
slug, vp, mp, xp, out = sys.argv[1:6]
SR=16000; HOP=320; FPS=SR/HOP
def load(p): return librosa.load(p, sr=SR, mono=True)[0]
v, m = load(vp), load(mp)
n=min(len(v),len(m)); v,m=v[:n],m[:n]
db=lambda x:20*np.log10(np.maximum(x,1e-6))
vr=db(librosa.feature.rms(y=v,frame_length=1024,hop_length=HOP)[0]); mr=db(librosa.feature.rms(y=m,frame_length=1024,hop_length=HOP)[0])
L=min(len(vr),len(mr)); vr,mr=vr[:L],mr[:L]
vthr=np.percentile(vr,90)-22; voiced=vr>vthr
mf=librosa.feature.mfcc(y=v,sr=SR,n_mfcc=20,hop_length=HOP)[:, :L]
W=int(FPS*1.0)  # 1 s windows, step 0.5 s
feats=[];times=[]
for s in range(0,L-W,W//2):
    vv=voiced[s:s+W]
    if vv.sum()<W*0.35: feats.append(None); times.append(s/FPS); continue
    f=mf[1:14,s:s+W][:,vv]; feats.append(np.concatenate([f.mean(1),f.std(1)])); times.append(s/FPS)
X=np.array([f for f in feats if f is not None]); mu=np.median(X,0); sd=X.std(0)+1e-6
dist=np.array([np.nan if f is None else np.sqrt((((f-mu)/sd)**2).mean()) for f in feats])
# narrator = within the distance mode
thr=np.nanpercentile(dist,70)*1.25
lab=np.array(['-' if np.isnan(d) else ('N' if d<thr else 'C') for d in dist])
# smooth: majority over 5 windows (2.5 s) among voiced
sm=lab.copy()
for i in range(len(lab)):
    if lab[i]=='-': continue
    w=[x for x in lab[max(0,i-3):i+4] if x!='-']
    sm[i]='C' if w.count('C')>len(w)/2 else 'N'
np.save(f"{out}/{slug}_lab.npy", np.array([times,dist]))
open(f"{out}/{slug}_lab.txt","w").write("".join(sm))
print(slug,"windows",len(sm),"C share",(sm=='C').sum()/max(1,(sm!='-').sum()))
