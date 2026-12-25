from common import *
import numpy as np
print('alive at day (start) 0,5,10,..')
days=list(range(0,100,5))
for r in RUNS:
    n=T(r,'nights'); a=n[n.alive].groupby('day').size()
    print(f'{SHORT[r]:16s}',' '.join(f'{a.get(d,0):3d}' for d in days))
print('\nbirths by day of birth (born_in_run)')
for r in RUNS:
    p=T(r,'people'); b=p[p.born_in_run].born.sort_values().tolist()
    print(f'{SHORT[r]:16s}',b)
print('\nconceptions per happenings')
for r in RUNS:
    h=T(r,'happenings'); print(SHORT[r], h.kind.value_counts().to_dict())
print('\ndeaths: starvation days')
for r in RUNS:
    p=T(r,'people'); s=p[p.cause.isin(['starvation','hunger'])]
    print(f'{SHORT[r]:16s}', sorted(s.died.astype(int).tolist()), ' founders starved:',(~s.born_in_run).sum(),'babies starved:',s.born_in_run.sum())
