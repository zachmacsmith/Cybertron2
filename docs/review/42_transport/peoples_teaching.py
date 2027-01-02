# how often a craft was learnt from one's own people and from the other, in stored runs with two peoples. Run in a folder of runs.
import os, collections, json, pyarrow.parquet as pq
C = collections.Counter()
for r in sorted(os.listdir('.')):
    d = r + '/tables/'
    if not os.path.exists(d + 'happenings.parquet'): continue
    P = {x['name']: x['people'] for x in pq.read_table(d + 'people.parquet', columns=['name', 'people']).to_pylist()}
    if len({v for v in P.values() if v}) < 2: continue
    C['runs'] += 1
    for x in pq.read_table(d + 'happenings.parquet').to_pylist():
        a, b = P.get(x['who']), P.get(x['other'])
        if x['kind'] == 'learnt' and a and b: C['own people' if a == b else 'the other people'] += 1
print(dict(C))
