import json,os,sys,collections as C,pandas as pd
sys.path.insert(0,'/home/user/Cybertron2')
import pyarrow.parquet as pq,pyarrow.compute as pc
from concurrent.futures import ProcessPoolExecutor as P
def one(r):
    b=f'hf/runs/{r}/'; s=json.load(open(b+'run.json'))['spec']; s=json.loads(s) if isinstance(s,str) else s
    vill={n for n,v in s['nodes'].items() if any(x['cover']=='built' for x in v['parcels'].values())}
    node={pid:n for n,v in s['nodes'].items() for pid in v['parcels']}
    F={pid:int(x.get('size',1)) for n in vill for pid,x in s['nodes'][n]['parcels'].items() if x['cover']=='field'}
    p=pd.read_parquet(b+'tables/people.parquet'); 
    for c in('born','died'): p[c]=pd.to_numeric(p[c],errors='coerce')
    bi=p.born_in_run.astype(str)=='True'
    t=pq.read_table(b+'journal/changes.parquet',columns=['day','primitive','arguments'])
    m=t.filter(pc.and_(pc.equal(t['primitive'],'set_share'),pc.match_substring(t['arguments'],'"sown"'))).to_pylist()
    S={}; 
    for x in m:
        g=json.loads(x['arguments']); v=g.get('value')
        if g.get('field')=='crop' and isinstance(v,dict):
            k=(g['parcel'],g['holder'],v.get('sown')); o=S.setdefault(k,{'a':0,'e':0,'crop':v.get('crop'),'f':False}); o['a']=max(o['a'],float(v.get('area') or 0)); o['e']=max(o['e'],int(x['day'])); o['f']|=bool(v.get('failed'))
    G=C.Counter()
    for x in t.filter(pc.and_(pc.equal(t['primitive'],'create'),pc.match_substring(t['arguments'],'"grain"'))).to_pylist():
        g=json.loads(x['arguments'])
        if g.get('item')=='grain': G[int(x['day'])//32]+=float(g.get('qty') or 0)
    D=100; rows=[]
    st=C.Counter(int(d)//8 for d in p.died[p.cause.astype(str)=='starvation'])
    use=[]
    for d in range(4,D,8):
        st_=sum(o['a'] for (pa,h,sw),o in S.items() if sw is not None and sw<=d<=o['e'] and pa in F)
        al=int((((~bi)|(p.born<=d))&(p.died.isna()|(p.died>d))).sum())
        use.append((al,round(st_/sum(F.values())*100),st[d//8]))
    out=sum(o['a'] for (pa,h,sw),o in S.items() if sw is not None and sw>=0 and pa not in F)
    return r,sum(F.values()),use,{k:round(v) for k,v in sorted(G.items())},round(out,1),sum(o['f'] for o in S.values()),len(S)
if __name__=='__main__':
    rs=[r for r in sorted(os.listdir('hf/runs')) if r.startswith(('wealdmarch_','m1b_opus','m5_opus56','narrowdale_9','narrowdale_10')) and os.path.exists(f'hf/runs/{r}/journal/changes.parquet')]
    with P(4) as e:
        for r,F,u,G,out,f,n in e.map(one,rs):
            print(r[:42],'| fields',F,'| per season (alive, % fields under crop, starved):',' '.join(f'{a}/{b}%/{c}' for a,b,c in u),'| grain/yr',list(G.values()),'| sown beyond villages/new',out)
