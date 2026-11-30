"""WR-out events 2021-2025: current WR rule vs fixes. Player-level volume and points by rank & whether out player was WR1."""
import os,sys,zlib
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/repo/src')
import numpy as np,pandas as pd
from dfs import config,data,history as h,project,sim,usage
from dfs.scoring import stats_points
week=config.current_week('2026-w12'); cfg=config.load_config(week); m,sc=cfg['model'],cfg['scoring']
seasons=range(2021,2026); NS=3000
stats={s:data.load_stats(week.stats(s),cfg) for s in range(2020,2026)}
routing=dict(m['injury']['position_share']); R={p:{k:v for k,v in r.items() if p=='WR' or not k.endswith('_rank')} for p,r in routing.items()}
rows=[]
for s in seasons:
    st=stats[s].assign(fd=lambda d:stats_points(sc,d)); prior=usage.aggregate(stats[s-1]); ln=h.load_lines(week.cache,s,cfg)
    imp=dict(zip(zip(ln.week,ln.team),ln.implied))
    ev=h.absences(stats[s]); ev=ev[(ev.pos=='WR')&(ev.col=='tgt')]
    allout=h.absences(stats[s])
    for wk,ew in ev.groupby('week'):
        agg=usage.blend_prior(usage.aggregate(st[st.week<wk]),prior,m['prior_blend'])
        now=st[(st.week==wk)&st.position.isin(h.SKILL)].drop_duplicates('k')
        for team,e in ew.groupby('team'):
            o=allout[(allout.week==wk)&(allout.team==team)].drop_duplicates('k')
            if len(o)>1: multi=True
            else: multi=False
            out=e.drop_duplicates('k'); out=out[out.k.isin(agg.index)]
            if len(out)!=1: continue
            k0=out.k.iloc[0]; base=out.base.iloc[0]
            mates=now[(now.team==team)&now.k.isin(agg.index)&(now.k!=k0)&(now.position=='WR')].copy()
            if not len(mates): continue
            active=pd.DataFrame(dict(Key=mates.k.values,Team=team,Position='WR'))
            vol=np.array([usage.per_game(agg,k,'tgt') for k in mates.k]); ov=usage.per_game(agg,k0,'tgt')
            order=np.argsort(-vol,kind='stable'); rk=np.empty(len(order),int); rk[order]=np.arange(1,len(order)+1)
            w=usage.rank_weights(vol,R['WR']['tgt_rank'])
            his=set(st.week[(st.k==k0)&(st.week<wk)&(st.team==team)])
            for i,r in enumerate(mates.itertuples()):
                b=st[(st.k==r.k)&st.week.isin(his)&(st.team==team)].targets.sum()/max(len(his),1)
                rec=dict(season=s,week=wk,team=team,out=k0,k=r.k,rank=min(rk[i],3),nwr=len(order),wr1=ov>=vol.max(),multi=multi,ov=ov,vol=vol[i],base=b,act=r.targets,fd=r.fd,raw=.77*w[i]*ov)
                scale=imp.get((wk,team),m['league_team_total'])/m['league_team_total']
                def pts(x):
                    rng=np.random.default_rng(zlib.crc32(f'{s}-{wk}-{r.k}'.encode()))
                    f=np.exp(rng.normal(0,np.hypot(m['correlation']['team_sd'],m['correlation']['game_sd']),NS)+m['correlation']['shift'])
                    p=sim.sim_skill(rng,agg.loc[r.k],'WR',scale,f,x,0,m,sc,NS).mean()
                    p=project.calibrated(np.array([p]),np.array(['WR']),m['calibration'])
                    return float((p+project.implied_shift(p,np.array(['WR']),np.array([scale*m['league_team_total']]),m['implied_sensitivity'],m['league_team_total']))[0])
                rec.update(p0=pts(0),p_cur=pts(rec['raw']*.45),p1=pts(rec['raw']),p2=pts(rec['raw']*2 if False else .77*ov*.25))
                rec['slope']=(rec['p2']-rec['p0'])/max(.77*ov*.25,1e-9)   # points per extra target
                rows.append(rec)
    print(s,len(rows),flush=True)
pd.DataFrame(rows).to_pickle(H+'/out/wrhist.pkl')
