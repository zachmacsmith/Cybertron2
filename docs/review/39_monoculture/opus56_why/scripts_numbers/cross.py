from common import *
HOME={'Fell':'Highcairn','Holt':'Hartsmoot','Meade':'Lowbury','Strand':'Holtmouth','Meade of Highcairn':'Highcairn',"Adam's Holt":'Hartsmoot'}
NODEHH={v:k for k,v in HOME.items() if k in ['Fell','Holt','Meade','Strand']}
# food value per kg from goods (meals/qty) by item
rows=[]
for r in RUNS:
    a=T(r,'acts'); n=T(r,'nights'); hhday={(d,nm):h for d,nm,h in zip(n.day,n.name,n.household)}
    g=T(r,'goods'); fv=(g[g.meals>0].groupby('item').meals.sum()/g[g.meals>0].groupby('item').qty.sum()).to_dict()
    a=a.copy(); a['hh']=[hhday.get((d,x)) for d,x in zip(a.day,a.actor)]
    gv=a[a.verb=='give'].copy(); gv['th']=[hhday.get((d,x)) for d,x in zip(gv.day,gv['to'])]
    cg=gv[gv.th.notna()&(gv.th!=gv.hh)]
    food=cg.qty*cg.item.map(fv).fillna(0)
    w=a[(a.verb!='give')&a.node.isin(NODEHH)&a.hh.notna()]
    away=w[[NODEHH[nd]!=h and not (h=='Meade of Highcairn' and nd=='Highcairn') for nd,h in zip(w.node,w.hh)]]
    mixed=n[n.alive].groupby(['day','at']).household.nunique(); 
    rows.append(dict(run=SHORT[r],cross_gives=len(cg),cross_food_meals=round(food.sum(),1),
        work_at_other_home=len(away), farm_at_other=int(away.craft.isin(['sow','reap','hoe','manure','weed','fence','plough','guard the field','pest work','clear']).sum()),
        mixed_node_nights=int((mixed>1).sum()), first_contact=int(mixed[mixed>1].index.get_level_values(0).min()) if (mixed>1).any() else None,
        pd=pdays(r)))
print(pd.DataFrame(rows).set_index('run').to_string())
