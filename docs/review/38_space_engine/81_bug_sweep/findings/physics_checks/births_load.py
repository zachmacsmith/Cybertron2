"""Births (sex, age, partner present at conception) and loads carried on setting out (foot + best pack or cart)."""
from common import *
from goods import replay
import collections, sys
sys.path.insert(0,'/home/user/eng/wm'); sys.dont_write_bytecode=True
from cybertron2.engine.data import ITEMS, PHYSICS
for r in RUNS:
    s=spec(r); c=changes(r); ag=s['agents']
    sex={n:a.get('sex') for n,a in ag.items()}; born={n:a.get('born') for n,a in ag.items()}
    dead={}; V=collections.Counter(); ex=collections.defaultdict(list)
    bal=collections.defaultdict(lambda: collections.defaultdict(float))
    for n,a in ag.items():
        for i,q in (a.get('holdings') or {}).items(): bal[n][i]+=float(q)
    for row in c.itertuples():
        p,a,res=row.primitive,row.a,row.res
        def add(cid,i,q):
            if isinstance(cid,str) and cid.startswith('hands:'): bal[cid[6:]][i]+=q
        if p=='create': add(a['dst'],a['item'],a['qty'])
        elif p=='destroy': add(a['src'],a['item'],-res)
        elif p=='transfer': add(a['src'],a['item'],-a['qty']); add(a['dst'],a['item'],a['qty'])
        elif p=='lay': add(a['src'],a['item'],-res)
        elif p=='unlay': add(a['dst'],a['item'],res or 0)
        elif p=='born':
            sex[res]=None; born[res]=row.day
            m,f=a['mother'],a.get('father')
            if f and sex.get(f) not in ('m',None): V['father not male']+=1
            if sex.get(m) not in ('f',None): V['mother not female']+=1
            if m in dead: V['born of dead mother']+=1
        elif p=='die': dead[a['person']]=row.day; bal[a['person']].clear()
        elif p=='depart':
            n=a['person']; g=bal[n]
            cap=float(PHYSICS['carry']['foot'])+max((ITEMS[i].get('carry',0) for i in g if g[i]>=1 and ITEMS[i].get('carry')),default=0)
            load=sum(q*float(ITEMS[i].get('weight',1)) for i,q in g.items() if q>0 and not (ITEMS[i].get('carry')))
            if load>cap+0.5: V['set out over capacity']+=1; ex['over'].append((n,row.day+1,row.step,round(load,1),cap,{i:round(q,1) for i,q in g.items() if q>0.05}))
    print(r[-30:],'births',int((c.primitive=='born').sum()),dict(V),ex['over'][:3])
