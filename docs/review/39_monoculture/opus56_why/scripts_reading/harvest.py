import pandas as pd
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
runs=['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_opus5']
for run in runs:
    g=pd.read_parquet(R+run+'/tables/goods.parquet'); n=pd.read_parquet(R+run+'/tables/nights.parquet')
    hh={(r.day,r.name):r.household for r in n.itertuples()}
    g['hh']=[hh.get((d,a)) for d,a in zip(g.day,g.actor)]
    rp=g[(g.why=='reap')&g.gain]
    rp['blk']=(rp.day//8)*8
    print('==',run)
    print(rp.groupby(['hh','item','blk']).qty.sum().round(0).unstack('blk').fillna(0).to_string())
    a=pd.read_parquet(R+run+'/tables/acts.parquet')
    s=a[a.craft=='sow'].copy(); s['hh']=[hh.get((d,x)) for d,x in zip(s.day,s.actor)]; s['blk']=(s.day//8)*8
    print(' sow acts', s.groupby(['hh','blk']).size().unstack('blk').fillna(0).astype(int).to_string())
