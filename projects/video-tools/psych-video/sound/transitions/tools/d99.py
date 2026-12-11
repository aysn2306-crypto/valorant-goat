import json, numpy as np, soundfile as sf, pyloudnorm as pyln, sys
d=json.load(open('/mnt/project-files/psych-video/draft-v9/render/timeline-9.9.json')); S=d['segs']
y,sr=sf.read('/tmp/w/in/d99.wav'); meter=pyln.Meter(sr)
def lufs(a,b):
    a=max(0,a); seg=y[int(a*sr):int(b*sr)]
    try: return meter.integrated_loudness(seg)
    except: return float('nan')
def mom(t):  # momentary 400ms
    return lufs(t-0.2,t+0.2)
def ts(s): return '%d:%05.2f'%(s//60,s%60)
print('integrated',round(meter.integrated_loudness(y),1))
for i,s in enumerate(S):
    if not (s['kind']=='clip' or 'clipAudio' in s): continue
    nx=S[i+1] if i+1<len(S) else {}
    if nx.get('kind')=='clip': continue
    st=s['from']/30; e=(s['from']+s['dur'])/30
    # clip body loudness = from clip start of the run
    j=i
    while j>0 and S[j-1].get('kind')=='clip': j-=1
    cs=S[j]['from']/30
    print(f"{s['id']:6s} clip {ts(cs)}-{ts(e)} body {lufs(cs,e):6.1f} last2s {lufs(e-2,e):6.1f} | next {nx.get('id')} first3s {lufs(e,e+3):6.1f} 3-10s {lufs(e+3,e+10):6.1f} | mom -0.6 {mom(e-0.6):6.1f} +0.3 {mom(e+0.3):6.1f}")
