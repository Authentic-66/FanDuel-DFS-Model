"""python build.py <week> <mode> <label> [json: max_low, min_proj, proj_dir]   week-11 rules everywhere"""
import os,sys,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/repo/src')
import numpy as np,pandas as pd
from dfs import config,optimize as opt
wk,mode,label=sys.argv[1:4]; mut=json.loads(sys.argv[4]) if len(sys.argv)>4 else {}
dst=f'{H}/out/builds/{wk}__{label}.csv'
if os.path.exists(dst): sys.exit()
week=config.current_week(wk); cfg=config.load_config(week); o=cfg['optimizer']
o.update(mean_weight=.6,min_salary=59500,no_qb_own_rb='rb_pieces',stack_allocation='proportional')
if wk!='2026-w07': o.update(floor_cap_overflow=2)
if mode in('median70','v1','v2'): o.update(mean_weight=1.0,exposure_cap=105,max_overlap=7)
if mode in('v1','flex'): o.update(rb_stack_pieces=True,flex_te_top_salary=5)
if mode=='v2': o['stack']=dict(o['stack'],receivers=1,bring_back=0)
if 'cap' in mut: o['exposure_cap']=mut['cap']
d=mut.get('proj_dir'); 
proj=pd.read_csv(f'{d}/{wk}_proj.csv' if d else week.proj); sims=np.load(f'{d}/{wk}_sims.npy' if d else week.sims)
df=opt.eligible_pool(proj,cfg['prefs'],o)
if 'min_proj' in mut: df=df[(df.Pos=='D')|(df.Proj>=mut['min_proj'])].reset_index(drop=True)
if 'max_low' in mut: o['test_max_low']=mut['max_low']
if mode in('median70','v1','v2'): df=df.assign(Proj=np.median(sims,axis=1)[df.row.values])
RELAX=[0]
if mut.get('soft'):
    _s=opt.solve_lineup
    def soft(*a,**k):
        lp=_s(*a,**k)
        if lp is None:
            t=o.pop('test_max_low'); lp=_s(*a,**k); o['test_max_low']=t; RELAX[0]+=lp is not None
        return lp
    opt.solve_lineup=soft
lineups,use=opt.build_lineups(df,sims,cfg)
up,rd,ex=opt.outputs(df,sims,lineups,use,cfg)
r=pd.DataFrame(up,columns=['QB','RB1','RB2','WR1','WR2','WR3','TE','FLEX','DEF']); r['Proj']=rd.Proj.values
r.to_csv(dst,index=False); print(wk,label,len(r),round(r.Proj.mean(),1),'relaxed',RELAX[0])
