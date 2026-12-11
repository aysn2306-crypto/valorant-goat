import re,sys,json
f,dur=sys.argv[1],float(sys.argv[2])
ts=[];sc=[];cur=None
for l in open(f):
    m=re.search(r'pts_time:([\d.]+)',l)
    if m: cur=float(m.group(1))
    m=re.search(r'scene_score=([\d.]+)',l)
    if m and cur is not None: ts.append(cur);sc.append(float(m.group(1)))
out={}
for th in (0.1,0.15,0.3):
    m=[]
    for t,s in zip(ts,sc):
        if s>th and (not m or t-m[-1]>0.4): m.append(t)
    blocks=[sum(1 for c in m if b*300<=c<(b+1)*300) for b in range(int(dur//300)+1)]
    out[th]=(len(m),round(dur/max(1,len(m)),1),blocks)
    print(f,th,'cuts',len(m),'avg shot s',round(dur/max(1,len(m)),1),'per 5min',blocks)
    if th==0.15: json.dump(m,open(f+'.cuts015.json','w'))
