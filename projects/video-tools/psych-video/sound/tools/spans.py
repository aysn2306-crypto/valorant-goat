import sys,json,numpy as np,soundfile as sf,librosa,re
sys.path.insert(0,'/mnt/project-files/psych-video/sound/tools')
from analyse import captions
s,cap=sys.argv[1],sys.argv[2]
m,_=sf.read(f'work/stems/{s}_music.wav'); v,_=sf.read(f'work/stems/{s}_voice.wav')
db=lambda x:20*np.log10(np.maximum(librosa.feature.rms(y=x,frame_length=8000,hop_length=8000)[0],1e-6))
md,vd=db(m),db(v)  # 0.5 s frames
on=md>float(sys.argv[3]) if len(sys.argv)>3 else md>-45
C=captions(cap) if cap!='-' else []
i=0;n=len(on)
while i<n:
    j=i
    while j<n and on[j]==on[i]: j+=1
    if (j-i)*0.5>=6:
        a,b=i*0.5,j*0.5
        w=" / ".join(l for t,l in C if a-2<=t<=a+6)[:160]
        print(f"{'MUSIC' if on[i] else '-----'} {int(a//60)}:{a%60:04.1f}-{int(b//60)}:{b%60:04.1f} ({b-a:.0f}s) mus {np.median(md[i:j]):.0f} voice {np.median(vd[i:j]):.0f} | {w}")
    i=j
