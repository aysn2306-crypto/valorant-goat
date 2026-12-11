"""Fit a per-region Elo offset from international games (Elo underrates gaps between regions),
then re-measure every title's difficulty with offsets applied to every opponent, and pad domestic
paths to at least 3 series (a bye earned by finishing first counts as an average series)."""
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
from scipy.optimize import minimize
sys.path.insert(0,'scoring'); import games
m=games.elo(games.team_games())
s=m.groupby('match').agg(Page=('Page','first'),A=('A','first'),B=('B','first'),Date=('Date','max'),a_w=('a_win','sum'),n=('a_win','size'),ea=('elo_a','first'),eb=('elo_b','first')).reset_index()
s['b_w']=s.n-s.a_w; s['need']=np.maximum(s.a_w,s.b_w)
INTL='World Championship|Mid-Season|First Stand|Rift Rivals|Mid-Season Cup'
def L(p):
    h=p.split('/')[0]; return {'EU LCS':'LEC','NA LCS':'LCS','Champions':'LCK','LoL Champions Korea':'LCK'}.get(h,h)
dom=s[~s.Page.str.contains(INTL)].copy(); dom['L']=dom.Page.map(L)
reg=pd.concat([dom[['A','L','Date']].rename(columns={'A':'t'}),dom[['B','L','Date']].rename(columns={'B':'t'})])
reg=reg.groupby('t').L.agg(lambda v:v.mode()[0])
g=m[m.Page.str.contains('World Championship|Mid-Season Invitational|First Stand')].copy()
g['ra']=g.A.map(reg).fillna('other'); g['rb']=g.B.map(reg).fillna('other')
cnt=pd.concat([g.ra,g.rb]).value_counts(); keep=[r for r in cnt.index if cnt[r]>=60 and r!='other']
g['ra']=g.ra.where(g.ra.isin(keep),'other'); g['rb']=g.rb.where(g.rb.isin(keep),'other')
R=sorted(set(g.ra)|set(g.rb)); ix={r:i for i,r in enumerate(R)}
ia=g.ra.map(ix).values; ib=g.rb.map(ix).values; d0=(g.elo_a-g.elo_b).values; y=g.a_win.values
def nll(o):
    o=o-o.mean(); p=1/(1+10**(-(d0+o[ia]-o[ib])/400)); p=np.clip(p,1e-6,1-1e-6)
    return -(y*np.log(p)+(1-y)*np.log(1-p)).sum()+1e-4*(o**2).sum()
o=minimize(nll,np.zeros(len(R))).x; o=o-o[ix['LCK']]
OFF=dict(zip(R,o.round(0))); print('offsets vs LCK (Elo points):',OFF, 'games',len(g))
off=lambda t: OFF.get(reg.get(t,'other'),OFF.get('other',0))
def pser(p,need):
    q=1-p; return np.where(need==2, p**2*(1+2*q), p**3*(1+3*q+6*q**2))
s['winner']=np.where(s.a_w>s.b_w,s.A,s.B); s['loser']=np.where(s.a_w>s.b_w,s.B,s.A)
s['opp']=np.where(s.a_w>s.b_w,s.eb,s.ea)
def tier(pg):
    if 'World Championship' in pg: return 'worlds'
    if 'Mid-Season Invitational' in pg: return 'msi'
    if 'First Stand' in pg: return 'first_stand'
    l=L(pg)
    if l in ('LCK','LPL','LEC','LCS') and ('Playoffs' in pg or 'Finals' in pg): return 'dom_'+l
s['tier']=s.Page.map(tier); x=s[(s.need>=2)&s.tier.notna()].copy()
REF=1700
out=[]
for mode in ['as_measured','offsets','offsets+bye']:
    rows=[]
    for pg,d in x.groupby('Page'):
        d=d.sort_values('Date'); ch=d.winner.iloc[-1]; p=d[d.winner==ch]
        oe=p.opp.values+(np.array([off(t) for t in p.loser]) if mode!='as_measured' else 0)
        ref=REF+(off(ch) if False else 0)
        b=-np.log2(pser(1/(1+10**((oe-ref)/400)),p.need.values))
        tot=b.sum()+(b.mean()*max(0,3-len(b)) if mode=='offsets+bye' and d.tier.iloc[0].startswith('dom') else 0)
        rows.append(dict(tier=d.tier.iloc[0],bits=tot))
    t=pd.DataFrame(rows).groupby('tier').bits.mean(); out.append((100*t/t['worlds']).round(0).rename(mode))
T=pd.concat(out,axis=1); print(T)
ours={'worlds':100,'msi':50,'first_stand':25,'dom_LCK':20,'dom_LPL':20,'dom_LEC':12,'dom_LCS':10}
T['ours']=pd.Series(ours); T['blend']=((T.ours+T['offsets+bye'])/2).round(0); print(T)
T.to_csv('/mnt/project-files/lol-second-goat/research/data/title_values_v2.csv')
