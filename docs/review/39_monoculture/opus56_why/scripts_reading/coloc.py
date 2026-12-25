import pandas as pd, json, collections
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
runs=['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_opus5']
for run in runs:
    n=pd.read_parquet(R+run+'/tables/nights.parquet'); n=n[n.alive]
    p=pd.read_parquet(R+run+'/tables/people.parquet')
    print('=====',run)
    # where each household sleeps per 4-day block
    for hh,g in n.groupby('household'):
        s=[]
        for day in range(0,100,4):
            gg=g[g.day==day]
            if len(gg): s.append(f"{day}:{','.join(sorted(set(map(str,gg['at']))))}")
        print(' ',hh,' '.join(s))
    pairs=collections.Counter()
    for (day,at),g in n.groupby(['day','at']):
        hs=sorted(set(map(str,g.household)))
        if len(hs)>1: pairs[(tuple(hs),at)]+=1
    print(' coloc',dict(pairs))
    pp=p[p.born_in_run][['name','household','parents']]
    print(' births',[(r.name,r.household,r.parents) for r in pp.itertuples()])
    print(' partners',[(r.name,r.partner) for r in p.itertuples() if isinstance(r.partner,str)])
