import sys; sys.path.insert(0,"/mnt/project-files/psych-video/analysis/models-v2"); import base, pandas as pd, numpy as np
S=base.series()
S=S[S.intl & ~S.page.str.startswith("LCS")].copy(); S["ev"]=S.page.str.replace(r"/.*","",regex=True)
S=S.sort_values("t")
rows=[]
for ev,g in S.groupby("ev"):
    lost=set()
    for r in g.itertuples():
        wa=r.wa>r.wb
        for tm,won,p in ((r.a,wa,r.pa_series),(r.b,not wa,1-r.pa_series)):
            rows.append(dict(ev=ev,tm=tm,need=r.need,lostbefore=tm in lost,won=int(won),p=p,ko=("Knockout" in r.page or "Main Event" in r.page)))
        lost.add(r.b if wa else r.a)
D=pd.DataFrame(rows)
rng=np.random.default_rng(1)
def rep(d,lab):
    v=100*(d.won-d.p).mean()
    bs=[100*(d.won-d.p).sample(len(d),replace=True,random_state=i).mean() for i in range(1000)]
    print(lab,len(d),round(v,1),np.round(np.percentile(bs,[2.5,97.5]),1))
for lb in (True,False): rep(D[D.lostbefore==lb],f"lostbefore={lb}")
for n in (1,2,3):
  for lb in (True,False): rep(D[(D.lostbefore==lb)&(D.need==n)],f"need{n} lostbefore={lb}")
print(D.ev.min(),D.ev.max())
print("--- loss = Bo3/Bo5 only")
rows=[]
for ev,g in S.groupby("ev"):
    lost=set()
    for r in g.itertuples():
        wa=r.wa>r.wb
        for tm,won,p in ((r.a,wa,r.pa_series),(r.b,not wa,1-r.pa_series)):
            rows.append(dict(ev=ev,tm=tm,need=r.need,lostbefore=tm in lost,won=int(won),p=p))
        if r.need>=2: lost.add(r.b if wa else r.a)
D=pd.DataFrame(rows)
for lb in (True,False): rep(D[D.lostbefore==lb],f"lostbefore={lb}")
for lb in (True,False): rep(D[(D.lostbefore==lb)&(D.need>=2)],f"Bo3+ lostbefore={lb}")
W=D[D.ev.str.contains("World")]
for lb in (True,False): rep(W[W.lostbefore==lb],f"Worlds lostbefore={lb}")
