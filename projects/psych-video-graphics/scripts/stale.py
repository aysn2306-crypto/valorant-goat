"""stale.py clip... : find render-glitch frames: a frame (or a block of it) that differs from BOTH neighbours while the
neighbours agree with each other (an element missing/flashing for 1 frame), at 16x9 blocks."""
import sys, subprocess, numpy as np
W,H,GX,GY=384,216,16,9
def frames(p):
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',p,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,H,W).astype(np.float32)
def blocks(d): return d.reshape(GY,H//GY,GX,W//GX).mean(axis=(1,3))
for p in sys.argv[1:]:
    A=frames(p); bad=[]
    for i in range(1,len(A)-1):
        a=blocks(np.abs(A[i]-A[i-1])); b=blocks(np.abs(A[i+1]-A[i])); c=blocks(np.abs(A[i+1]-A[i-1]))
        m=(a>4)&(b>4)&(c<0.35*np.minimum(a,b))
        d1=np.abs(A[i]-A[i-1]).mean()
        back=min(np.abs(A[i]-A[i-k]).mean() for k in (2,3)) if i>=3 else 99
        if m.any() or (d1>0.3 and back<0.35*d1 and np.abs(A[i+1]-A[i-1]).mean()<0.8*d1): bad.append(i)
    print(p.split('/')[-1], len(A), 'GLITCH' if bad else 'ok', bad[:30])
