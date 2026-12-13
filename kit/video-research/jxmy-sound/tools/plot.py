import sys, csv, numpy as np, soundfile as sf, librosa, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
SR=16000;HOP=320
def db(x): return 20*np.log10(np.maximum(x,1e-6))
stems, man, out = sys.argv[1], sys.argv[2], sys.argv[3]
for b in sys.argv[4:]:
    v,_=sf.read(f"{stems}/{b}_voice.wav"); m,_=sf.read(f"{stems}/{b}_music.wav")
    vd=db(librosa.feature.rms(y=v,frame_length=1024,hop_length=HOP)[0]); md=db(librosa.feature.rms(y=m,frame_length=1024,hop_length=HOP)[0])
    t=np.arange(len(md))*0.02; spans=[]
    for r in csv.DictReader(open(man)):
        if r['video_id']==b:
            f=lambda s: int(s[:2])*60+float(s[3:])
            spans.append((f(r['start']),f(r['end']),r['graph']+' '+r['what'][:28]))
    rows=int(np.ceil(t[-1]/120)); fig,ax=plt.subplots(rows,1,figsize=(22,2.2*rows))
    for i in range(rows):
        a=ax[i]; s=slice(i*6000,(i+1)*6000)
        a.plot(t[s],vd[s],color='tab:blue',lw=0.4,alpha=0.6); a.plot(t[s],md[s],color='tab:red',lw=0.6)
        for g0,g1,l in spans:
            if g1>i*120 and g0<(i+1)*120: a.axvspan(g0,g1,color='green',alpha=0.12); a.text(max(g0,i*120),-8,l,fontsize=7)
        a.set_xlim(i*120,(i+1)*120); a.set_ylim(-75,0); a.set_xticks(np.arange(i*120,(i+1)*120+1,5)); a.tick_params(labelsize=6); a.grid(alpha=0.3)
    plt.tight_layout(); plt.savefig(f"{out}/{b}_timeline.png",dpi=70); plt.close()
