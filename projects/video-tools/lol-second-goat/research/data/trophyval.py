import sys, numpy as np, pandas as pd
sys.path.insert(0,'scoring'); import games
m=games.elo(games.team_games())
s=m.groupby('match').agg(Page=('Page','first'),A=('A','first'),B=('B','first'),Date=('Date','max'),a_w=('a_win','sum'),n=('a_win','size'),ea=('elo_a','first'),eb=('elo_b','first')).reset_index()
s['b_w']=s.n-s.a_w; s['need']=np.maximum(s.a_w,s.b_w)
s=s[s.need>=2]   # bo3 and bo5 series only (knockouts, Swiss bo3)
s['winner']=np.where(s.a_w>s.b_w,s.A,s.B); s['opp_elo']=np.where(s.a_w>s.b_w,s.eb,s.ea)
def pser(p,need):
    q=1-p
    return np.where(need==2, p**2*(1+2*q), p**3*(1+3*q+6*q**2))
def tier(pg):
    if 'World Championship' in pg: return 'worlds'
    if 'Mid-Season Invitational' in pg: return 'msi'
    if 'First Stand' in pg: return 'first_stand'
    for L in ['LCK','LPL','LEC','EU LCS','LCS','NA LCS']:
        if pg.startswith(L+'/') and ('Playoffs' in pg or 'Finals' in pg): return 'dom_'+('LEC' if 'EU' in L or L=='LEC' else 'LCS' if 'LCS' in L else L)
    return None
s['tier']=s.Page.map(tier); s=s[s.tier.notna()]
rows=[]
for REF in [1650,1700,1750]:
    for pg,d in s.groupby('Page'):
        d=d.sort_values('Date'); champ=d.winner.iloc[-1]
        path=d[d.winner==champ]
        p=pser(1/(1+10**((path.opp_elo.values-REF)/400)),path.need.values)
        rows.append(dict(REF=REF,Page=pg,tier=d.tier.iloc[0],champ=champ,series=len(path),bits=-np.log2(np.prod(p)),year=int(d.Date.iloc[-1][:4])))
R=pd.DataFrame(rows)
t=R.groupby(['REF','tier']).agg(events=('bits','size'),series=('series','mean'),bits=('bits','mean')).reset_index()
for ref,d in t.groupby('REF'):
    w=d.set_index('tier').bits; print('REF',ref, (100*w/w['worlds']).round(0).to_dict(), 'series',d.set_index('tier').series.round(1).to_dict())
R[R.REF==1700].to_csv('/tmp/claude-0/event_values.csv',index=False)
x=R[(R.REF==1700)&(R.tier.isin(['worlds','msi']))].sort_values('bits',ascending=False)
print(x[['Page','champ','series','bits']].round(2).to_string(index=False))
