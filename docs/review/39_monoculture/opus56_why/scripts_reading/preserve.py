import pandas as pd
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
runs=['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_opus5','m5_sonnet55']
rows={}
for run in runs:
    g=pd.read_parquet(R+run+'/tables/goods.parquet')
    gg=g[g.gain]
    items=['dried fish','dried meat','hot-smoked fish','hot-smoked meat','smoked fish','smoked meat','salt fish','salted fish','salted meat','cheese','hay','flour','meal','salt','bread']
    s=gg[gg.item.isin(items)].groupby('item').qty.sum()
    a=pd.read_parquet(R+run+'/tables/acts.parquet')
    rows[run]=s.round(0)
df=pd.DataFrame(rows).fillna(0); print(df.to_string())
for run in runs:
    a=pd.read_parquet(R+run+'/tables/acts.parquet')
    c=a.craft.value_counts()
    print(run, {k:int(c.get(k,0)) for k in ['dry fish','dry meat','hot smoke fish','hot smoke meat','smoke fish','smoke meat','salt','boil salt','hay','grind','sow','reap','plough','thresh','smokehouse','cheese','churn','build','fodder','herd','milk','hunt the wild','stalk','slaughter','teach','learn','try','care','carry']})
