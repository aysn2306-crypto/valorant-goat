import sys, numpy as np, soundfile as sf, librosa, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
SR=16000;HOP=160
def db(x): return 20*np.log10(np.maximum(x,1e-6))
stems,out=sys.argv[1],sys.argv[2]; items=[a.split(":") for a in sys.argv[3:]]
fig,ax=plt.subplots(len(items),1,figsize=(16,2.4*len(items)))
for a,(b,t0,t1) in zip(np.atleast_1d(ax),items):
    t0,t1=float(t0),float(t1)
    for name,c in (("voice","tab:blue"),("music","tab:red"),("drums","k")):
        y,_=sf.read(f"{stems}/{b}_{name}.wav",start=int(t0*SR),stop=int(t1*SR))
        r=db(librosa.feature.rms(y=y,frame_length=640,hop_length=HOP)[0]); t=t0+np.arange(len(r))*0.01
        a.plot(t,r,color=c,lw=0.7 if name!="drums" else 0.4,alpha=0.8 if name!="drums" else 0.4,label=name)
    a.set_ylim(-75,0); a.set_xlim(t0,t1); a.set_xticks(np.arange(np.floor(t0),t1+0.01,0.5)); a.tick_params(labelsize=6); a.grid(alpha=0.3)
    a.set_title(f"{b} {int(t0//60)}:{t0%60:04.1f}",fontsize=8,loc="left")
ax.flat[0].legend(fontsize=6) if hasattr(ax,'flat') else None
plt.tight_layout(); plt.savefig(out,dpi=75)
