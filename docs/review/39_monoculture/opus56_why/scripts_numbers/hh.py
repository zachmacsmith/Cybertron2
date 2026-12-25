from common import *
for lo,hi in [(0,29),(30,99),(0,99)]:
    rows={}
    for r in RUNS:
        n=alive_nights(r,lo,hi); rows[SHORT[r]]=n.groupby('household').size()
    df=pd.DataFrame(rows).T.fillna(0).astype(int); df['total']=df.sum(1)
    print(f'person-days by household, days {lo}-{hi}'); print(df.to_string()); print()
# households count over time
for r in RUNS[:4]:
    n=alive_nights(r); x=n.groupby(['day','household']).size().unstack(fill_value=0)
    print(r); print(x.iloc[::10].to_string())
