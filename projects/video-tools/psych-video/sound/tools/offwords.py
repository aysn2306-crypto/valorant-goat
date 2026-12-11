import sys, numpy as np, soundfile as sf, librosa
sys.path.insert(0,'/mnt/project-files/psych-video/sound/tools')
from analyse import captions
def db(x): return 20*np.log10(np.maximum(librosa.feature.rms(y=x, frame_length=8000, hop_length=8000)[0], 1e-6))
s,cap=sys.argv[1:3]; C=captions(cap)
m,_=sf.read(f"work/stems/{s}_music.wav"); v,_=sf.read(f"work/stems/{s}_voice.wav"); md,vd=db(m),db(v); n=min(len(md),len(vd)); md,vd=md[:n],vd[:n]
von=vd>np.percentile(vd,90)-20; bed=md>-45
def runs(mask,minlen):
    i=0;o=[]
    while i<n:
        if mask[i]:
            j=i
            while j<n and mask[j]: j+=1
            if (j-i)*0.5>=minlen:o.append((i*0.5,j*0.5))
            i=j
        else:i+=1
    return o
for tag,mask,ml in (("OFF",von&~bed,6),("ALONE",bed&~von,3)):
    for a,b in runs(mask,ml):
        before=" ".join(l for t,l in C if a-5<=t<a)[-90:]; during=" ".join(l for t,l in C if a<=t<b+2)[:150]
        print(f"{tag} {int(a//60)}:{a%60:04.1f} {b-a:.0f}s | before: {before} || {during}")
