from common import *
for r in RUNS:
    g=T(r,'goods'); b=g[(g.source=='beasts killed or dead')&(g.meals>0)]
    ev=b.groupby(['day','why']).meals.sum().round(0)
    print(f"{SHORT[r]:14s}", ' '.join(f"d{d}:{w.replace('slaughter','sl').replace('a dead ','dead-')}:{int(v)}" for (d,w),v in ev.items()))
    a=T(r,'acts'); 
    m=a[a.craft=='milk']; print('     milk acts',len(m),'herd acts',(a.craft=='herd').sum(), 'slaughter acts', (a.craft=='slaughter').sum())
