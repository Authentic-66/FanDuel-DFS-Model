import numpy as np,pandas as pd
d=pd.read_pickle('out/wrhist.pkl'); d['ev']=d.season.astype(str)+d.out+d.week.astype(str)
W={s:.75**(2025-s) for s in range(2021,2026)}; d['w']=d.season.map(W)
d['gain']=d.act-d.base
d['cur']=d.raw*.45
print('events',d.ev.nunique(),'wr1 out',d[d.wr1].ev.nunique())
for n,g in [('WR1 out',d[d.wr1]),('lesser WR out',d[~d.wr1])]:
    for r in (1,2,3):
        x=g[g['rank']==r]
        sh=lambda c:(x.w*x[c]).sum()/(x.w*x.ov).sum()
        print(n,'rank',r,'n',len(x),'vol',x.vol.mean().round(1),'gain/ov %.3f model %.3f | proj cur %.2f none %.2f act %.2f bias cur %+.2f'%(sh('gain'),sh('cur'),x.p_cur.mean(),x.p0.mean(),x.fd.mean(),(x.p_cur-x.fd).mean()))
    x=g[g['rank']==1]
    print('  rank1 by season: '+'; '.join(f"{s}: n {len(y)} gain {y.gain.sum()/y.ov.sum():.2f} bias {(y.p_cur-y.fd).mean():+.2f}" for s,y in x.groupby('season')))
# variants: extra targets per row
def fit_shares(tr):  # weighted LS through origin on points: share of ov per (wr1,rank) minimising (p0+slope*sh*ov_i - fd)^2 (rank3 split equally)
    out={}
    for (a,r),g in tr.groupby(['wr1','rank']):
        den=np.where(g['rank']==3,np.maximum(g.nwr-2,1),1)
        X=g.slope*g.ov/den; y=g.fd-g.p0
        out[(a,r)]=max(0,(g.w*X*y).sum()/(g.w*X*X).sum())
    return out
def fit_tgt(tr):
    out={}
    for (a,r),g in tr.groupby(['wr1','rank']):
        out[(a,r)]=max(0,(g.w*g.gain).sum()/(g.w*g.ov/np.where(g['rank']==3,np.maximum(g.nwr-2,1),1)).sum())
    return out
def ext(g,f): return np.array([f[(a,r)] for a,r in zip(g.wr1,g['rank'])])*g.ov/np.where(g['rank']==3,np.maximum(g.nwr-2,1),1)
V={'none':d.raw*0,'current':d.cur,'exempt rank1 (any WR out)':np.where(d['rank']==1,d.raw,d.cur),'exempt rank1 (WR1 out only)':np.where((d['rank']==1)&d.wr1,d.raw,d.cur),
 'rank1 0.21 (WR1 out only)':np.where((d['rank']==1)&d.wr1,.21*d.ov,d.cur)}
a=pd.Series(0.,index=d.index); b=a.copy()
for s in range(2021,2026):
    te=d.season==s; a[te]=ext(d[te],fit_tgt(d[~te])); b[te]=ext(d[te],fit_shares(d[~te]))
V['refit targets LOSO (all ranks)']=a; V['refit points LOSO (all ranks)']=b
c=np.where((d['rank']==1)&d.wr1,a,d.cur); V['refit targets LOSO (WR1 out, rank1 only)']=c
print('full fits targets',{k:round(v,3) for k,v in fit_tgt(d).items()}); print('points',{k:round(v,3) for k,v in fit_shares(d).items()})
print('%-42s %8s %8s | WR1-out r1 rmse/bias/seasons better | WR1-out all rmse | r3 bias'%('variant','rmse all','bias'))
wm=lambda x,w:np.average(x,weights=w)
P={}
for n,x in V.items():
    p=d.p0+d.slope*x; e=p-d.fd; P[n]=e
for n,e in P.items():
    k=d.wr1&(d['rank']==1); kk=d.wr1; k3=d.wr1&(d['rank']==3)
    r=lambda m:np.sqrt(wm(e[m]**2,d.w[m]))
    up=sum(np.sqrt((e[k&(d.season==s)]**2).mean())<np.sqrt((P['current'][k&(d.season==s)]**2).mean()) for s in range(2021,2026))
    print('%-42s %8.3f %+8.2f | %.3f %+.2f %d/5 | %.3f | %+.2f'%(n,r(d.w>0),wm(e,d.w),r(k),wm(e[k],d.w[k]),up,r(kk),wm(e[k3],d.w[k3])))
# paired event diff
k=d.wr1&(d['rank']==1)
for n in list(V)[2:]:
    df=(P['current'][k]**2-P[n][k]**2); print(n,'mean sq err gain %.2f se %.2f'%(df.mean(),df.std()/np.sqrt(k.sum())))
