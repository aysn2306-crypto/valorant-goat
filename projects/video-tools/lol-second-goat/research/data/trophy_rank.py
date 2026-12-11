import pandas as pd, numpy as np, re, sys
sys.path.insert(0,'/tmp/claude-0'); 
exec(open('/tmp/claude-0/v10.py').read().split("# test 2")[0].replace("print(","(lambda *a,**k:None)("))
t=pd.read_csv('data/csv/title_credits.csv')
def reg(p):
    p=str(p)
    for k,v in [('LCK','LCK'),('Champions','LCK'),('LPL','LPL'),('Tencent','LPL'),('LEC','LEC'),('EU LCS','LEC'),('LCS','LCS'),('LMS','LMS')]:
        if p.startswith(k) or k in p.split('/')[0]: return v
    return 'other'
t['reg']=t.page.map(reg)
ours={'worlds':100,'msi':50,'first_stand':25,'msc':15}
derived={'worlds':100,'msi':73,'first_stand':80,'msc':15}
dom_derived={'LCK':41,'LPL':49,'LEC':27,'LCS':23,'LMS':20,'other':20}
def trophies(mode):
    f=np.ones(len(t))
    for i,(tr,rg) in enumerate(zip(t.tier,t.reg)):
        if tr in ours:
            d=derived if mode=='derived' else {k:(ours[k]+derived[k])/2 for k in ours}
            f[i]=d[tr]/ours[tr] if mode!='ours' else 1
        elif tr=='domestic' and mode!='ours':
            # ours already = 20 x region strength (~1 for LCK/LPL); derived replaces with region value
            dv=dom_derived.get(rg,20)/20
            f[i]=dv if mode=='derived' else (1+dv)/2
    p=(t.pts*f).groupby(t.Link).sum().reindex(full.index).fillna(0)
    return p/p.max()*100
for mode in ['ours','half','derived']:
    full['c_trophies']=trophies(mode)
    s=score(full,W10).sort_values(ascending=False)
    nm=full.name
    print(mode, [(nm[l],round(v,1)) for l,v in s.head(10).items()])
