import sys, subprocess, numpy as np
def load(p, sr=11025):
    raw = subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw, np.float32), sr
W=float(sys.argv[1])
for p in sys.argv[2:]:
    x, sr = load(p); w=int(W*sr); n=len(x)//w
    print("==",p,"dur %.1f"%(len(x)/sr))
    row=[]
    for i in range(n):
        seg=x[i*w:(i+1)*w]
        r=20*np.log10(np.sqrt(np.mean(seg**2))+1e-9)
        S=np.abs(np.fft.rfft(seg))**2; f=np.fft.rfftfreq(len(seg),1/sr)
        lo=10*np.log10(S[(f>30)&(f<120)].sum()+1e-12)-10*np.log10(S.sum()+1e-12)
        row.append(f"{i*W:5.0f}:{r:5.1f}{'B' if lo>-6 else ('b' if lo>-12 else '.')}")
    for k in range(0,len(row),10): print(" ".join(row[k:k+10]))
