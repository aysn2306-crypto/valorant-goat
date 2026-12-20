# find best loop seam: jump from a (song s) back/forward to b=a-L, maximise waveform correlation around both points
import sys, subprocess, numpy as np
p=sys.argv[1]; a0=float(sys.argv[2]); a1=float(sys.argv[3]); L0=float(sys.argv[4]); L1=float(sys.argv[5])
sr=8000
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32)
W=int(1.5*sr)
def win(t): i=int(t*sr); return x[i-W:i+W]
best=[]
for a in np.arange(a0,a1,0.25):
    A=win(a); A=A-A.mean()
    for L in np.arange(L0,L1,1/sr*4):
        b=a-L; B=win(b)
        if len(B)<2*W: continue
        B=B-B.mean(); c=float(A@B/np.sqrt((A@A)*(B@B))+1e-12)
        best.append((c,a,L))
best.sort(reverse=True)
for c,a,L in best[:8]: print(f"corr {c:.3f}  from {a:.2f}  to {a-L:.4f}  L {L:.4f}")
