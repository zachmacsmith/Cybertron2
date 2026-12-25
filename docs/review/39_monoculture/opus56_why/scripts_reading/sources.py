import pandas as pd
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
runs=['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_opus5','m5_sonnet55']
rows={}
for run in runs:
    g=pd.read_parquet(R+run+'/tables/goods.parquet')
    n=pd.read_parquet(R+run+'/tables/nights.parquet'); pdays=n.alive.sum()
    gg=g[g.gain & (g.meals>0)]
    s=gg.groupby('why').meals.sum()
    s=s[~s.index.isin(['dry','hot smoke fish','hot smoke meat','dry fish','dry meat','slaughter_x'])]
    rows[run]=(s/pdays*100).round(1)
    loss=g[~g.gain & (g.meals>0)].groupby('why').meals.sum()
    print(run,'pdays',pdays,'losses per 100pd',(loss/pdays*100).round(1).sort_values(ascending=False).head(6).to_dict())
df=pd.DataFrame(rows).fillna(0)
df=df[df.max(axis=1)>2].sort_values('m5_opus56',ascending=False)
print(df.to_string())
