import pandas as pd, json, sys
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
run=sys.argv[1]; d0=int(sys.argv[2]); d1=int(sys.argv[3])
who=sys.argv[4].split(',') if len(sys.argv)>4 and sys.argv[4] else None
kinds=sys.argv[5].split(',') if len(sys.argv)>5 else ['decide','evening','memory']
q=pd.read_parquet(R+run+'/journal/requests.parquet'); r=pd.read_parquet(R+run+'/journal/responses.parquet')
m=q.merge(r,on='key')
m['day']=m.step.str.split('.').str[0].str[1:].astype(int)
m['k']=m.step.str.split('.').str[1]
m=m[(m.day>=d0)&(m.day<=d1)&m.k.isin(kinds)]
if who: m=m[m.agent.isin(who)]
m=m.sort_values(['day','k','agent','attempt'])
for x in m.itertuples():
    try: p=json.loads(x.parsed)
    except: continue
    out=[f"## d{x.day} {x.k} {x.agent}"]
    if x.k=='memory':
        out.append('MEM: '+json.dumps(p.get('memory'),ensure_ascii=False)[:1200])
    else:
        out.append('WHY: '+str(p.get('why'))[:700])
        acts=p.get('actions')
        out.append('ACT: '+json.dumps(acts,ensure_ascii=False)[:500])
        for k in ['say','tell','rules','note','fallback']:
            if p.get(k): out.append(k.upper()+': '+json.dumps(p.get(k),ensure_ascii=False)[:900])
    print('\n'.join(out))
