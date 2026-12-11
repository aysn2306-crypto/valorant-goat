"""Champion pool board (candidate, unweighted). Run from projects/lol-second-goat."""
import pandas as pd, numpy as np
R='/mnt/project-files/lol-second-goat/research/'
C=pd.read_csv(R+'champpool/champions_per_game.csv').drop_duplicates(['Link','GameId'])
g=pd.read_csv('data/csv/games_2016on.csv',usecols=['Link','GameId','Win','Date'])
g['W']=(g.Win=='Yes').astype(int)
e=pd.read_csv('data/csv/early_games.csv',usecols=['Link','GameId','Team'])
w=pd.read_csv(R+'pre2016/early_winners.csv',usecols=['GameId','WinTeam','Date'])
e=e.merge(w,on='GameId'); e['W']=(e.Team==e.WinTeam).astype(int)
G=pd.concat([g[['Link','GameId','W','Date']],e[['Link','GameId','W','Date']]])
D=C.merge(G,on=['Link','GameId'])
# Leaguepedia links differ in case and old names (Knight9, knight (Zhuo Ding)); map to the scored player
S0=pd.read_csv('/tmp/claude-0/-home-user/2ff3a8e1-affe-5e03-9d1d-815ce6a05284/scratchpad/ds_v10.csv')
canon=set(S0.Link); low={l.lower():l for l in canon}
rd=pd.read_csv('data/csv/player_redirects.csv'); red=dict(zip(rd.AllName,rd.OverviewPage)); redl={k.lower():v for k,v in red.items() if v in canon}
def fix(l):
    if l in canon: return l
    if l in red and red[l] in canon: return red[l]
    return low.get(str(l).lower(), redl.get(str(l).lower(), l))
u=D.Link.drop_duplicates(); D['Link']=D.Link.map(dict(zip(u,u.map(fix))))
print('matched',len(D),'of',len(C))
D['yr']=D.Date.str[:4].astype(int)
S=pd.read_csv('/tmp/claude-0/-home-user/2ff3a8e1-affe-5e03-9d1d-815ce6a05284/scratchpad/ds_v10.csv')[['Link','name','role','score','games']]
S['rank']=S.score.rank(ascending=False).astype(int)
pc=D.groupby(['Link','Champion']).W.agg(['size','mean']).reset_index()
comfort=pc[(pc['size']>=5)&(pc['mean']>=0.5)].groupby('Link').size().rename('comfort')
distinct=pc.groupby('Link').size().rename('champions')
# per-year effective pool (exp of entropy), best 5 years with 20+ games
def eff(x):
    p=x.value_counts(normalize=True).values; return np.exp(-(p*np.log(p)).sum())
y=D.groupby(['Link','yr']).Champion.agg(['size',eff]).reset_index()
y=y[y['size']>=20]
best5=y.sort_values('eff',ascending=False).groupby('Link').head(5).groupby('Link').eff.mean().rename('eff_pool_best5')
# share of career games on the most played champion
top=pc.sort_values('size',ascending=False).groupby('Link').head(1).set_index('Link')
B=S.set_index('Link').join([distinct,comfort,best5]).fillna({'comfort':0})
B['signature']=top.Champion; B['sig_games']=top['size']
B=B[B.games>=150]
B['comfort_per_100']=B.comfort/B.games*100
B.to_csv(R+'champpool/pool_board.csv')
cols=['name','role','rank','games','champions','comfort','eff_pool_best5','signature','sig_games']
print('--- most comfort picks (5+ games, won half or more)'); print(B.sort_values('comfort',ascending=False)[cols].head(15).round(1).to_string(index=False))
print('--- widest pool per year (best 5 years)'); print(B.sort_values('eff_pool_best5',ascending=False)[cols].head(12).round(1).to_string(index=False))
for n in ['Faker','Knight','Keria','Chovy','Ruler','Bengi','Uzi','Caps']:
    r=B[B.name==n]; 
    if len(r): print(r[cols].round(1).to_string(index=False,header=False))
print('spearman with v10 score: comfort',round(B.comfort.corr(B.score,method='spearman'),2),'comfort/100 games',round(B.comfort_per_100.corr(B.score,method='spearman'),2),'eff pool',round(B.eff_pool_best5.corr(B.score,method='spearman'),2),'games',round(B.games.corr(B.comfort,method='spearman'),2))
print('pct rank among pool, comfort:'); B['pct']=B.comfort.rank(pct=True)*100
print(B.sort_values('score',ascending=False)[['name','comfort','pct']].head(10).round(0).to_string(index=False))
