"""Replay herd roles and counts: count == cows+oxen+bulls+young at each step end, nothing negative, and count changes explained."""
from common import *
import collections
ROLES=('cows','oxen','bulls','young')
for r in RUNS:
    s=spec(r); c=changes(r)
    H={k:{**{x:int(v.get(x,0)) for x in ROLES},'count':int(v.get('count',sum(int(v.get(x,0)) for x in ROLES))),'in_milk':float(v.get('in_milk',0))} for k,v in s['herds'].items()}
    bad=[];last=None;told=set()
    def judge(step):
        for k,h in H.items():
            n=sum(h[x] for x in ROLES)
            for why,cond in (('count!=roles',h['count']!=n),('negative',min(h[x] for x in ROLES)<0 or h['count']<0),('milk>cows',h['in_milk']>h['cows']+1e-3)):
                if cond and (k,why) not in told: told.add((k,why)); bad.append((why,k,step,dict(h)))
    for row in c.itertuples():
        if row.step!=last and last: judge(last)
        last=row.step
        p,a=row.primitive,row.a
        if p=='new_herd': H[row.res]={**{x:0 for x in ROLES},'count':0,'in_milk':0.0}
        elif p=='split_herd':
            take=a['take']; par=H[a['like']]; milk=min(par['in_milk'],take.get('cows',0))
            H[row.res]={**{x:int(take.get(x,0)) for x in ROLES},'count':sum(take.values()),'in_milk':milk}
            for x,q in take.items(): par[x]-=q
            par['in_milk']-=milk; par['count']=sum(par[x] for x in ROLES)
        elif p=='set' and a['ref'][0]=='herd' and a['field'] in ROLES+('count','in_milk'):
            H.setdefault(a['ref'][1],{**{x:0 for x in ROLES},'count':0,'in_milk':0.0})[a['field']]=a['value']
    judge(last)
    tot0=sum(sum(int(v.get(x,0)) for x in ROLES) for v in s['herds'].values()); tot=sum(h['count'] for h in H.values())
    print('##',r[-30:],'beasts',tot0,'->',tot,'violations',len(bad),collections.Counter(b[0] for b in bad))
    for b in bad[:6]: print('    ',b)
