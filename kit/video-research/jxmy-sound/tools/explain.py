import numpy as np, soundfile as sf, librosa, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
D="/mnt/project-files/video-research/graphs-0.5s-jxmy-machineloling/VCIKek1f-Hs/"
def tile(prefix,t):
    starts=[(int(f[-10:-8])*60+int(f[-7:-5]),f) for f in __import__('os').listdir(D) if f.startswith(prefix)]
    s,f=max((x for x in starts if x[0]<=t),key=lambda x:x[0]); i=int(round((t-s)/0.5)); im=Image.open(D+f)
    return im.crop(((i%4)*480,(i//4)*270,(i%4)*480+480,(i//4)*270+270))
def lev(name,t0,t1):
    y,sr=sf.read(f"stems/VCIKek1f-Hs_{name}.wav",start=int(t0*16000),stop=int(t1*16000))
    r=20*np.log10(np.maximum(librosa.feature.rms(y=y,frame_length=1600,hop_length=400)[0],1e-6)); return t0+np.arange(len(r))*0.025,r
panels=[("VCIKek1f-Hs_g6","Warriors 399 wins (VCIK 10:04-10:30)",604,630,[606,610.5,612,614,617,621,626],
   [(608,611.6,"camera climbs:\nbeat KEEPS playing"),(611.7,614.5,"lands on the dot:\nCUT. '399 wins'\nsaid in silence"),(614.5,626,"beat fades back in slowly\n(~10 s) while it zooms out")]),
  ("VCIKek1f-Hs_g4","Bill Russell, 11 rings (VCIK 6:34-6:52)",394,412,[398,400.5,402.5,404.5,406.5,408.5,410.5],
   [(400,401.9,"zoom-out\nsettles"),(402,407.8,"CUT on 'and then there's Bill Russell'\n~6 s with no beat while he explains"),(407.8,412,"beat slams back,\nlouder")])]
fig=plt.figure(figsize=(16,11.5))
for k,(pre,title,t0,t1,ts,notes) in enumerate(panels):
    for j,t in enumerate(ts):
        ax=fig.add_axes([0.03+j*0.137,0.84-k*0.48,0.13,0.11]); ax.imshow(tile(pre,t)); ax.set_xticks([]);ax.set_yticks([]); ax.set_title(f"{int(t//60)}:{t%60:04.1f}",fontsize=8)
    ax=fig.add_axes([0.05,0.56-k*0.48,0.92,0.26])
    tv,v=lev("voice",t0,t1); tm,m=lev("music",t0,t1)
    ax.fill_between(tv,-80,v,color="#9cc3e6",alpha=0.6,label="his voice"); ax.plot(tm,m,color="#d62728",lw=1.6,label="backing music")
    for a,b,txt in notes:
        ax.axvspan(a,b,color="#eee" if "CUT" not in txt else "#ffe0e0",alpha=0.7,zorder=0); ax.text((a+b)/2,-8,txt,ha="center",va="top",fontsize=9)
    ax.set_ylim(-75,0); ax.set_xlim(t0,t1); ax.set_ylabel("loudness (dB)"); ax.set_title(title,loc="left",fontsize=11,fontweight="bold")
    ax.set_xticks(np.arange(t0,t1+1,2)); ax.set_xticklabels([f"{int(x//60)}:{int(x%60):02d}" for x in np.arange(t0,t1+1,2)],fontsize=8); ax.legend(loc="lower left",fontsize=8)
fig.suptitle("How Jxmy cuts the music on a camera climb (measured from 'Using Numbers...' VCIKek1f-Hs)",fontsize=13)
plt.savefig("/mnt/project-files/video-research/jxmy-sound/climb-cut-explained.png",dpi=90)
