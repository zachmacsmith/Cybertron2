from common import *
import json
for r in RUNS:
    p=T(r,'people'); b=p[p.born_in_run].copy()
    par=b.parents.apply(lambda s: json.loads(s) if isinstance(s,str) else list(s) if s is not None else [])
    b['mother']=par.apply(lambda l: l[0] if l else None)
    # mother founder or run-born
    rb=set(p[p.born_in_run].name)
    b['gen2']=b.mother.isin(rb)
    surv30=((b.died.isna())|(b.died>b.born+30)).sum()
    print(f"{SHORT[r]:14s} births {len(b):2d} byHH {b.household.value_counts().to_dict()} mothers {b.mother.value_counts().to_dict()} 2nd-gen births {b.gen2.sum()} lived>=30d or alive {surv30}  born-pd {len(alive_nights(r)[alive_nights(r).name.isin(rb)])}")
