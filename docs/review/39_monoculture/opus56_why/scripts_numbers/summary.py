"""Key per-run measures for quant_findings.md (World 1, the Scattering, m5_*)."""
from common import *
import json

rows=[]
for r in RUNS:
    p=T(r,'people'); n=alive_nights(r); a=T(r,'acts'); g=T(r,'goods')
    rb=set(p[p.born_in_run].name); b=p[p.born_in_run]
    d={'run':SHORT[r],'pd':len(n),'pd 0-29':pdays(r,0,29),'pd 30-99':pdays(r,30,99),
       'run-born pd':int(n.name.isin(rb).sum()),'births':len(b),
       'kids alive d30 / born<=29':f"{int(((b.born<=29)&((b.died.isna())|(b.died>30))).sum())}/{int((b.born<=29).sum())}",
       'starv<29':int((p.cause.isin(['starvation','hunger'])&(p.died<29)).sum()),
       'starv all':int(p.cause.isin(['starvation','hunger']).sum()),
       'missed/100pd':round(100*n.missed.mean(),1)}
    gg=g[g.meals>0]; got=gg[gg.gain&(gg.source!='made')].meals.sum()
    d['food got/pd']=round(got/len(n),2); d['spoilt/got']=round(gg[(~gg.gain)&(gg.source=='spoilt')].meals.sum()/got,2)
    d['hoe']=int((a.craft=='hoe').sum()); d['hoe/100pd']=round(100*(a.craft=='hoe').sum()/len(n),1)
    d['reap kg']=round(g[g.gain&(g.why=='reap')&(g.meals>0)].qty.sum())
    d['slaughter d<30 (meals)']=round(g[(g.why=='slaughter')&(g.day<30)].meals.sum())
    rows.append(d)
df=pd.DataFrame(rows).set_index('run')
print(df.T.to_string())
