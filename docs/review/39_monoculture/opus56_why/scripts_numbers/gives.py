from common import *
FOOD=None
for r in RUNS:
    a=T(r,'acts'); p=T(r,'people'); hh=dict(zip(p.name,p.household))
    n=T(r,'nights'); hhday={(d,nm):h for d,nm,h in zip(n.day,n.name,n.household)}
    g=a[a.verb=='give'].copy()
    g['fh']=[hhday.get((d,x),hh.get(x)) for d,x in zip(g.day,g.actor)]
    g['th']=[hhday.get((d,x),hh.get(x)) for d,x in zip(g.day,g['to'])]
    cross=g[(g.fh!=g.th)&g['to'].notna()]
    print(f"{SHORT[r]:14s} gives {len(g):4d} per100pd {100*len(g)/pdays(r):5.1f}  to-null {g['to'].isna().sum():4d}  cross-hh {len(cross):3d} qty {cross.qty.sum():7.1f}  first cross day {cross.day.min()}")
    if len(cross): print('    ', cross.groupby(['fh','th']).agg(n=('qty','size'),q=('qty','sum')).to_dict('index'))
    if len(cross): print('    items', cross.groupby('item').qty.sum().round(1).to_dict())
