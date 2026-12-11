import sys,wave,numpy as np
def sp(p):
    w=wave.open(p);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.
    N=4096;h=np.hanning(N);S=np.zeros(N//2+1);c=0
    for a in range(0,len(x)-N,N//2):
        s=x[a:a+N]
        if np.sqrt((s**2).mean())<10**(-40/20): continue
        S+=np.abs(np.fft.rfft(s*h))**2;c+=1
    S/=c;f=np.fft.rfftfreq(N,1/sr);return f,S
edges=[60,100,150,250,400,700,1000,1500,2500,4000,6000,8000,10000,12000,14000,16000,18000,20000]
rows=[]
for p in sys.argv[1:]:
    f,S=sp(p);ref=S[(f>=300)&(f<1000)].mean()
    rows.append([10*np.log10(S[(f>=a)&(f<b)].mean()/ref) for a,b in zip(edges,edges[1:])])
print('band'.ljust(12),*[p.split('/')[-1][:14].rjust(15) for p in sys.argv[1:]])
for i,(a,b) in enumerate(zip(edges,edges[1:])):
    print(f'{a}-{b}'.ljust(12),*[f'{r[i]:15.1f}' for r in rows])
