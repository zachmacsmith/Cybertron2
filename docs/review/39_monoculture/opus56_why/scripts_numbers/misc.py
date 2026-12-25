from common import *
import json
rows=[]
for r in RUNS:
    h=T(r,'happenings'); tr=T(r,'trades'); ru=T(r,'rules'); n=alive_nights(r); sk=T(r,'skills')
    pdv=len(n)
    d=dict(run=SHORT[r],pd=pdv,trades_offered=len(tr),trades_taken=int((tr.taken>0).sum()) if len(tr) else 0,
           rules_final=len(ru), rules_do=int((ru.rule=='do').sum()),
           taught=int((h.kind=='taught').sum()), learnt=int((h.kind=='learnt').sum()), set_out=int((h.kind=='set out').sum()),
           set_out_per100pd=round(100*(h.kind=='set out').sum()/pdv,2), admitted=int((h.kind=='admitted').sum()), theft=int((h.kind=='theft').sum()),
           skills_learned=int((sk.source!='from your upbringing').sum()))
    rows.append(d)
print(pd.DataFrame(rows).set_index('run').to_string())
h=T('m5_opus56','happenings'); print(h[h.kind.isin(['admitted','joined','theft'])].to_string()[:2000])
print(T('m5_opus56','skills').source.value_counts().head())
