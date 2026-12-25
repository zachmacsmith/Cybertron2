import pandas as pd, json, re, collections
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
runs=['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_opus5','m5_sonnet55','m5_sonnet5','m5_haiku55']
for run in runs:
    d=pd.read_parquet(R+run+'/tables/diaries.parquet')
    ref=[]; 
    for r in d.itertuples():
        for s in json.loads(r.did):
            if s.startswith('Refused'): ref.append(s)
    c=collections.Counter()
    for s in ref:
        v=s.split(':')[1].strip() if ':' in s else s
        c[v]+=1
    tell=sum(1 for s in ref if 'private messages' in s)
    print(run,'refused/personday',round(len(ref)/len(d),2),'excluding msg-limit',round((len(ref)-tell)/len(d),2),'top',c.most_common(6))
