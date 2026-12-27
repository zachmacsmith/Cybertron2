"""For each death with a death event: did each person in its `concerns` list ever get a message containing the death line?"""
from common import *
import collections, pyarrow.parquet as pq, zlib, re, json
for r in RUNS:
    c=changes(r); e=events(r); ev=e[e.kind=='death']
    t=pq.read_table(r+'/journal/blobs.parquet'); B=dict(zip(t['sha'].to_pylist(),t['z'].to_pylist()))
    rq=pd.read_parquet(r+'/journal/requests.parquet')
    msgs=collections.defaultdict(list)
    for q in rq.itertuples(): msgs[q.agent].append((int(q.step.split('.')[0][1:]),q.message_sha))
    res=collections.Counter(); ex=collections.defaultdict(list)
    dead=set()
    for row in ev.itertuples():
        con=json.loads(row.concerns)
        name=json.loads(row.cause) if False else None
        m=re.match(r"(.+?)(?:, an? \w+,)? died",row.text)
        if not m: continue
        name=m.group(1)
        cause=row.text.split(', of ')[-1] if ', of ' in row.text else 'no cause'
        for p in con:
            later=[s for d,s in msgs.get(p,[]) if d>row.day]
            if not later: continue
            got=any(re.search(re.escape(name)+r"(, an? \w+,)? (died|is dead)|"+re.escape(name)+r"'s body",zlib.decompress(B[s]).decode()) for s in later[:6])
            k=(row.step.split('.')[1], 'told' if got else 'NOT told'); res[k]+=1
            if not got: ex[k].append((p,name,row.day+1,row.text))
    print('##',r[-30:],dict(res))
    for k,v in ex.items(): print('    ',k,v[:3])
