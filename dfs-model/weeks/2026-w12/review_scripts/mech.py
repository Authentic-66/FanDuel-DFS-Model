import sys,numpy as np,pandas as pd
R='D:/FanDuel-DFS/dfs-model-starter/FanDuel-DFS Model/dfs-model/'; sys.path.insert(0,R+'src'); import paper_results as pr
out=[]
for w in range(5,13):
    wk=f'2026-w{w:02d}'; p=pd.read_csv(f'{R}weeks/{wk}/proj.csv').set_index('Id'); f=pd.read_pickle(f'out/{wk}.pkl').dropna(subset=['sump'])
    fld,act=pr.field(wk); prz,_=pr.prizes(wk)
    for n,(lp,pj) in pr.sets_for(wk).items():
        o=np.argsort(-np.asarray(pj,float),kind='stable')[:20]
        for sc,ls in(('t20',[lp[k] for k in o]),('full',lp)):
            s=np.array([sum(p.Proj.get(i,0) for i in x) for x in ls]); top=pd.Series([i for x in ls for i in x]).value_counts()
            out.append(dict(w=w,set=n,sc=sc,sump=s.mean(),pct=(f.sump.values[None,:]<s[:,None]).mean() if len(s)<25 else (f.sump.values<s.mean()).mean(),low=np.mean([sum(p.Own_proj.get(i,0)<5 for i in x) for x in ls]),maxexp=top.iloc[0]/len(ls),players=len(top),dist=len({frozenset(x) for x in ls})))
    out.append(dict(w=w,set='field',sc='t20',sump=f.sump.mean(),pct=.5,low=f.low.mean()))
d=pd.DataFrame(out)
for sc in('t20','full'):
    print(sc); print(d[d.sc==sc].groupby('set')[['sump','pct','low','maxexp','players','dist']].mean().round(2)); print(d[d.sc==sc].pivot(index='set',columns='w',values='sump').round(1))
