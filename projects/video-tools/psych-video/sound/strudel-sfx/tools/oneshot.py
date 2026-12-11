# cut one complete sound (silence to silence) out of a looped render, peak-normalise, 48 kHz stereo wav
import sys,numpy as np,soundfile as sf,librosa
src,dst,peak_db=sys.argv[1],sys.argv[2],float(sys.argv[3]); L=float(sys.argv[4]) if len(sys.argv)>4 else None
y,sr=sf.read(src,always_2d=True); m=np.abs(y).max(1)
hop=int(sr*.005); env=np.array([m[i:i+hop].max() for i in range(0,len(m),hop)]); db=20*np.log10(np.maximum(env,1e-9))
on=db>-75
# find runs of sound separated by >=0.25 s silence
runs=[];i=0
while i<len(on):
    if on[i]:
        j=i;gap=0
        while j<len(on) and gap<50: gap=0 if on[j] else gap+1; j+=1
        runs.append((i,j-gap)); i=j
    else: i+=1
# pick a complete run (not touching the file edges) with the biggest peak
full=[r for r in runs if r[0]>5 and r[1]<len(on)-5] or runs
a,b=max(full,key=lambda r:db[r[0]:r[1]].max())
if L:
    # first onset that follows a quiet stretch (level 40 dB under the file's peak for 0.2 s+)
    q=db<db.max()-40; a=None
    for k in range(40,len(db)):
        if not q[k] and q[k-40:k].all(): a=k; break
    b=a+int(L/.005)
seg=y[max(0,a*hop-int(sr*.01)):b*hop+int(sr*.05)]
seg=seg*(10**(peak_db/20)/np.abs(seg).max())
fade=int(sr*(.25 if L else .01)); seg[-fade:]*=np.linspace(1,0,fade)[:,None]
seg=librosa.resample(seg.T,orig_sr=sr,target_sr=48000).T
sf.write(dst,seg,48000,subtype='PCM_16'); print(dst,round(len(seg)/48000,2),'s')
