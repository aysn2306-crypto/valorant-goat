import sys,json,glob,numpy as np,soundfile as sf,librosa
s=sys.argv[1]; d=json.load(open(f'/mnt/project-files/psych-video/sound/study-3dec/data/{s}.json'))
def load(k):
    y,sr=sf.read(glob.glob(f'{s}/*({k})*.wav')[0],always_2d=True); return y.mean(1),sr
v,sr=load('Vocals'); n=load('Drums')[0]+load('Bass')[0]+load('Other')[0]
out=[]
for e in d['effects']:
    if not e['clear'] or e['in_clip'] or e['kind'] in ('music entry','beat (music)'): continue
    a=int((e['t']-.05)*sr); b=int((e['t']+e['dur']+.1)*sr)
    ev=librosa.feature.rms(y=v[a:b],frame_length=512,hop_length=128)[0]; en=librosa.feature.rms(y=n[a:b],frame_length=512,hop_length=128)[0]
    k=min(len(ev),len(en)); c=float(np.corrcoef(ev[:k],en[:k])[0,1]) if k>3 and ev.std()>0 and en.std()>0 else 0
    e['voice_corr']=round(c,2); out.append(c)
json.dump(d,open(f'/mnt/project-files/psych-video/sound/study-3dec/data/{s}.json','w'),indent=1)
out=np.array(out); print(s,len(out),'corr>0.7 (likely voice bleed):',int((out>.7).sum()),'median',round(float(np.median(out)),2))
