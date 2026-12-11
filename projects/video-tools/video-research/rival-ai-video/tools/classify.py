import sys,glob
from PIL import Image
import numpy as np
res=[]
for f in sorted(glob.glob(sys.argv[1]+'/sheet-*.jpg')):
    im=np.asarray(Image.open(f).convert('RGB')).astype(float)
    for r in range(4):
        for c in range(5):
            t=im[r*180+25:(r+1)*180-30, c*320:(c+1)*320]
            if t.mean()<8: continue
            R,G,B=t[...,0].mean(),t[...,1].mean(),t[...,2].mean()
            sd=t.std()
            if t.mean()>150: k='page'
            elif B>G+8 and B>R+8 and t.mean()<70: k='graphic'
            else: k='footage'
            res.append(k)
import collections
c=collections.Counter(res); n=len(res)
print(n, {k:f"{v} ({100*v/n:.0f}%)" for k,v in c.items()})
