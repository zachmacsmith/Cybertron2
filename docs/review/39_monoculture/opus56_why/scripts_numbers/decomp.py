from common import *
rows=[]
for r in RUNS:
    p=T(r,'people'); rb=set(p[p.born_in_run].name)
    d={'run':SHORT[r]}
    for lo,hi in [(0,29),(30,99)]:
        n=alive_nights(r,lo,hi); d[f'founder{lo}']=int((~n.name.isin(rb)).sum()); d[f'born{lo}']=int(n.name.isin(rb).sum())
    n=alive_nights(r); d['total']=len(n)
    # founders alive at day 40 / 60
    for day in [30,40,60,80]:
        x=n[n.day==day]; d[f'F@{day}']=int((~x.name.isin(rb)).sum()); d[f'B@{day}']=int(x.name.isin(rb).sum())
    rows.append(d)
df=pd.DataFrame(rows).set_index('run'); print(df.to_string())
