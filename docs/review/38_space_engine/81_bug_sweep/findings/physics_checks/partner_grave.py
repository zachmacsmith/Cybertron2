"""Messages that list the body or grave of X and also say 'Your partner: X.'"""
from common import *
import pyarrow.parquet as pq,zlib,re,collections
for r in RUNS:
    rq=pd.read_parquet(r+'/journal/requests.parquet')
    t=pq.read_table(r+'/journal/blobs.parquet'); B=dict(zip(t['sha'].to_pylist(),t['z'].to_pylist()))
    n=0; who=collections.Counter()
    for q in rq.itertuples():
        m=zlib.decompress(B[q.message_sha]).decode()
        for x in re.findall(r"Your partner: ([^.\n]+)\.",m):
            if re.search(r"(body|grave) of "+re.escape(x)+r"\b",m): n+=1; who[(q.agent,x)]+=1
    print(r[-30:],n,'messages;',len(who),'people',who.most_common(3))
