from common import *
import sys
lo,hi=int(sys.argv[1]),int(sys.argv[2])
for r in sys.argv[3].split(','):
    m=T(r,'meals'); n=T(r,'nights'); hhday={(d,nm):h for d,nm,h in zip(n.day,n.name,n.household)}
    m=m[(m.day>=lo)&(m.day<=hi)].copy(); m['hh']=[hhday.get((d,x),'?') for d,x in zip(m.day,m.name)]
    t=m.pivot_table(index='hh',columns='item',values='meals',aggfunc='sum',fill_value=0).round(0)
    nn=alive_nights(r,lo,hi); s=nn.groupby('household').agg(pd_=('name','size'),missed=('missed','sum'),short=('short','sum'),ate=('ate','sum'),need=('need','sum'))
    print('==',r,lo,hi); print(t.loc[:,t.sum()>5].to_string()); print(s.to_string())
    st=m.groupby(['hh',m.store.str.split(':').str[0]]).meals.sum().round(0); print(st.to_dict())
