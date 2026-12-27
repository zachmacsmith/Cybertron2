"""What each beast covered ('cached') as its kill: the thing, what it was, where it lay, and the deaths and hurts that followed there."""
from common import *
import collections
for r in RUNS:
    c=changes(r)
    made={}   # cid -> description
    for row in c.itertuples():
        a=row.a
        if row.primitive=='new_thing': made[row.res]=(a['kind'],a.get('of'),row.day+1,a.get('parcel'))
        if row.primitive=='die':
            made['body:'+a['person']]=(row.day+1,a['cause'])
    cached=c[(c.primitive=='set_thing')&c.arguments.str.contains('"field":"cached"')]
    deaths=c[(c.primitive=='die')&c.arguments.str.contains('at its kill')].drop_duplicates('arguments')
    print('##',r[-30:],'cache rows',len(cached),'bear-kill deaths',len(deaths))
    seen=set()
    for row in cached.itertuples():
        cid=row.a['cid']
        if cid in seen: continue
        seen.add(cid)
        if cid.startswith('remains:'):
            seq=int(cid.split(':')[1])
        print('    ',row.day+1,row.place,cid,row.a['value']['kind'],made.get(cid,'(remains of a person: made by die)'),
              'destroyed goods:',[ (x.a['item'],x.a['why']) for x in c[(c.primitive=='destroy')&c.arguments.str.contains('"'+cid+'"')].head(2).itertuples()])
