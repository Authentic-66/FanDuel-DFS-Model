import os,sys,copy,tomllib
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/repo/src')
import numpy as np,pandas as pd
from dfs import config,project
for n in ('rb','rf'): os.makedirs(f'{H}/out/{n}',exist_ok=True)
dm=tomllib.load(open(H+'/repo/config/defaults.toml','rb'))['model']
def go(wk):
    res={}
    for arm in ('rb','rf'):
        week=config.current_week(wk); cfg=config.load_config(week); m=copy.deepcopy(dm)
        m['injury'].update(within_position='depth_rank',depth_rank_positions=['WR']); cfg['model']=m
        if arm=='rf': m['injury']['bump_scale']['WR1_top']=1.0
        print(wk,'overrides',cfg.get('overrides'))
        res[arm]=project.build(week,cfg)
    old=pd.read_csv(week.proj).set_index('Id')
    pb,sb=res['rb']; pf,sf=res['rf']
    mb=pb.set_index('Id'); mf=pf.set_index('Id')
    ch=[i for i in mb.index if abs(mf.GainedVol[i]-mb.GainedVol[i])>.004 or abs(mf.get('QBump',mf.Proj*0).get(i,0)-mb.get('QBump',mb.Proj*0).get(i,0))>.05]
    # base order, only changed rows replaced
    pos={i:k for k,i in enumerate(pf.Id)}; p2,s2=pb.copy(),sb.copy()
    for k,i in enumerate(pb.Id):
        if i in ch: s2[k]=sf[pos[i]]; p2.loc[k,['Proj','Median','Ceiling_p90','P_20plus','Value_per_1k','GainedVol','RoutingBump','RoleGuard']]=pf.loc[pos[i],['Proj','Median','Ceiling_p90','P_20plus','Value_per_1k','GainedVol','RoutingBump','RoleGuard']].values
    for n,p,s in (('rb',pb,sb),('rf',p2,s2)):
        p=p.assign(Own_proj=p.Id.map(old.Own_proj).fillna(0)); p.to_csv(f'{H}/out/{n}/{wk}_proj.csv',index=False); np.save(f'{H}/out/{n}/{wk}_sims.npy',s)
    pts=pd.read_csv(f'{H}/out/{wk}_pts.csv').set_index('Id').FPTS
    t=mb.loc[ch,['Name','Pos','Team','Inj','Proj','GainedVol']].assign(new=mf.Proj,newvol=mf.GainedVol,act=pts).query('abs(new-Proj)>=.3')
    print(t.to_string()); t.assign(week=wk).to_csv(f'{H}/out/wr1_{wk}.csv')
    x=mb.join(old[['Proj']].rename(columns={'Proj':'arch'})); print(wk,'rebuilt vs archived |diff|>1:',int(((x.Proj-x.arch).abs()>1).sum()))
for w in sys.argv[1:]: go(w)
