"""Every die row against the death events: who died with no event, and what was witnessed of it."""
from common import *
import collections
for r in RUNS:
    c=changes(r); e=events(r)
    ev=e[e.kind=='death']
    print('##',r[-45:],'die rows',(c.primitive=='die').sum(),'death events',len(ev))
    miss=collections.Counter()
    for row in c[c.primitive=='die'].itertuples():
        p=row.a['person']
        x=ev[(ev.day==row.day)&((ev.target==p)|(ev.actor==p)|ev.text.str.contains(p,regex=False))]
        if len(x)==0:
            y=e[(e.day==row.day)&e.text.str.contains(p+' ',regex=False)&e.text.str.contains('die|dead|kill|bear|body',regex=True)]
            miss[row.a['cause']]+=1
            if row.a['cause']!='starvation': print('   no death event',p,row.day+1,row.step,row.a['cause'],[t for t in y.text][:3])
    print('   no-event by cause',dict(miss))
