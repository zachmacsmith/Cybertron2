from common import *
from hhstock import hh_stock
rows=[]
for r in RUNS:
    g=hh_stock(r)
    smap=g[g.kind!='hands'].dropna(subset=['shh']).groupby('store').shh.agg(lambda s:s.mode()[0]).to_dict()
    m=T(r,'meals').copy(); n=T(r,'nights'); hhday={(d,nm):h for d,nm,h in zip(n.day,n.name,n.household)}
    m['hh']=[hhday.get((d,x)) for d,x in zip(m.day,m.name)]
    def sh(d,s):
        if s.startswith('hands:'): return hhday.get((d,s[6:]))
        return smap.get(s)
    m['shh']=[sh(d,s) for d,s in zip(m.day,m.store.fillna('?'))]
    m['given_by_hand']=m.store.str.startswith('hands:')&(m.store.str[6:]!=m.name)
    o=m[m.shh.notna()&(m.shh!=m.hh)]
    rows.append(dict(run=SHORT[r],meals=round(m.meals.sum()),from_other_hh=round(o.meals.sum()),share=round(o.meals.sum()/m.meals.sum(),3),
        from_others_hands=round(m[m.given_by_hand].meals.sum()), pairs=o.groupby(['hh','shh']).meals.sum().round(0).to_dict()))
print(pd.DataFrame(rows).set_index('run').to_string())
