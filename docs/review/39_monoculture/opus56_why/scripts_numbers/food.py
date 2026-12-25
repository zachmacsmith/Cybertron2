from common import *
import sys
lo,hi=int(sys.argv[1]),int(sys.argv[2])
rows=[]
for r in RUNS:
    g=T(r,'goods'); g=g[(g.day>=lo)&(g.day<=hi)&(g.meals>0)]
    pdv=pdays(r,lo,hi)
    gain=g[g.gain]; loss=g[~g.gain]
    d={'run':SHORT[r],'pd':pdv}
    for s in ['harvest','fishing','hunting','gathering','beasts killed or dead','milk and eggs']:
        d[s[:7]]=gain[gain.source==s].meals.sum()
    d['made']=gain[gain.source=='made'].meals.sum()
    d['used']=loss[loss.source=='used'].meals.sum()
    d['eaten']=loss[loss.source=='eaten'].meals.sum()
    d['spoilt']=loss[loss.source=='spoilt'].meals.sum()
    d['lost']=loss[loss.source=='taken or lost'].meals.sum()
    other=gain[~gain.source.isin(['harvest','fishing','hunting','gathering','beasts killed or dead','milk and eggs','made'])]
    d['oth']=other.meals.sum()
    raw=sum(d[k] for k in ['harvest','fishing','hunting','gatheri','beasts ','milk an'])
    d['got']=raw
    d['got/pd']=raw/pdv
    d['eat/pd']=d['eaten']/pdv
    d['spoil/got']=d['spoilt']/raw
    rows.append(d)
df=pd.DataFrame(rows).set_index('run')
pd.set_option('display.width',250)
print(f'days {lo}-{hi}, food value (meals)'); print(df.round(2).to_string())
