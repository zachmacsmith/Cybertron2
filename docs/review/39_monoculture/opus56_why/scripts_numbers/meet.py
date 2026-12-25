from common import *
for r in RUNS:
    n=alive_nights(r)
    home=n[n.day==0].groupby('household')['at'].agg(lambda s:s.mode()[0]).to_dict()
    # person-nights away from home node
    n=n.copy(); n['home']=n.household.map(home)
    away=(n['at']!=n['home']).sum()
    # co-location: nights where a node holds >1 household
    co=n.groupby(['day','at']).household.nunique()
    co=co[co>1]
    pairs=set()
    for (d,at),_ in co.items():
        hs=sorted(n[(n.day==d)&(n['at']==at)].household.unique()); pairs.add(tuple(hs))
    first=co.index.get_level_values(0).min() if len(co) else None
    print(f"{SHORT[r]:14s} home={home} away-nights={away} ({away/len(n):.2f}) mixed node-nights={len(co)} first={first} pairs={pairs}")
