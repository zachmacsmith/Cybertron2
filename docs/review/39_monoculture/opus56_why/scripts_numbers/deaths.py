from common import *
for r in RUNS[:6]:
    p=T(r,'people')
    print('==',r)
    d=p[p.died.notna()].sort_values('died')
    for _,x in d.iterrows():
        print(f"  d{int(x.died):3d} {x['name']:10s} {x.household:8s} born{x.born:4d} {'B' if x.born_in_run else 'F'} {x.stage:6s} {x.cause}")
