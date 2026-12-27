"""At each departure row: the weight in hand (replayed from the change rows) against the carry limit for that road
(foot 10, + best pack or cart (cart only on a track), or an ox led with them)."""
from common import *
import collections, sys
sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/eng/wm')
from cybertron2.engine.data import ITEMS, PHYSICS
for r in RUNS:
    s=spec(r); c=changes(r)
    track={f"road:{e[0]}-{e[1]}": 'track' in e[3:] for e in (s.get('roads') or s.get('edges'))}
    bal=collections.defaultdict(lambda: collections.defaultdict(float))
    for n,a in s['agents'].items():
        for i,q in (a.get('holdings') or {}).items(): bal[n][i]+=float(q)
    def add(cid,i,q):
        if isinstance(cid,str) and cid.startswith('hands:'): bal[cid[6:]][i]+=q
    rows=list(c.itertuples()); n=0; over=[]; kids=set()
    for k,row in enumerate(rows):
        p,a=row.primitive,row.a
        if p=='born': kids.add(row.res)
        elif p=='create': add(a['dst'],a['item'],a['qty'])
        elif p=='destroy': add(a['src'],a['item'],-row.res)
        elif p=='transfer': add(a['src'],a['item'],-a['qty']); add(a['dst'],a['item'],a['qty'])
        elif p=='lay': add(a['src'],a['item'],-row.res)
        elif p=='unlay': add(a['dst'],a['item'],row.res or 0)
        elif p=='die': bal[a['person']].clear()
        elif p=='depart' and row.step.endswith('night') or p=='depart' and row.step.endswith('work'):
            name=a['person']
            if name in kids: continue
            g=bal[name]; load=sum(q*float(ITEMS[i]['weight']) for i,q in g.items() if q>1e-9)
            cap=float(PHYSICS['carry']['foot'])+max((ITEMS[i].get('carry',0) for i,q in g.items() if q>=1 and ITEMS[i].get('carry') and (track[a['road']] or not ITEMS[i].get('track'))),default=0)
            ox=any(x.primitive=='set' and x.a['ref'][0]=='herd' and x.a['field']=='with' and x.a['value']==name for x in rows[k:k+40])
            if ox: cap=max(cap,100.0)
            n+=1
            if load>cap+0.05: over.append((name,row.day+1,row.step,round(load,1),cap,{i:round(q,1) for i,q in g.items() if q*ITEMS[i]['weight']>2}))
    big=[o for o in over if o[3]>2*o[4]]
    print(r[-30:],'departures',n,'over the limit',len(over),'more than twice it',len(big),'people',len({o[0] for o in over}))
    for o in sorted(over,key=lambda o:o[4]-o[3])[:4]: print('    ',o)
    how=collections.Counter()
    for o in over:
        name,day=o[0],o[1]-1
        got=[x for x in rows if x.day==day and x.primitive=='transfer' and x.a['dst']=='hands:'+name]
        others=[x for x in got if (x.cz or {}).get('actor')!=name]
        how['given by another that day' if others else 'own take/move that day' if got else 'nothing new that day']+=1
    print('     how the load came:',dict(how))
