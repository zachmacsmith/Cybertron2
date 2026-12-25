import pandas as pd, sys
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
runs=sys.argv[1].split(',')
for run in runs:
    g=pd.read_parquet(R+run+'/tables/goods.parquet')
    g=g[g.store.str.startswith('stock:')]
    g['sgn']=g.gain.map({True:1,False:-1})*g.meals
    g['b']=g.store.str.replace('stock:','').str.split('_').str[0]
    t=g.pivot_table(index='day',columns='b',values='sgn',aggfunc='sum').fillna(0).cumsum()
    t=t[[c for c in t.columns if t[c].abs().max()>20]]
    print('====',run); print(t.loc[[d for d in range(0,100,4) if d in t.index]].round(0).to_string())
