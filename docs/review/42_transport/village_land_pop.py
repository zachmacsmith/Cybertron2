import json,os,collections as C,pandas as pd,pickle
import pyarrow.parquet as pq,pyarrow.compute as pc
from concurrent.futures import ProcessPoolExecutor as P
def one(r):
    b=f'hf/runs/{r}/'; s=json.load(open(b+'run.json'))['spec']; s=json.loads(s) if isinstance(s,str) else s
    p=pd.read_parquet(b+'tables/people.parquet'); t=pq.read_table(b+'journal/changes.parquet',columns=['day','primitive','arguments'])
    D=int(float(pc.max(pc.cast(t['day'],'int64')).as_py()))+1
    for c in('born','died'): p[c]=pd.to_numeric(p[c],errors='coerce')
    bi=p.born_in_run.astype(str)=='True'
    def alive(d): return int((((~bi)|(p.born<=d))&(p.died.isna()|(p.died>d))).sum())
    curve=[alive(d) for d in range(0,D,8)]+[alive(D-1)]
    cause=C.Counter(p.cause[p.died.notna()].astype(str))
    field={}; vill={n for n,v in s['nodes'].items() if any(x['cover']=='built' for x in v['parcels'].values())}
    F=sum(int(x.get('size',1)) for n in vill for x in s['nodes'][n]['parcels'].values() if x['cover']=='field')
    G=sum(int(x.get('size',1)) for v in s['nodes'].values() for x in v['parcels'].values() if x['cover']=='field')
    m=t.filter(pc.and_(pc.equal(t['primitive'],'set_share'),pc.match_substring(t['arguments'],'"sown"'))).to_pylist()
    S={}
    for x in m:
        g=json.loads(x['arguments']); v=g.get('value')
        if g.get('field')=='crop' and isinstance(v,dict): S[(g['parcel'],g['holder'],v.get('sown'))]=max(S.get((g['parcel'],g['holder'],v.get('sown')),0),float(v.get('area') or 0))
    yr=C.Counter()
    for (pa,h,d),a in S.items():
        if d is not None and d>=0: yr[int(d)//32]+=a
    return dict(run=r,D=D,start=alive(-1) if False else int((~bi).sum()),curve=curve,births=int(bi.sum()),cause=dict(cause),field=F,allfield=G,sown={k:round(v,1) for k,v in sorted(yr.items())})
if __name__=='__main__':
    rs=[r for r in sorted(os.listdir('hf/runs')) if os.path.exists(f'hf/runs/{r}/journal/changes.parquet') and os.path.exists(f'hf/runs/{r}/tables/people.parquet')]
    def go(r): return r
    with P(4) as e: O=list(e.map(one,rs,chunksize=2))
    pickle.dump(O,open('pop.pkl','wb'))
    T=C.Counter()
    for o in O:
        if o['D']>=80:
            T.update(o['cause']); print(o['run'][:44].ljust(44),o['D'],'pop',o['start'],'max',max(o['curve']),'end',o['curve'][-1],'births',o['births'],'field',o['field'],'sown/yr',list(o['sown'].values()),dict(C.Counter(o['cause']).most_common(4)))
    print(T.most_common(14))
