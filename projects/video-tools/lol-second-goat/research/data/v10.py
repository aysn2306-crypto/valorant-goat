import pandas as pd, numpy as np
from scipy.stats import spearmanr
def lin(x):
    med,top=x.median(),x.max(); return (50+50*(x-med)/(top-med)).clip(lower=0)
def impact(seasons, links, first_year):
    ps=pd.read_csv(seasons); ps=ps[ps.G>=10]
    out={}
    for l,dd in ps.groupby('Link'):
        r=dd.r.sort_values(ascending=False)
        pre2016 = first_year.get(l,2016) < 2016
        n=min(5,len(r)) if pre2016 else 5
        out[l]=r.head(n).sum()/n
    return lin(pd.Series(out).reindex(links).fillna(0))
P9=['c_trophies','c_big_stage_clutch','c_skill','c_longevity','c_carry_pillar','c_intangibles']
W9=dict(zip(P9,[40,14,22,9,8,7]))
W10=dict(c_trophies=40,c_big_stage_clutch=14,c_skill=18,c_impact=12,c_longevity=9,c_intangibles=7)
def build(f,seasons):
    d=pd.read_csv(f).set_index('Link')
    fy=d.years.str[:4].astype(int).to_dict()
    d['c_impact']=impact(seasons,d.index,fy)
    return d
def score(d,W): return sum(d[k]*v for k,v in W.items())/sum(W.values())
full=build('/tmp/claude-0/v9_full.csv','/tmp/claude-0/rapm_seasons.csv')
full['v9']=score(full,W9); full['v10']=score(full,W10)
a=full.sort_values('v9',ascending=False); b=full.sort_values('v10',ascending=False)
print('v9 top12 ', [(n,round(s,1)) for n,s in zip(a.name.head(12),a.v9.head(12))])
print('v10 top12', [(n,round(s,1)) for n,s in zip(b.name.head(12),b.v10.head(12))])
full['r9']=full.v9.rank(ascending=False); full['r10']=full.v10.rank(ascending=False)
mv=full.assign(dr=full.r9-full.r10)[full.r9<=40].sort_values('dr'); print('movers', mv[['name','r9','r10']].head(4).values.tolist(), mv[['name','r9','r10']].tail(5).values.tolist())
print(full[full.name.isin(['Faker','Bengi','Uzi','Ruler','Chovy'])][['name','c_impact','r9','r10']].round(1).to_string())
print('impact top10', full.sort_values('c_impact',ascending=False).name.head(10).tolist())
print('corr impact vs others', full[P9+['c_impact']].corr(method='spearman')['c_impact'].round(2).to_dict())
# test 2: expert list 2021
cut=build('/tmp/claude-0/cut2021.csv','/tmp/claude-0/rapm_seasons_2021.csv').set_index('name')
lst=['Faker','Rookie','Mata','Deft','Uzi','ShowMaker','Canyon','Doinb','TheShy','Xiaohu','Ming','GorillA','Bengi','Perkz','Score','Smeb','Meiko','PraY','Scout','Imp']
def ev(W):
    s=score(cut,W); rho=spearmanr([s[p] for p in lst],-np.arange(20)).statistic
    return round(rho,3), len(set(s.sort_values(ascending=False).index[:20])&set(lst))
print('expert list v9',ev(W9),'v10',ev(W10))
# test 3 stability
rng=np.random.default_rng(1)
for nm,W in [('v9',W9),('v10',W10)]:
    k=list(W); w=np.array([W[x] for x in k],float); f=s2={}
    c1={};c2={}
    for _ in range(1000):
        ww=w*rng.uniform(0.7,1.3,len(w)); s=full[k].values@ww/ww.sum(); o=full.name.values[np.argsort(-s)]
        c1[o[0]]=c1.get(o[0],0)+1; c2[o[1]]=c2.get(o[1],0)+1
    print(nm,'#1',c1,'#2',c2)
full[['name','role','v9','v10','c_impact','r9','r10']].sort_values('v10',ascending=False).to_csv('/mnt/project-files/lol-second-goat/research/data/v10_candidate_scores.csv')
