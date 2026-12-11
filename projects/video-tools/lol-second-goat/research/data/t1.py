import sys, pandas as pd, numpy as np
from sklearn.linear_model import LogisticRegression
sys.path.insert(0,'scoring'); import validate
c=validate.table(); c['year']=c.First.str[:4].astype(int)
ps=pd.read_csv('/tmp/claude-0/rapm_seasons.csv')[['Link','year','r']]
c=c.merge(ps,on=['Link','year'],how='left')
c=c[c.year>=2016].copy(); print('coverage', c.r.notna().mean().round(3))
c['f_rapm']=c.groupby('Page').r.transform(lambda x:(x-x.mean())/(x.std() or 1)).fillna(0)
F=['f_'+f for f in validate.FEATS]+['f_wr']
tr,te=c[c.year<=2021].copy(),c[c.year>=2022].copy()
def fit(cols,name):
    m=LogisticRegression(C=0.5,max_iter=3000).fit(tr[cols],(tr.pts>0).astype(int)); te[name]=m.decision_function(te[cols]); return m
fit(F,'m_v9'); m=fit(F+['f_rapm'],'m_v10'); te['m_rapm']=te.f_rapm; te['m_win']=te.f_wr
for k in ['m_win','m_rapm','m_v9','m_v10']:
    r=validate.evaluate(te,k); print(k, {x:round(r[x],3) for x in ['first_team_hit','all_pro_overlap','spearman','mvp_in_top3']}, r['role_slots'])
print('rapm coef', round(m.coef_[0][-1],2), 'wr coef', round(m.coef_[0][-2],2))
