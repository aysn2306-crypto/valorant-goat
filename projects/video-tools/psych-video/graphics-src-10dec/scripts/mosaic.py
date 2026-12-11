import subprocess,numpy as np,sys
F=sys.argv[1]; W,H=192,108
raw=subprocess.run(['ffmpeg','-v','error','-i',F,'-vf',f'scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W).astype(float)
bad=[]
for i,f in enumerate(fr):
    a=f[0:38,0:78]; b=f[38:76,0:78]; c=f[0:38,78:156]
    if a.std()>8 and np.abs(a-b).mean()<4 and np.abs(a-c).mean()<4: bad.append(i)
print(len(fr), len(bad), bad[:80])
