from common import *
for r in RUNS[:6]:
    a=T(r,'acts'); n=T(r,'nights'); hhday={(d,nm):h for d,nm,h in zip(n.day,n.name,n.household)}
    f=a[a.craft.isin(['sow','reap','hoe','manure','weed','fence','plough','guard the field','pest work','clear'])].copy()
    f['hh']=[hhday.get((d,x),'?') for d,x in zip(f.day,f.actor)]
    f['yr']=f.day//32
    t=f.pivot_table(index=['yr','hh'],columns='craft',values='day',aggfunc='size',fill_value=0)
    print('==',r); print(t.to_string())
    print('  acts at another household home node:', f[(f.hh=='Fell')&(f.node=='Lowbury')].shape[0], 'Fell at Lowbury;', f[(f.hh=='Holt')&(f.node=='Holtmouth')].shape[0],'Holt at Holtmouth;',f[(f.hh=='Meade')&(f.node!='Lowbury')].node.value_counts().to_dict())
