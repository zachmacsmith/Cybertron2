from common import *
import sys
lo,hi=int(sys.argv[1]),int(sys.argv[2])
CAT={'fish':['angle','fish by hand','trap in water','gill net','wicker trap','fishing rod','weir','hand line','net'],
 'farm':['sow','reap','hoe','plough','manure','weed','fence','guard the field','pest work','clear','dung','select seed','grind','hand mill'],
 'herd':['herd','milk','slaughter','hay','stalls','drive'],
 'hunt':['hunt the wild','snare','stalk','snares','crude weapon','make clappers'],
 'forage':['gather wild food'],
 'preserve':['hot smoke meat','hot smoke fish','dry fish','dry meat','salt fish','salt meat','smoke fish','smoke meat','salt pan','smoke racks','dry'],
 'fuel/build':['firewood','fell','cut withies','twist cord','repair','beds','build','small room','bedroll','tent','pack','shut','camp','mend gear','crude tool','paint','mine'],
 'care':['care','bury'],
}
inv={c:k for k,v in CAT.items() for c in v}
rows=[]
for r in RUNS:
    a=T(r,'acts'); a=a[(a.day>=lo)&(a.day<=hi)&(a.verb!='give')&(a.verb!='take')&(a.verb!='accept')&(a.verb!='write')]
    c=a.craft.map(inv).fillna('other')
    pdv=pdays(r,lo,hi)
    d=(c.value_counts()/pdv).round(3).to_dict(); d['run']=SHORT[r]; d['acts/pd']=round(len(a)/pdv,2)
    rows.append(d)
df=pd.DataFrame(rows).set_index('run').fillna(0)
print(f'work acts per person-day by kind, days {lo}-{hi}'); print(df[['acts/pd','fish','farm','herd','hunt','forage','preserve','fuel/build','care','other']].to_string())
a=T('m5_opus56','acts'); print(a[a.craft.map(inv).isna()&(a.verb!='give')].craft.value_counts().head(10).to_dict())
