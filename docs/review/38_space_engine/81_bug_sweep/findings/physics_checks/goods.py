"""Replay every container's goods from run.json and the change rows; anything the engine let be taken that the replay does not
hold is goods that arrived with no change row (or a primitive this replay misreads). Hens: wild._seed gives 6 to a house with beds."""
from common import *
import collections
def replay(r, verbose=False):
    s=spec(r); c=changes(r)
    bal=collections.defaultdict(lambda: collections.defaultdict(float)); wear={}
    for n,a in s['agents'].items():
        for i,q in (a.get('holdings') or {}).items(): bal['hands:'+n][i]+=float(q)
    for b,x in s['buildings'].items():
        for i,q in (x.get('stock') or {}).items(): bal['stock:'+b][i]+=float(q)
    for b,x in s['buildings'].items():
        if (x.get('fittings') or {}).get('beds') and 'hen' not in bal['stock:'+b]: bal['stock:'+b]['hen']=6.0
    short=[]; need=collections.defaultdict(float)
    touched=set(); last=None
    def take(cid,item,q,row):
        bal[cid][item]-=q; touched.add((cid,item,row.day+1,row.step,row.primitive,(row.cz or {}).get('verb'),row.seq))
    def judge():
        for cid,item,day,step,p,verb,seq in sorted(touched,key=lambda x:x[-1]):
            h=bal[cid][item]
            if h<-2e-3 and not cid.startswith('remains'):
                short.append((cid,item,round(-h,3),day,step,p,verb,seq)); bal[cid][item]=0.0
        touched.clear()
    for row in c.itertuples():
        if row.step!=last: judge(); last=row.step
        p,a,res=row.primitive,row.a,row.res
        if p=='create': bal[a['dst']][a['item']]+=a['qty']
        elif p=='destroy': take(a['src'],a['item'],res if isinstance(res,(int,float)) else a['qty'],row)
        elif p=='transfer': take(a['src'],a['item'],a['qty'],row); bal[a['dst']][a['item']]+=a['qty']
        elif p=='lay': take(a['src'],a['item'],res,row)
        elif p=='unlay': bal[a['dst']][a['item']]+=res or 0
        elif p=='rot':
            for i,n in (res or {}).items(): bal[a['container']][i]-=n
        elif p=='wear' and res is True and a['item'] in ('crude tool','crude weapon','tool','weapon','harness','wooden plough','plough'):
            take(a['container'],a['item'],0,row)
        elif p=='die':
            h='hands:'+a['person']; dst='hands:'+a['to'] if a.get('to') else 'remains:of:'+a['person']
            for i,q in list(bal[h].items()):
                if q>1e-9: bal[dst][i]+=q
            bal[h].clear()
    judge()
    return short,bal,c
if __name__=='__main__':
    for r in RUNS:
        short,bal,c=replay(r)
        g=collections.defaultdict(list)
        for x in short: g[(x[0].split(':')[0],x[1],x[5])].append(x)
        print('##',r[-30:],len(short))
        for k,v in sorted(g.items(),key=lambda kv:-sum(x[2] for x in kv[1]))[:14]:
            print('   ',k,'n',len(v),'total short',round(sum(x[2] for x in v),2),'first',v[0])
