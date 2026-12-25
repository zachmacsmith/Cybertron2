from common import *
import sys
lo,hi=int(sys.argv[1]),int(sys.argv[2])
rows={}
for r in RUNS:
    g=T(r,'goods'); g=g[(g.day>=lo)&(g.day<=hi)&g.gain&(g.source=='made')]
    rows[SHORT[r]]=g.groupby('why').meals.sum()
df=pd.DataFrame(rows).T.fillna(0).round(0)
df['total']=df.sum(axis=1)
pdv={SHORT[r]:pdays(r,lo,hi) for r in RUNS}
df['made/pd']=(df.total/pd.Series(pdv)).round(2)
print(f'made (preserved/processed) food value, days {lo}-{hi}'); print(df.to_string())
