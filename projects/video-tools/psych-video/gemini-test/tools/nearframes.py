"""Make a labelled sheet of the scene frames nearest given times, to spot-check Gemini claims.
Usage: nearframes.py <refs/slug dir> <out.jpg> mm:ss [mm:ss ...]  (30 Nov 2026)"""
import sys, os, bisect
from PIL import Image, ImageDraw
d, out, *ts = sys.argv[1:]
starts=[0.0]+[float(x) for x in open(os.path.join(d,'scene-times-sec.txt')).read().split()]
have={int(f[1:6]):f for f in os.listdir(os.path.join(d,'frames-scene')) if f.endswith('.jpg')}
tiles=[]
for t in ts:
    m,s=t.split(':'); sec=int(m)*60+float(s)
    # scene n (1-based) starts at starts[n-1]
    cands=sorted(have, key=lambda n: abs(starts[min(n-1,len(starts)-1)]-sec))[:2]
    for n in sorted(cands):
        st=starts[min(n-1,len(starts)-1)]
        im=Image.open(os.path.join(d,'frames-scene',have[n])).convert('RGB'); im.thumbnail((480,270))
        c=Image.new('RGB',(480,300),'black'); c.paste(im,(0,0))
        ImageDraw.Draw(c).text((5,275),f"claim {t} | scene {n} starts {int(st//60)}:{st%60:04.1f}",fill='yellow')
        tiles.append(c)
cols=4; rows=(len(tiles)+cols-1)//cols
sheet=Image.new('RGB',(480*cols,300*rows),'gray')
for i,c in enumerate(tiles): sheet.paste(c,((i%cols)*480,(i//cols)*300))
sheet.save(out,quality=80); print(out,len(tiles))
