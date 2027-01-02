import json,os,collections as C,pandas as pd
import pyarrow as pa,pyarrow.parquet as pq,pyarrow.compute as pc
from concurrent.futures import ProcessPoolExecutor as P
def find(o,k='grain'):
    return sum((float(v) if (a==k and isinstance(v,(int,float))) else find(v,k)) for a,v in o.items()) if isinstance(o,dict) else 0
def one(r):
    b=f'hf/runs/{r}/'; s=json.load(open(b+'run.json'))['spec']; s=json.loads(s) if isinstance(s,str) else s
    init={k:float((v.get('stock') or {}).get('grain',0)) for k,v in s['buildings'].items()}; hh={k:v.get('household') for k,v in s['buildings'].items()}
    live={h:(v.get('livelihoods') or ['?']) for h,v in s['skills']['households'].items()}
    i0=sum(init.values()); ag=sum(float(((a.get('stock') or a.get('hands') or {}) if isinstance(a.get('stock') or a.get('hands') or {},dict) else {}).get('grain',0)) for a in s['agents'].values())
    t=pq.read_table(b+'journal/changes.parquet',columns=['day','primitive','arguments'])
    m=t.filter(pc.and_(pc.is_in(t['primitive'],pa.array(['create','destroy'])),pc.match_substring(t['arguments'],'"item":"grain"'))).to_pylist()
    d=C.Counter()
    for x in m: d[int(x['day'])]+=(1 if x['primitive']=='create' else -1)*float(json.loads(x['arguments']).get('qty') or 0)
    cur=i0+ag; S=[]
    for k in range(100):
        cur+=d[k]; S.append(cur)
    p=pd.read_parquet(b+'tables/people.parquet'); q=p[p.cause.astype(str)=='starvation']; dd=pd.to_numeric(q.died).astype(int)
    L=C.Counter('farmer' if 'farmer' in live.get(h,[]) else 'other' for h in q.household)
    al=p[p.born_in_run.astype(str)!='True']; N=C.Counter('farmer' if 'farmer' in live.get(h,[]) else 'other' for h in al.household)
    return r,round(i0+ag),[round(S[i]) for i in range(7,100,8)],[int(((dd>=i)&(dd<i+8)).sum()) for i in range(0,97,8)],dict(L),dict(N),round(float(pd.Series([S[x] for x in dd]).median())) if len(dd) else None
if __name__=='__main__':
    rs=[r for r in sorted(os.listdir('hf/runs')) if r.startswith('wealdmarch') and os.path.exists(f'hf/runs/{r}/tables/people.parquet')]
    with P(4) as e:
        for r,i,S,q,L,N,md in e.map(one,rs): print(r[:40],'start',i,'grain in world at season end',S,'starved',q,'starved by',L,'began as',N,'median world grain on a starving day',md)
