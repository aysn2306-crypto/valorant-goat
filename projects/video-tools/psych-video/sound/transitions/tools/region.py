import sys,numpy as np,librosa,re
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
slug,vp,mp,cap,out=sys.argv[1:6]; regs=sys.argv[6:]
SR=16000;HOP=160;FPS=100
v=librosa.load(vp,sr=SR)[0]; m=librosa.load(mp,sr=SR)[0]
db=lambda a:20*np.log10(np.maximum(a,1e-6))
rv=db(librosa.feature.rms(y=v,frame_length=640,hop_length=HOP)[0]); rm=db(librosa.feature.rms(y=m,frame_length=640,hop_length=HOP)[0])
lab=open(f'/tmp/w/an/{slug}_lab.txt').read() if True else ''
caps=[]
for l in open(cap,errors='ignore'):
    mm=re.match(r'\[(\d+):(\d+\.?\d*)\]\s*(.*)',l)
    if mm: caps.append((int(mm[1])*60+float(mm[2]),mm[3]))
fig,axs=plt.subplots(len(regs),1,figsize=(16,2.6*len(regs)))
axs=np.atleast_1d(axs)
for ax,r in zip(axs,regs):
    a,b=[float(x) for x in r.split('-')]
    i,j=int(a*FPS),int(b*FPS); t=np.arange(i,j)/FPS
    ax.plot(t,rv[i:j],lw=.5,label='voice'); ax.plot(t,rm[i:j],lw=.5,color='r',label='music/other')
    for k in range(int(a*2),int(b*2)):
        if k<len(lab) and lab[k]=='C': ax.axvspan(k/2,k/2+.5,color='orange',alpha=.15)
    for (ct,cl) in caps:
        if a<=ct<=b: ax.text(ct,-5,cl[:28],fontsize=5,rotation=0,va='top')
    ax.set_ylim(-80,0); ax.set_xlim(a,b); ax.grid(alpha=.3)
    ax.set_xticks(np.arange(int(a),int(b)+1,1)); ax.tick_params(labelsize=5)
    ax.set_title(f'{slug} {int(a//60)}:{a%60:04.1f}-{int(b//60)}:{b%60:04.1f}',fontsize=7)
fig.tight_layout(); fig.savefig(out,dpi=80)
