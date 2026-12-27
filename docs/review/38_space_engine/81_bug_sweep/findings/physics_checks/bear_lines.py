"""'At <place>, a brown bear rose ...' lines in run 11's evening messages, by day and place (hurt or backed away)."""
from msg import *
import re,collections
rq,t,rs=load('11')
B=dict(zip(t['sha'].to_pylist(),t['z'].to_pylist()))
n=collections.Counter(); people=collections.defaultdict(set)
for q in rq[rq.step.str.endswith('evening')].drop_duplicates(['step','agent']).itertuples():
    m=zlib.decompress(B[q.message_sha]).decode(); d=int(q.step.split('.')[0][1:])
    for place,how in re.findall(r"At ([^,.]+), a brown bear rose from where it lay by its kill(; it struck| and stood over)",m):
        n[(d+1,place,'hurt' if 'struck' in how else 'backed off')]+=1; people[place].add(q.agent)
for k,v in sorted(n.items()): print(k,v)
print({k:len(v) for k,v in people.items()})
