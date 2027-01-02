import pandas as pd,glob,pyarrow.parquet as pq,pyarrow as pa,pyarrow.compute as pc,zlib,sys
def J(run): return glob.glob(f"/home/user/sweep/data/runs/wealdmarch_{run}_*/journal")[0]
_c={}
def load(run):
    if run not in _c:
        j=J(run); _c[run]=(pd.read_parquet(j+"/requests.parquet"), pq.read_table(j+"/blobs.parquet"), pd.read_parquet(j+"/responses.parquet").set_index('key'))
    return _c[run]
def msg(run,key):
    rq,t,rs=load(run); sha=rq[rq.key==key].message_sha.iloc[0]
    return zlib.decompress(t.filter(pc.equal(t["sha"],sha))["z"][0].as_py()).decode()
