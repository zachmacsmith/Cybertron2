"""Concerned people who were never shown a death: were they at the death's node that night?"""
from common import *
import collections, pyarrow.parquet as pq, zlib, re, json
exec(open('death_told.py').read().split("for r in RUNS:")[0])
def positions(r,c):
    s=spec(r); bnode={p:n for n,x in s['nodes'].items() for p in (x.get('parcels') or {})}
    start={}
    for n,a in s['agents'].items():
        h=a.get('household'); start[n]=None
    return
for r in RUNS:
    c=changes(r); e=events(r); ev=e[e.kind=='death']
    t=pq.read_table(r+'/journal/blobs.parquet'); B=dict(zip(t['sha'].to_pylist(),t['z'].to_pylist()))
    rq=pd.read_parquet(r+'/journal/requests.parquet')
    msgs=collections.defaultdict(list)
    for q in rq.itertuples(): msgs[q.agent].append((int(q.step.split('.')[0][1:]),q.step,q.message_sha))
    # node of each person at each night: the node in the header of their next morning's message is not stored, so use depart/arrive/born rows
    moves=collections.defaultdict(list)
    mother={}
    for row in c[c.primitive.isin(['depart','arrive','born','die','harm','set'])].itertuples():
        a=row.a
        if row.primitive in('depart','arrive'): moves[a['person']].append((row.seq,row.day,row.primitive,row.place))
        p=a.get('person') or (a.get('ref') or [None,None])[1]
        if p and row.primitive in('harm','set'): moves[p].append((row.seq,row.day,'at',row.place))
    res=collections.Counter(); ex=[]
    for row in ev.itertuples():
        m=re.match(r"(.+?)(?:, an? \w+,)? died",row.text)
        if not m: continue
        name=m.group(1)
        for p in json.loads(row.concerns):
            later=[s for d,_,s in msgs.get(p,[]) if d>row.day]
            if not later: continue
            got=any(re.search(re.escape(name)+r"(, an? \w+,)? (died|is dead)|"+re.escape(name)+r"'s body",zlib.decompress(B[s]).decode()) for s in later[:6])
            if got: continue
            pos=[x for x in moves[p] if x[1]<=row.day]
            where = pos[-1][3] if pos else None
            res['at the death\'s node' if where==row.place else 'elsewhere']+=1
            if where==row.place and len(ex)<5: ex.append((p,name,row.day+1,row.text))
    print(r[-30:],dict(res),ex)
