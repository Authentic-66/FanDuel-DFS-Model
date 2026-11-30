p='repo/src/dfs/optimize.py'; s=open(p,encoding='utf-8').read()
a="    lev = opt['leverage']\n    if lev['enabled'] and lev['max_lineup_own']:"
assert s.count(a)==1
s=s.replace(a,"    if opt.get('test_max_low') is not None:\n        P += pulp.lpSum(x[i] for i in idx if df.Own_proj[i] < 5) <= opt['test_max_low']\n"+a)
open(p,'w',encoding='utf-8').write(s)
