from common import *
import json
for r in RUNS:
    p=T(r,'people'); n=T(r,'nights')
    first_hh=n.sort_values('day').groupby('name').household.first().to_dict()
    pairs=set()
    for _,x in p.iterrows():
        if isinstance(x.partner,str) and x.partner:
            pairs.add(tuple(sorted([x['name'],x.partner])))
    # parents of run-born give actual couples that bred
    par=[tuple(sorted(json.loads(s))) for s in p[p.born_in_run].parents if isinstance(s,str)]
    bred={}
    for q in par: bred[q]=bred.get(q,0)+1
    cross=[(a,b,first_hh.get(a),first_hh.get(b)) for a,b in pairs if first_hh.get(a)!=first_hh.get(b)]
    print(f"{SHORT[r]:14s} final partner pairs {len(pairs)} cross-household {cross}")
    print(f"{'':14s} breeding couples {bred}")
