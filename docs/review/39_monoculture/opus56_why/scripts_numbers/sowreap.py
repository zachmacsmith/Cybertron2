from common import *
import sys
for r in sys.argv[1].split(','):
    a=T(r,'acts'); g=T(r,'goods')
    sow=a[a.craft=='sow'][['day','actor','site']].drop_duplicates(['day','actor'])
    seed=g[(~g.gain)&(g.why=='used')&g.item.isin(['grain','beans'])].merge(sow,on=['day','actor'])
    rp=a[a.craft=='reap'][['day','actor','site']].drop_duplicates(['day','actor'])
    reap=g[g.gain&(g.why=='reap')&(g.meals>0)].merge(rp,on=['day','actor'],how='left')
    ho=a[a.craft.isin(['hoe','plough','manure','weed'])].groupby(['site','craft']).size().unstack(fill_value=0)
    print('=====',r)
    s=seed.groupby(['site','item','day']).qty.sum().round(0); h=reap.groupby(['site','item','day']).qty.sum().round(0)
    for site in sorted(set(seed.site)|set(reap.site.dropna())):
        print(' ',site,'SOW',{f'{d}:{i[:1]}':v for (st,i,d),v in s.items() if st==site})
        print(' ',site,'REAP',{f'{d}:{i[:2]}':v for (st,i,d),v in h.items() if st==site})
    print(ho.to_string())
