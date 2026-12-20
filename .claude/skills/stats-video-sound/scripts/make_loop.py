# 7a: repeat 32 beats (8 bars at 112 bpm) once, seam under the Galio casters (ducked), so pass 1 of part 7 reaches the
# C5 hard cut still in the groove. Sample-accurate jump; 60 ms linear crossfade (the two sides are the same bars).
import sys, subprocess, numpy as np
src, out, a, L0 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
sr = 48000
x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)
m = x.mean(1); W = int(1.0*sr); ia = int(a*sr)
A = m[ia-W:ia+W]; best = None
for d in range(int((L0-0.006)*sr), int((L0+0.006)*sr)):
    B = m[ia-d-W:ia-d+W]; c = float(A@B/np.sqrt((A@A)*(B@B)))
    if best is None or c > best[0]: best = (c, d)
c, d = best; ib = ia - d
print(f"seam at {a:.3f} s -> back to {ib/sr:.5f} s, jump {d/sr:.5f} s ({d} samples), corr {c:.3f}")
F = int(0.06*sr); r = np.linspace(0,1,F)[:,None]
y = np.concatenate([x[:ia], x[ia:ia+F]*(1-r) + x[ib:ib+F]*r, x[ib+F:]])
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(sr),"-ac","2","-i","-","-c:a","libmp3lame","-b:a","320k",out],input=y.astype(np.float32).tobytes(),check=True)
print("wrote", out, f"{len(y)/sr:.3f} s (was {len(x)/sr:.3f})")
