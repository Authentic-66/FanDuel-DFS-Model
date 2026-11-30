import numpy as np,pandas as pd
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
R='D:/FanDuel-DFS/dfs-model-starter/FanDuel-DFS Model/dfs-model/'
d=pd.read_csv(R+'docs/paper_results.csv'); d['w']=d.week.str[-2:].astype(int)
fr={5:1.2249,6:1.2239,7:1.2723,8:1.2358,9:1.3350,10:1.1646,11:1.1810,12:1.2324}
for sc in('top20','full'):
    x=d[d.scope==sc].copy(); x['n20']=x.net/x.lineups*20
    p=x.pivot(index='set',columns='w',values='n20'); c=x.pivot(index='set',columns='w',values='cash_rate'); a=x.pivot(index='set',columns='w',values='avg')
    full=[s for s in p.index if p.loc[s].notna().all()]
    print(sc,'net per 20 lineups')
    t=p.loc[full].copy(); t['net']=p.loc[full].sum(axis=1); t['ex12']=p.loc[full,list(range(5,12))].sum(axis=1); t['5-10']=p.loc[full,list(range(5,11))].sum(axis=1);t['exbest']=t.net-p.loc[full].max(axis=1); t['cash']=c.loc[full].mean(axis=1); t['sd']=p.loc[full].std(axis=1)
    print(t.sort_values('net',ascending=False).round(2))
    print('field per $1:',{k:round(v-1,2) for k,v in fr.items()},round(sum(fr.values())-8,2))
    f=p.loc['flex_shadow']
    for s in full:
        if s=='flex_shadow': continue
        df=p.loc[s]-f; df2=c.loc[s]-c.loc['flex_shadow']
        print(f"{s:14s} net-flex {df.sum():+.2f} ex12 {df[:7].sum():+.2f} mean {df.mean():+.2f} se {df.std()/8**.5:.2f} weeks up {int((df>0).sum())}/8 | cash diff {df2.mean():+.1f} up {int((df2>0).sum())}/8 down {int((df2<0).sum())} | avg pts diff {(a.loc[s]-a.loc['flex_shadow']).mean():+.1f} up {int(((a.loc[s]-a.loc['flex_shadow'])>0).sum())}/8")
    print((c.loc[full]).round(0)); 
    print('weekly rank mean',p.loc[full].rank(ascending=False).mean(axis=1).sort_values().round(2).to_dict())
# 5-10 top ranking then 11-12
