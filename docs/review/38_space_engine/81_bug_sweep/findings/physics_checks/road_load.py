"""Messages sent to someone on the road whose 'weight W of the C you can travel with' has W > C; and what came into their hands
on the day they set off, after the work step (evening) or earlier."""
from common import *
import collections, pyarrow.parquet as pq, zlib, re
for r in RUNS:
    c=changes(r)
    t=pq.read_table(r+'/journal/blobs.parquet'); B=dict(zip(t['sha'].to_pylist(),t['z'].to_pylist()))
    rq=pd.read_parquet(r+'/journal/requests.parquet')
    dep=c[c.primitive=='depart']
    out=[]
    for q in rq.itertuples():
        day=int(q.step.split('.')[0][1:])
        d=[x for x in dep.itertuples() if False]
        out.append(None)
    msgs={(q.agent,int(q.step.split('.')[0][1:])):q.message_sha for q in rq[rq.step.str.endswith('decide')].itertuples()}
    over=[]; n=0; ev=0
    for x in dep.itertuples():
        p=x.a['person']; sha=msgs.get((p,x.day+1))
        if not sha: continue
        m=re.search(r"weight ([\d.]+) of the ([\d.]+) you can",zlib.decompress(B[sha]).decode())
        if not m: continue
        n+=1; w,cap=float(m[1]),float(m[2])
        if w>cap:
            got=c[(c.day==x.day)&(c.primitive=='transfer')&c.arguments.str.contains('"dst":"hands:'+p+'"',regex=False)]
            over.append((p,x.day+1,w,cap,[(g.step.split('.')[1],g.a['item'],round(g.a['qty'],1),(g.cz or {}).get("verb"),(g.cz or {}).get("actor")) for g in got.itertuples()][-3:]))
    print(r[-30:],'departures with a next message',n,'over the limit',len(over),'of them received goods that day',sum(bool(o[4]) for o in over))
    for o in sorted(over,key=lambda o:o[3]-o[2])[:4]: print('    ',o)
