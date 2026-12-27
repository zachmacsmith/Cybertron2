"""Changes that involve a person after the death row: as actor, as hands (src/dst), or as subject."""
from common import *
import collections
for r in RUNS:
    c=changes(r); dead={}; hit=collections.defaultdict(list)
    for row in c.itertuples():
        a,cz=row.a,row.cz or {}
        act=cz.get('actor')
        if act in dead: hit['dead actor '+row.primitive].append((act,dead[act][0]+1,row.day+1,row.step,row.seq,row.arguments[:120],cz.get('verb')))
        for k in ('src','dst','container'):
            v=a.get(k)
            if isinstance(v,str) and v.startswith('hands:') and v[6:] in dead: hit['dead hands %s %s'%(row.primitive,k)].append((v[6:],dead[v[6:]][0]+1,row.day+1,row.step,act,row.arguments[:120]))
        p=a.get('person')
        if p in dead and row.primitive!='die': hit['dead subject %s %s'%(row.primitive,a.get('field',''))].append((p,dead[p][0]+1,row.day+1,row.step))
        if row.primitive=='born' and (a['mother'] in dead or a.get('father') in dead): hit['born of dead %s'%('mother' if a['mother'] in dead else 'father')].append((a,row.day+1,dead.get(a.get('father'),(0,))[0]+1))
        if row.primitive=='die':
            if a['person'] in dead: hit['dies twice'].append((a['person'],row.day+1,a['cause']))
            dead.setdefault(a['person'],(row.day,a['cause']))
    print('##',r[-45:])
    for k,v in sorted(hit.items()): print('  ',k,len(v),'people',len({x[0] for x in v if isinstance(x[0],str)}),v[:3])
