import sys,numpy as np,pandas as pd
R='D:/FanDuel-DFS/dfs-model-starter/FanDuel-DFS Model/dfs-model/'; sys.path.insert(0,R+'src'); import paper_results as pr
C=[];M=[];T=[];DC=[];DM=[]
for w in range(5,13):
    wk=f'2026-w{w:02d}'; f=pd.read_pickle(f'out/{wk}.pkl'); prz,_=pr.prizes(wk)
    pad=np.zeros(len(f)); pad[:len(prz)]=prz
    f=f.sort_values('Points',ascending=False); f['prize']=pad; f['prize']=f.groupby('Points').prize.transform('mean')
    f=f.dropna(subset=['sump']); b=pd.cut(f.sump.rank(pct=True),[0,.1,.2,.4,.6,.8,.9,.95,.98,1],labels=False)
    C.append(f.cash.groupby(b).mean()*100); M.append(f.prize.groupby(b).mean()/.05-1); T.append((f['rank']<=.01*len(f)).groupby(b).mean()*100)
    g=f.drop_duplicates(['sump','Points','minp','low']); bb=pd.cut(g.sump.rank(pct=True),[0,.1,.2,.4,.6,.8,.9,.95,.98,1],labels=False); DC.append(g.cash.groupby(bb).mean()*100); DM.append(g.prize.groupby(bb).mean()/.05-1)
for n,x in(('cash',C),('roi per $',M),('top1',T),('cash distinct',DC),('roi distinct',DM)): print(n); d=pd.DataFrame(x,index=range(5,13)); d.columns=['0-10','10-20','20-40','40-60','60-80','80-90','90-95','95-98','98-100']; d.loc['mean']=d.mean(); print(d.round(2).to_string())
