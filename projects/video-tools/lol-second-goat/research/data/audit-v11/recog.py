import pandas as pd, numpy as np, sys, yaml
sys.path.insert(0,'scoring'); import score
P=pd.read_csv('/tmp/claude-0/audit/base_scores.csv',index_col=0)
t,s=pd.read_pickle('data/raw/loaded.pkl')
pool=P.index
a=pd.read_csv('data/csv/individual_achievements.csv',dtype=str).fillna('')
a["Link"]=[score.redirect(l) for l in a.Player]
MAJOR=a.OverviewPage.str.match(r'^(LCK|LPL|LEC|LCS|EU LCS|NA LCS|Champions|LMS|LTA North)/')
tier={"All Pro Team":3,"1st All-Pro Team":3,"2nd All Pro Team":2,"2nd All-Pro Team":2,"3rd All Pro Team":1,"3rd All-Pro Team":1}
def rec(a, best=None):
    ap=a[a.Display.isin(tier)].assign(pts=lambda d:d.Display.map(tier))
    covered=set(ap.OverviewPage)
    mv=a[a.Display.isin(["Most Valuable Player","Player of the Split","Regular Season MVP","MVP"])].assign(pts=3)
    pts=pd.concat([ap.groupby(["OverviewPage","Link"]).pts.max().reset_index(),mv[["OverviewPage","Link","pts"]]])
    pts['year']=pts.OverviewPage.str.extract(r'(20\d\d)')[0].astype(int)
    pl=s[s.Page.isin(covered)&s.Link.isin(pool)][['Link','Page','year']].drop_duplicates()
    if best:
        # best N covered years: per year pts and splits, keep the N years with most points
        py=pts.groupby(['Link','year']).pts.sum()
        sy=pl.groupby(['Link','year']).Page.nunique()
        yy=pd.concat([py.rename('p'),sy.rename('n')],axis=1).fillna(0).reset_index()
        yy=yy[yy.Link.isin(pool)]
        def f(d):
            d=d.sort_values('p',ascending=False).head(best)
            return pd.Series({'tot':d.p.sum(),'n':d.n.sum()})
        g=yy.groupby('Link').apply(f,include_groups=False)
        tot=g.tot.reindex(pool).fillna(0); played=g.n.reindex(pool).fillna(0)
    else:
        tot=pts.groupby('Link').pts.sum().reindex(pool).fillna(0)
        played=pl.groupby('Link').Page.nunique().reindex(pool).fillna(0)
    rate=tot/(played+2); rate[played==0]=np.nan
    return rate.fillna(rate.median())
pc=score.percentile
W=pd.Series(yaml.safe_load(open('config/weights.yaml'))['pillars'],dtype=float)
def rescore(r,label):
    C=P[['c_'+k for k in W.index]].copy(); C.columns=W.index
    C['intangibles']=pc(pc(r)+P.c_team_lift)
    sc=(C*W).sum(axis=1)/W.sum()
    rk=sc.rank(ascending=False).astype(int); irk=C.intangibles.rank(ascending=False,method='min').astype(int)
    print(label, '| Faker recog-rank', irk['Faker'], 'intang', round(C.intangibles['Faker'],1))
    top=sc.sort_values(ascending=False).head(10)
    print('  ', ', '.join(f"{P.name[l]} {v:.1f}" for l,v in top.items()))
    return C.intangibles
base=rescore(P.recognition_raw,'live')
b1=rescore(rec(a),'live recomputed')
b2=rescore(rec(a[MAJOR]),'major leagues only (drop LCK CL / LTA South)')
b3=rescore(rec(a[MAJOR],best=3),'major only + best 3 years')
x=pd.DataFrame({'name':P.name,'live':base.round(0),'best3':b3.round(0)})
x['d']=x.best3-x.live
print(x.sort_values('d').head(8).to_string()); print(x.sort_values('d').tail(8).to_string())
