"""Compact field per week: cash flag, n under p20<3, min proj, sum proj, n Own_proj<5, n actual own<5, ranks."""
import sys,glob,re,os
import numpy as np,pandas as pd
R=r'D:\FanDuel-DFS\dfs-model-starter\FanDuel-DFS Model\dfs-model'
sys.path.insert(0,R+'/src')
import paper_results as pr
S=os.path.dirname(os.path.abspath(__file__))
TOK=re.compile(r'(QB|RB|WR|TE|D) [^,]*?\((\d+-\d+)\)')
w=sys.argv[1]
p=pr.export(w)
cols=pd.read_csv(p,nrows=0,encoding='utf-8-sig').columns
use=[c for c in ['Rank','EntryId','EntryName','Points','Lineup','Won','Player','Roster Position','%Drafted','FPTS'] if c in cols]
raw=pd.read_csv(p,encoding='utf-8-sig',usecols=use,low_memory=False)
pl=raw[['Player','Roster Position','%Drafted','FPTS']].dropna(subset=['Player']).copy()
pl['Id']=pl.Player.str.extract(r'\((\d+-\d+)\)$')[0]
own=dict(zip(pl.Id,pl['%Drafted'].str.rstrip('%').astype(float))); fp=dict(zip(pl.Id,pl.FPTS.astype(float)))
proj=pd.read_csv(f'{R}/weeks/{w}/proj.csv'); sims=np.load(f'{R}/weeks/{w}/sims.npy')
p20=dict(zip(proj.Id,np.percentile(sims,20,axis=1))); pj=dict(zip(proj.Id,proj.Proj)); op=dict(zip(proj.Id,proj.Own_proj)); sal=dict(zip(proj.Id,proj.Salary))
e=raw.dropna(subset=['EntryId']).copy(); e['Lineup']=e.Lineup.fillna('')
prz,_=pr.prizes(w); pts=np.sort(e.Points.fillna(0).values)[::-1]; line=pts[len(prz)-1]
out=[]
for s in e.Lineup.values:
    t=TOK.findall(s)
    if len(t)!=9: out.append((np.nan,)*7); continue
    nd=[i for a,i in t if a!='D']; al=[i for a,i in t]
    q=[pj.get(i,0.) for i in nd]
    out.append((min(q),sum(pj.get(i,0.) for i in al),sum(p20.get(i,0.)<3 for i in nd),sum(op.get(i,0.)<5 for i in al),sum(own.get(i,0.)<5 for i in al),sum(op.get(i,0.)<5 for i in nd),sum(i not in pj for i in al)))
f=pd.DataFrame(out,columns=['minp','sump','n20','low','alow','lownd','miss'])
f['Points']=e.Points.fillna(0).values; f['cash']=f.Points>=line-1e-6
f['me']=e.EntryName.str.split(' ').str[0].eq('gst1999').values; f['user']=pd.factorize(e.EntryName.str.split(' ').str[0])[0]
f['EntryId']=e.EntryId.values; f['Lineup']=e.Lineup.where(f.me.values,'').values
if 'Won' in e: f['Won']=e.Won.astype(str).str.replace(r'[$,]','',regex=True).replace('nan','0').astype(float).values
n=len(f); f['rank']=f.Points.rank(ascending=False,method='min').astype(int)
f.to_pickle(f'{S}/out/{w}.pkl')
pl.assign(own=pl['%Drafted']).to_csv(f'{S}/out/{w}_pts.csv',index=False)
print(w,n,'line',line,'cash',f.cash.mean(),'incomplete',f.minp.isna().sum(),'missing ids',f.miss.sum(),'field return',prz.sum()/(n*.05))
