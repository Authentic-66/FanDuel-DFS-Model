import sys,csv,re,numpy as np,pandas as pd
R='D:/FanDuel-DFS/dfs-model-starter/FanDuel-DFS Model/dfs-model/'; sys.path.insert(0,R+'src'); import paper_results as pr
N={}
for w in range(5,13):
    wk=f'2026-w{w:02d}'; f=pd.read_pickle(f'out/{wk}.pkl'); m=f[f.me].copy()
    m['ids']=m.Lineup.map(lambda s:tuple(sorted(re.findall(r'\((\d+-\d+)\)',s))))
    ent,_=pr.entered(wk); up={tuple(sorted(x)) for x in ent}
    fr=m[~m.ids.isin(up)]
    if w==6: print('w6 unmatched',len(fr))
    fld,act=pr.field(wk); prz,_=pr.prizes(wk)
    sets=pr.sets_for(wk); lp,pj=sets['flex_shadow']; o=np.argsort(-np.asarray(pj,float),kind='stable')[:20]; t20=np.array([sum(act.get(i,0) for i in lp[k]) for k in o])
    ents=np.array([sum(act.get(i,0) for i in x) for x in ent])
    proj=pd.read_csv(f'{R}weeks/{wk}/proj.csv').set_index('Id')
    for r in fr.itertuples():
        g=pr.grade([list(r.ids)],fld,act,prz); ids=r.ids
        print(wk,r.EntryId,round(r.Points,2),'rank',r.rank,f'top {r.rank/len(f):.0%}','won',g['won'],getattr(r,'Won',None),'| proj',round(sum(proj.Proj.get(i,0) for i in ids),1),'sal',int(sum(proj.Salary.get(i,0) for i in ids)),'| flex t20 avg',t20.mean().round(1),'beats',(r.Points>t20).sum(),'/20; entered avg',ents.mean().round(1),'beats',(r.Points>ents).sum(),len(ents),'cashed t20',pr.grade([lp[k] for k in o],fld,act,prz)['cashed'],'field',f.Points.mean().round(1),'line',fld[len(prz)-1])
        if len(fr)<4: print('    ',r.Lineup)
