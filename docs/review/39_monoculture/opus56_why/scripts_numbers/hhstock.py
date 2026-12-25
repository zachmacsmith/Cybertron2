from common import *
import sys
def hh_stock(r):
    g=T(r,'goods'); g=g[g.meals>0].copy()
    n=T(r,'nights'); hhday={(d,nm):h for d,nm,h in zip(n.day,n.name,n.household)}
    g['ahh']=[hhday.get((d,x)) for d,x in zip(g.day,g.actor)]
    def owner(s):
        return s
    st=g.store.fillna('?')
    g['kind']=st.str.split(':').str[0]
    # map non-hand stores to household by modal actor household
    m=g[g.kind!='hands'].dropna(subset=['ahh']).groupby('store').ahh.agg(lambda s:s.mode()[0]).to_dict()
    g['shh']=[hhday.get((d,s.split(':',1)[1])) if s.startswith('hands:') else m.get(s) for d,s in zip(g.day,st)]
    g['v']=g.meals.where(g.gain,-g.meals)
    return g
if __name__=='__main__':
    for r in sys.argv[1].split(','):
        g=hh_stock(r)
        # only main stores (houses/byres/hands); ignore piles/remains (in-field) separately
        g['loc']=g.kind.where(g.kind.isin(['hands','stock']),'field/other')
        t=g.groupby(['day','shh']).v.sum().unstack(fill_value=0).reindex(range(100),fill_value=0).cumsum()
        print('==',r,'(flows only; day-0 stock not included)'); print(t.iloc[[23,31,35,41,47,55,59,63,65,67,71,79,87,95]].round(0).to_string())
