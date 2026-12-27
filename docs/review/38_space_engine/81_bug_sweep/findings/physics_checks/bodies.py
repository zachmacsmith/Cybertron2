"""Where the messages say the body of each person killed away from home (bear, mushrooms) lies, and at which parcel they were killed."""
from common import *
import collections, pyarrow.parquet as pq, zlib, re, json
for r in RUNS:
    c=changes(r)
    d=c[(c.primitive=='die')&c.arguments.str.contains('bear|mushroom')].drop_duplicates('arguments')
    if not len(d): continue
    t=pq.read_table(r+'/journal/blobs.parquet'); txt=[zlib.decompress(z).decode() for z in t['z'].to_pylist()]
    s=spec(r)
    for row in d.itertuples():
        p=row.a['person']; where=collections.Counter()
        for m in txt:
            for x in re.findall(r"(?:body|grave) of "+re.escape(p)+r" (?:lies )?((?:in|at|on) [A-Z][\w' ]+?)(?:,| under| \(| beside|\.|;)",m): where[x]+=1
        prev=c[(c.seq<row.seq)&(c.day==row.day)&c.cause.str.contains('"'+p+'"',na=False)]
        print(r[-30:],p,'died day',row.day+1,row.cz.get('verb'),'at',row.place,'| acts before that day:',sorted({x['verb'] for x in prev.cz}),'| body shown:',where.most_common(3))
