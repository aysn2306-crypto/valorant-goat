import wave,numpy as np,sys
def load(p):
    w=wave.open(p);sr=w.getframerate();return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.,sr
x,sr=load('ay/B3min.wav')
def bandlev(seg,lo,hi):
    h=np.hanning(len(seg));S=np.abs(np.fft.rfft(seg*h))**2;f=np.fft.rfftfreq(len(seg),1/sr);return 10*np.log10(S[(f>=lo)&(f<hi)].sum()+1e-12)
# plosive check: max ratio (20-150Hz minus 300-3k) in 40ms windows around each Gemini time +-1.5s, vs the take's 99th pct
win=int(0.04*sr);hop=int(0.01*sr)
r=[]
for a in range(0,len(x)-win,hop):
    s=x[a:a+win]
    if np.sqrt((s**2).mean())<10**(-45/20): r.append(-99);continue
    r.append(bandlev(s,20,150)-bandlev(s,300,3000))
r=np.array(r);valid=r[r>-99]
print('low-vs-mid ratio: median %.1f, p99 %.1f, max %.1f'%(np.median(valid),np.percentile(valid,99),valid.max()))
for t in [5,15,21,69,88,146, 76.1,100.3]:
    i0=int((t-1.5)/0.01);i1=int((t+1.5)/0.01);m=r[i0:i1].max();k=r[i0:i1].argmax()
    print(f'Gemini plosive {t:6.1f}s: max ratio {m:5.1f} at {(i0+k)*0.01:6.2f}s')
