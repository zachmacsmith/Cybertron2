from common import *
FARM=['sow','reap','hoe','plough','manure','weed','fence','guard the field','pest work','clear','dung']
rows=[]
for r in RUNS:
    a=T(r,'acts'); g=T(r,'goods')
    sow=a[a.craft=='sow'][['day','actor']].drop_duplicates()
    used=g[(~g.gain)&(g.why=='used')&g.item.isin(['grain','beans','seed grain','seed beans'])]
    seed=used.merge(sow,on=['day','actor'])
    reap=g[g.gain&(g.why=='reap')&(g.meals>0)]
    print(f"== {SHORT[r]}")
    print('   farm acts:',{c:int((a.craft==c).sum()) for c in FARM if (a.craft==c).sum()})
    # by season-year (32-day year): season index
    seed['yr_season']=seed.day//8; reap=reap.copy(); reap['yr_season']=reap.day//8
    s=seed.groupby(['yr_season','item']).qty.sum().round(1); h=reap.groupby(['yr_season','item']).qty.sum().round(1)
    print('   seed by season:',s.to_dict()); print('   reap by season:',h.to_dict())
    print('   seed total',round(seed.qty.sum(),1),'reap total',round(reap.qty.sum(),1),'ratio',round(reap.qty.sum()/max(seed.qty.sum(),1e-9),2),
          ' sites sown',sorted(a[a.craft=='sow'].site.unique()))
    rows.append(dict(run=SHORT[r],seed=seed.qty.sum(),reap=reap.qty.sum(),sow_acts=(a.craft=='sow').sum(),reap_acts=(a.craft=='reap').sum()))
print(pd.DataFrame(rows).round(1).to_string())
