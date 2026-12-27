"""'At <place>, a <beast> rose from where it lay by its kill' lines whose place is a building (all runs, evening messages)."""
from common import *
import pyarrow.parquet as pq,zlib,re,collections
for r in RUNS:
    s=spec(r); names={b['name'] for b in s['buildings'].values()}
    rq=pd.read_parquet(r+'/journal/requests.parquet'); t=pq.read_table(r+'/journal/blobs.parquet'); B=dict(zip(t['sha'].to_pylist(),t['z'].to_pylist()))
    n=collections.Counter(); who=collections.defaultdict(set)
    for q in rq[rq.step.str.endswith('evening')].drop_duplicates(['step','agent']).itertuples():
        for place,beast in re.findall(r"At ([^,.]+), (an? [a-z ]+?) rose from where it lay by its kill",zlib.decompress(B[q.message_sha]).decode()):
            if place in names: n[(place,beast)]+=1; who[(place,beast)].add(q.agent)
    print(r[-30:],{k:(v,len(who[k])) for k,v in n.items()})
