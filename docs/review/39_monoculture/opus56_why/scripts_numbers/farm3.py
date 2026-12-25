from common import *
rows=[]
for r in RUNS:
    a=T(r,'acts'); g=T(r,'goods')
    sow=a[a.craft=='sow'][['day','actor']].drop_duplicates()
    seed=g[(~g.gain)&(g.why=='used')&g.item.isin(['grain','beans'])].merge(sow,on=['day','actor'])
    reap=g[g.gain&(g.why=='reap')&(g.meals>0)]
    d={'run':SHORT[r]}
    for y in range(3):
        s=seed[seed.day//32==y].qty.sum(); h=reap[reap.day//32==y].qty.sum(); hm=reap[reap.day//32==y].meals.sum()
        d[f'seed{y+1}']=round(s); d[f'reap{y+1}']=round(h); d[f'ratio{y+1}']=round(h/s,2) if s else None
    # reinvestment: seed in year y+1 / reaped in year y
    d['reinv1->2']=round(d['seed2']/d['reap1'],2) if d['reap1'] else None
    d['reinv2->3']=round(d['seed3']/d['reap2'],2) if d['reap2'] else None
    d['hoe']=(a.craft=='hoe').sum(); d['manure']=(a.craft=='manure').sum(); d['weed']=(a.craft=='weed').sum()
    rows.append(d)
print(pd.DataFrame(rows).set_index('run').to_string())
