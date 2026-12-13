import json,sys,numpy as np,soundfile as sf,librosa
SR=16000;HOP=160
def db(x): return 20*np.log10(np.maximum(x,1e-6))
ev=json.load(open(sys.argv[1])); out=[]
cache={}
for vid,t,typ,what in ev:
    if vid not in cache:
        m,_=sf.read(f"stems/{vid}_music.wav"); v,_=sf.read(f"stems/{vid}_voice.wav")
        cache[vid]=(m,v,db(librosa.feature.rms(y=m,frame_length=640,hop_length=HOP)[0]),db(librosa.feature.rms(y=v,frame_length=640,hop_length=HOP)[0]))
    m,v,md,vd=cache[vid]; ms=np.convolve(md,np.ones(10)/10,'same')
    c=int(t*100)
    w=ms[c-300:c+300]; lo=c-300+int(np.argmin(w)); floor=ms[lo]
    pre=np.median(ms[lo-800:lo-300]) ; 
    # silent span: around lo, below pre-18
    a=lo
    while ms[a-1]<pre-18 and lo-a<1500: a-=1
    b=lo
    while b<len(ms)-1 and ms[b+1]<pre-18 and b-lo<1500: b+=1
    post=np.median(ms[b+300:b+800]) if b+800<len(ms) else np.nan
    fo=a
    while ms[fo-1]<pre-3 and a-fo<800: fo-=1
    fi=b
    while fi<len(ms)-1 and ms[fi+1]<post-3 and fi-b<1500: fi+=1
    def mel(x): return np.log(librosa.feature.melspectrogram(y=x,sr=SR,n_mels=40).mean(1)+1e-9)
    A=mel(m[(a-700)*HOP:(a-100)*HOP]); B=mel(m[(fi+100)*HOP:(fi+700)*HOP]) if (fi+700)*HOP<len(m) else A
    sim=float(np.corrcoef(A,B)[0,1])
    vfrac=float((vd[a:b+1]>-40).mean()) if b>a else 0
    out.append(dict(video=vid,time=f"{int(a/100//60)}:{a/100%60:05.2f}",type=typ,what=what,fade_out_s=round((a-fo)/100,2),silent_s=round((b-a)/100,2),
        fade_in_s=round((fi-b)/100,2),back_vs_before_db=round(float(post-pre),1),talking_in_silence=round(vfrac,2),same_music_after=round(sim,3)))
print(json.dumps(out,indent=0))
