import pandas as pd, json, collections
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
runs=['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_opus5','m5_sonnet55','m5_sonnet5','m5_haiku55']
for run in runs:
    p=pd.read_parquet(R+run+'/tables/people.parquet')
    hh=dict(zip(p.name,p.household))
    n=pd.read_parquet(R+run+'/tables/nights.parquet')
    hp=pd.read_parquet(R+run+'/tables/happenings.parquet')
    a=pd.read_parquet(R+run+'/tables/acts.parquet')
    d=pd.read_parquet(R+run+'/tables/diaries.parquet')
    # co-location of different households
    co=0; codays=set()
    for day,g in n[n.alive].groupby('day'):
        for at,gg in g.groupby('at'):
            if gg.household.nunique()>1: co+=1; codays.add(day)
    # messages to other household
    cross=0; tot=0; crossex=[]
    for _,r in d.iterrows():
        for s in json.loads(r['said']):
            if s.startswith('told '):
                tgt=s[5:].split(':')[0].strip()
                tot+=1
                if tgt in hh and hh[tgt]!=hh.get(r['name']):
                    cross+=1
                    if len(crossex)<3: crossex.append((r['day'],r['name'],s[:200]))
    # gives across households
    gv=a[a.verb=='give']
    gx=gv[gv.to.notna()]
    gcross=gx[[hh.get(t.replace('hands:',''),None) not in (None,hh.get(ac)) for t,ac in zip(gx.to,gx.actor)]]
    print('=====',run,'co-located node-days',co,'days with',len(codays),'first',min(codays) if codays else None)
    print(' told msgs',tot,'cross-hh',cross)
    print(' happenings', hp.kind.value_counts().to_dict())
    print(' cross-hh gives', len(gcross), gcross.item.value_counts().head(5).to_dict(), 'qty', gcross.qty.sum())
    for x in crossex: print('  ',x)
