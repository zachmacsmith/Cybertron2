"""For each death with no death event: tells/talk addressed to the dead afterwards, and message lines naming them."""
from common import *
import collections, pyarrow.parquet as pq, zlib, re, json
for r in RUNS:
    c=changes(r); e=events(r)
    d=c[c.primitive=='die'].drop_duplicates('arguments')
    ev=e[e.kind=='death']
    silent={}; loud={}
    for row in d.itertuples():
        p=row.a['person']
        (loud if len(ev[(ev.day==row.day)&ev.text.str.contains(p,regex=False)]) else silent)[p]=(row.day,row.a['cause'])
    rq=pd.read_parquet(r+'/journal/requests.parquet'); rs=pd.read_parquet(r+'/journal/responses.parquet')
    par={k:v for k,v in zip(rs.key,rs.parsed)}
    for grp,name in ((silent,'silent'),(loud,'announced')):
        n=collections.Counter(); who=collections.defaultdict(set)
        for q in rq.itertuples():
            day=int(q.step.split('.')[0][1:])
            try: rep=json.loads(par.get(q.key) or '{}')
            except Exception: continue
            for t in (rep.get('tell') or []) if isinstance(rep,dict) else []:
                to=t.get('to') if isinstance(t,dict) else None
                if isinstance(to,str) and to in grp and day>grp[to][0]+1: n[to]+=1; who[to].add(q.agent)
        print(r[-30:],name,'deaths',len(grp),'| told-to-the-dead (2+ days after):',sum(n.values()),'messages, to',len(n),'dead, by',len(set().union(*who.values())) if who else 0,'tellers', n.most_common(4))
