import sys,json,numpy as np,soundfile as sf,librosa
from scipy.ndimage import median_filter
SR=16000;HOP=160
def db(x): return 20*np.log10(np.maximum(x,1e-6))
res={}
for vid in sys.argv[1:]:
    m,_=sf.read(f"stems/{vid}_music.wav"); md=db(librosa.feature.rms(y=m,frame_length=640,hop_length=HOP)[0])
    base=median_filter(md,size=401)  # 4 s median
    hot=(md>base+9)&(md>-38)
    ev=[];i=0
    while i<len(hot):
        if hot[i]:
            j=i
            while j<len(hot) and (hot[j] or (j+5<len(hot) and hot[j:j+5].any())): j+=1
            d=(j-i)/100
            if 0.05<=d<=3.0:
                seg=m[i*HOP:j*HOP]; cen=float(librosa.feature.spectral_centroid(y=seg,sr=SR).mean())
                pk=float(md[i:j].max()); 
                # rising (whoosh/riser) vs hit: where is the peak
                pos=(int(np.argmax(md[i:j])))/(max(1,j-i))
                ev.append(dict(t=round(i/100,2),dur=round(d,2),peak_db=round(pk,1),above=round(float(pk-base[i]),1),centroid=int(cen),peak_pos=round(pos,2)))
            i=j
        else: i+=1
    res[vid]=ev
    L=len(md)/100/60
    print(vid, len(ev), "events", round(len(ev)/L,1),"/min", "median dur",np.median([e['dur'] for e in ev]) if ev else None)
json.dump(res,open("sfx.json","w"),indent=0)
