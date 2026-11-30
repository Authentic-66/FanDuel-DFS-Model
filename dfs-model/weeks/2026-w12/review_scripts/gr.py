import sys,os,numpy as np,pandas as pd
R='D:/FanDuel-DFS/dfs-model-starter/FanDuel-DFS Model/dfs-model/'; sys.path.insert(0,R+'src'); import paper_results as pr
def load(w,l):
    p=f'out/builds/2026-w{w:02d}__{l}.csv'
    if not os.path.exists(p): return None
    d=pd.read_csv(p,dtype=str); return d.iloc[:,:9].values.tolist(),d.Proj.astype(float).values
def g(w,l):
    x=load(w,l)
    if x is None: return None
    wk=f'2026-w{w:02d}'; fld,act=pr.field(wk); prz,_=pr.prizes(wk); lp,pj=x; o=np.argsort(-pj,kind='stable')[:20]
    return pr.grade(lp,fld,act,prz),pr.grade([lp[k] for k in o],fld,act,prz)
# baseline check vs archive wks 11-12
for w in(11,12):
    for l,n in(('flex','flex_shadow'),('v1','median70_v1'),('v2','median70_v2')):
        a=pr.sets_for(f'2026-w{w}')[n][0]; b=load(w,l)
        if b: print(w,l,'identical to archive:',len({frozenset(x) for x in a}&{frozenset(x) for x in b[0]}),'/',len(b[0]))
W7={'flex':'flex_c36','flex_p5':'flex_p5_c36','flex_p6':'flex_p6_c36','flex_p7':'flex_p7_c36','flex_p8':'flex_p8_c40','flex_low2s':'flex_low2s_c36'}
def lab(w,l):
    if w==7 and l in W7: return W7[l]
    if w==12 and l=='flex_p8': return 'flex_p8_c28'
    return l
def cmp(l,base):
    for sc,i in(('full',0),('t20',1)):
        rows=[]
        for w in range(5,13):
            bl='flex_c40' if (l=='flex_p8' and w==7) else lab(w,base)
            a,b=g(w,lab(w,l)),g(w,bl)
            if a and b: rows.append((w,a[i],b[i]))
        s=lambda k,j:sum(r[j][k] for r in rows)
        m=lambda k,j:np.mean([r[j][k] for r in rows])
        up=lambda k:sum(r[1][k]>r[2][k] for r in rows); dn=lambda k:sum(r[1][k]<r[2][k] for r in rows)
        print(f"{l:11s} vs {base:8s} {sc:4s} wks {len(rows)} avg {m('avg',1):.1f}/{m('avg',2):.1f} (up {up('avg')} dn {dn('avg')}) cash {m('cash_rate',1):.1f}/{m('cash_rate',2):.1f} (up {up('cash_rate')} dn {dn('cash_rate')}) net {s('net',1):+.2f}/{s('net',2):+.2f} (up {up('net')} dn {dn('net')}; ex12 {sum(r[1]['net'] for r in rows if r[0]<12):+.2f}/{sum(r[2]['net'] for r in rows if r[0]<12):+.2f}) top10 {s('top10',1)}/{s('top10',2)} top1 {s('top1',1)}/{s('top1',2)} best {max(r[1]['best'] for r in rows)}/{max(r[2]['best'] for r in rows)} netby {[round(r[1]['net']-r[2]['net'],2) for r in rows]} cashby {[round(r[1]['cash_rate']-r[2]['cash_rate']) for r in rows]}")
for l in('flex_p5','flex_p6','flex_p7','flex_p8','flex_low2s'): cmp(l,'flex')
for l in('v1_low2','v1_p6','v1_p8'): cmp(l,'v1')
cmp('v2_low2','v2'); cmp('flex_rf','flex_rb'); 
print('same rules head to head'); cmp('v1','flex'); cmp('v2','flex'); 
if __name__=='__main__':
    pass
