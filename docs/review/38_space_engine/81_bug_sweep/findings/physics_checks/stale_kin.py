"""Messages that say 'Your partner: X.' when X has been dead two days or more."""
from common import *
import collections, pyarrow.parquet as pq, zlib, re
for r in RUNS:
    c=changes(r); e=events(r); ev=e[e.kind=='death']
    dead={}
    for row in c[c.primitive=='die'].itertuples():
        p=row.a['person']
        dead.setdefault(p,(row.day,row.a['cause'],bool(len(ev[(ev.day==row.day)&ev.text.str.contains(p,regex=False)]))))
    t=pq.read_table(r+'/journal/blobs.parquet'); B=dict(zip(t['sha'].to_pylist(),t['z'].to_pylist()))
    rq=pd.read_parquet(r+'/journal/requests.parquet')
    bad=collections.defaultdict(set); n=collections.Counter(); total=0
    for q in rq.itertuples():
        day=int(q.step.split('.')[0][1:]); m=zlib.decompress(B[q.message_sha]).decode()
        for x in re.findall(r"Your partner: ([^.\n]+)\.",m):
            total+=1
            if x in dead and day>dead[x][0]+1:
                k='announced' if dead[x][2] else 'silent'; n[k]+=1; bad[k].add((q.agent,x,dead[x][1]))
    print(r[-30:],'partner lines',total,'stale',dict(n),{k:(len(v),sorted(v)[:4]) for k,v in bad.items()})
