import wave,numpy as np,sys
def load(p):
    w=wave.open(p);sr=w.getframerate();return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.,sr
for p in sys.argv[1:]:
    x,sr=load(p);x=x[::3];sr//=3  # 16k
    N=int(0.04*sr);hop=int(0.01*sr);f0=[]
    lv=[]
    for a in range(0,len(x)-N,hop):
        s=x[a:a+N]-x[a:a+N].mean();e=np.sqrt((s**2).mean())
        if e<10**(-40/20):continue
        ac=np.correlate(s,s,'full')[N-1:];ac/=ac[0]+1e-12
        lo,hi=int(sr/400),int(sr/70);k=lo+np.argmax(ac[lo:hi])
        if ac[k]>0.5: f0.append(sr/k)
    f0=np.array(f0);st=12*np.log2(f0/np.median(f0))
    st=st[np.abs(st)<9];print(f"IQR {np.percentile(st,75)-np.percentile(st,25):4.1f} st  "+f"{p.split('/')[-1][:28]:30s} median {np.median(f0):5.0f} Hz  spread p10-p90 {np.percentile(st,90)-np.percentile(st,10):4.1f} semitones  std {st.std():4.2f}  n={len(f0)}")
