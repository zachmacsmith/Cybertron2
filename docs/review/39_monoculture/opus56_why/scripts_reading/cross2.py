import pandas as pd, json, collections
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
runs=['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_opus5','m5_sonnet55','m5_sonnet5','m5_haiku55']
for run in runs:
    n=pd.read_parquet(R+run+'/tables/nights.parquet')
    hhd={(r.day,r.name):r.household for r in n.itertuples()}
    hp=pd.read_parquet(R+run+'/tables/happenings.parquet')
    a=pd.read_parquet(R+run+'/tables/acts.parquet')
    d=pd.read_parquet(R+run+'/tables/diaries.parquet')
    cross=collections.Counter(); ex=[]
    for _,r in d.iterrows():
        me=hhd.get((r['day'],r['name']))
        for s in json.loads(r['said']):
            if s.startswith('told '):
                tgt=s[5:].split(':')[0].strip()
                th=hhd.get((r['day'],tgt))
                if th and me and th!=me:
                    cross[(me,th)]+=1
                    if len(ex)<6 : ex.append((r['day'],r['name'],me,'->',tgt,th,s[:250]))
    gv=a[(a.verb=='give')&a.to.notna()]
    rows=[]
    for r in gv.itertuples():
        t=r.to.replace('hands:','')
        me=hhd.get((r.day,r.actor)); th=hhd.get((r.day,t))
        if th and me and th!=me: rows.append((r.day,r.actor,me,t,th,r.item,r.qty))
    gc=pd.DataFrame(rows,columns=['day','actor','me','to','th','item','qty'])
    # household change
    ch=n.sort_values('day').groupby('name').household.agg(lambda s: list(dict.fromkeys(s)))
    ch=ch[ch.map(len)>1]
    print('=====',run)
    print(' cross msgs',dict(cross))
    print(' hh changes',ch.to_dict())
    print(' admitted/joined/theft',hp[hp.kind.isin(['admitted','joined','theft'])][['day','kind','who','other','detail']].to_string()[:1500])
    if len(gc):
        print(' cross gives by pair', gc.groupby(['me','th']).qty.sum().to_dict())
        food=gc[gc.item.isin(['fish','meat','grain','hot-smoked fish','dried fish','cheese','milk','hot-smoked meat','dried meat','meal','beans','greens','watercress','berries'])]
        print(' cross FOOD gives', food.groupby(['me','th','item']).qty.sum().round(1).to_dict(), 'days', sorted(food.day.unique())[:30])
    for x in ex: print('  ',x)
