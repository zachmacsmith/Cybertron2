from common import *
import sys
lo,hi=int(sys.argv[1]),int(sys.argv[2])
runs=sys.argv[3].split(',') if len(sys.argv)>3 else RUNS
for r in runs:
    g=T(r,'goods'); g=g[(g.day>=lo)&(g.day<=hi)&(g.meals>0)&g.gain]
    n=T(r,'nights'); hhday={(d,nm):h for d,nm,h in zip(n.day,n.name,n.household)}
    p=T(r,'people'); hh=dict(zip(p.name,p.household))
    g=g.copy(); g['hh']=[hhday.get((d,x),hh.get(x,'?')) for d,x in zip(g.day,g.actor)]
    t=g[g.source!='made'].pivot_table(index='hh',columns='source',values='meals',aggfunc='sum',fill_value=0).round(0)
    pdh=alive_nights(r,lo,hi).groupby('household').size()
    t['pd']=pdh; t['got/pd']=(t.drop(columns='pd').sum(axis=1)/t.pd).round(2)
    print('==',r,lo,hi); print(t.to_string())
