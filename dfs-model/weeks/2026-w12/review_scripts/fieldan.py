import numpy as np,pandas as pd
pd.set_option('display.width',250)
W=range(5,13); D={w:pd.read_pickle(f'out/2026-w{w:02d}.pkl').dropna(subset=['minp']) for w in W}
def tab(name,f):
    r=[]
    for w in W:
        d=D[w]; k=f(d); r.append((k.mean(),d.cash[k].mean(),d.cash[~k].mean()))
    r=np.array(r); df=(r[:,1]-r[:,2])*100
    print(f'{name:34s} share {r[:,0].mean()*100:4.0f}%  cash with {r[:,1].mean()*100:.1f} without {r[:,2].mean()*100:.1f}  diff {df.mean():+.1f}  up {int((df>0).sum())}/8  by week '+' '.join(f'{x:+.1f}' for x in df))
for t in (4,5,6,7,8): tab(f'min non-DST proj >= {t}',lambda d:d.minp>=t)
tab('0 players p20<3',lambda d:d.n20==0)
tab('<=2 players p20<3',lambda d:d.n20<=2)
for k in range(6): tab(f'p20<3 count == {k}',lambda d:d.n20==k)
tab('<=2 Own_proj<5',lambda d:d.low<=2); tab('<=2 actual own<5',lambda d:d.alow<=2)
for k in range(5): tab(f'Own_proj<5 count == {k}',lambda d:d.low==k)
tab('actual own<5 count>=3',lambda d:d.alow>=3)
# stratify by projection-sum decile within week
def strat(name,f):
    o=[]
    for w in W:
        d=D[w]; q=pd.qcut(d.sump,10,labels=False,duplicates='drop'); k=f(d); x=[];n=[]
        for b in range(10):
            m=q==b
            if (m&k).sum()>200 and (m&~k).sum()>200: x.append(d.cash[m&k].mean()-d.cash[m&~k].mean()); n.append(m.sum())
        o.append(np.average(x,weights=n)*100)
    print(f'STRAT by proj sum: {name:28s} {np.mean(o):+.1f} up {sum(v>0 for v in o)}/8 '+' '.join(f'{v:+.1f}' for v in o))
for t in (5,6,7,8): strat(f'minp>={t}',lambda d:d.minp>=t)
strat('0 p20<3',lambda d:d.n20==0); strat('<=2 low own_proj',lambda d:d.low<=2); strat('<=2 actual low',lambda d:d.alow<=2)
# proj sum itself
for w in W:
    d=D[w]; q=pd.qcut(d.sump,5,labels=False); print(w,'cash by proj-sum quintile',(d.cash.groupby(q).mean()*100).round(1).tolist(),'corr',round(d.sump.corr(d.Points),2), 'field mean proj',round(d.sump.mean(),1),'ours',round(d.sump[d.me].mean(),1))
# top1%
def top(name,f):
    L=[]
    for w in W:
        d=D[w]; t=d['rank']<=.01*len(d); k=f(d); L.append(t[k].mean()/t[~k].mean())
    print('top1 lift',name,round(np.exp(np.mean(np.log(np.maximum(L,.01)))),2),'up',sum(x>1 for x in L),'/8',np.round(L,2))
top('<=2 own_proj low',lambda d:d.low<=2); top('<=2 actual low',lambda d:d.alow<=2)
for t in (5,6,7,8): top(f'minp>={t}',lambda d:d.minp>=t)
top('0 p20<3',lambda d:d.n20==0)
