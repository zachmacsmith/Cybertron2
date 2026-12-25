import pandas as pd, json, sys, re
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
run=sys.argv[1]; pat=re.compile(sys.argv[2], re.I); lim=int(sys.argv[3]) if len(sys.argv)>3 else 20
field=sys.argv[4] if len(sys.argv)>4 else 'all'
q=pd.read_parquet(R+run+'/journal/requests.parquet'); r=pd.read_parquet(R+run+'/journal/responses.parquet')
m=q.merge(r,on='key'); m['day']=m.step.str.split('.').str[0].str[1:].astype(int); m['k']=m.step.str.split('.').str[1]
m=m.sort_values(['day','agent'])
n=0; tot=0
for x in m.itertuples():
    try: p=json.loads(x.parsed)
    except: continue
    if field=='thinking': texts=[('THINK',x.thinking or '')]
    else:
        texts=[('WHY',p.get('why') or '')]
        for k in ['say','tell']:
            for s in p.get(k) or []:
                if isinstance(s,dict): texts.append((k+'>'+str(s.get('to')),s.get('text') or ''))
        for s in p.get('note') or []:
            if isinstance(s,dict): texts.append(('NOTE',s.get('text') or ''))
        if p.get('memory'): texts.append(('MEM',json.dumps(p.get('memory'),ensure_ascii=False)))
        if p.get('rules'): texts.append(('RULE',json.dumps(p.get('rules'),ensure_ascii=False)))
    for k,t in texts:
        mm=pat.search(t)
        if mm:
            tot+=1
            if n<lim:
                s=max(0,mm.start()-250); print(f"[{run} d{x.day} {x.k} {x.agent} {k}] ...{t[s:mm.end()+300]}"); n+=1
print('TOTAL matches',tot)
