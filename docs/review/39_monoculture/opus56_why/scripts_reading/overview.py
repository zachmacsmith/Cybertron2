import pandas as pd, sys
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
runs=['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_opus5','m5_sonnet55','m5_sonnet5','m5_haiku55']
for run in runs:
    p=pd.read_parquet(R+run+'/tables/people.parquet')
    d=pd.read_parquet(R+run+'/tables/diaries.parquet')
    print('=====',run, 'diary days', d.day.min(), d.day.max(), 'person-days', len(d))
    for hh,g in p.groupby('household'):
        s=[]
        for _,r in g.iterrows():
            s.append(f"{r['name']}({'b'+str(r.born) if r.born_in_run else ''}{'' if r.alive else ' d'+str(int(r.died))+' '+str(r.cause)[:6]})")
        print(' ',hh,len(g),' '.join(s))
