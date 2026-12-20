# harmonic self-similarity at beat-multiple lags (does the chord loop repeat every N beats?)
import sys, subprocess, numpy as np
p=sys.argv[1]; bpm=float(sys.argv[2]); a0=float(sys.argv[3]); a1=float(sys.argv[4])
sr=11025
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32)
beat=60/bpm; hop=beat/2; n=4096
def chroma(t):
    i=int(t*sr); seg=x[i:i+n]*np.hanning(n); S=np.abs(np.fft.rfft(seg)); f=np.fft.rfftfreq(n,1/sr)
    m=(f>80)&(f<2000); pc=np.round(12*np.log2(f[m]/440))%12; c=np.zeros(12)
    np.add.at(c,pc.astype(int),S[m]**2); return c/ (np.linalg.norm(c)+1e-9)
ts=np.arange(a0,a1,hop); C=np.array([chroma(t) for t in ts])
for lagb in [4,8,12,16,24,32,48,64]:
    k=int(lagb*beat/hop); sims=[C[i]@C[i+k] for i in range(len(C)-k)]
    print(f"lag {lagb:3d} beats ({lagb*beat:6.2f}s): chroma sim {np.mean(sims):.3f}")
