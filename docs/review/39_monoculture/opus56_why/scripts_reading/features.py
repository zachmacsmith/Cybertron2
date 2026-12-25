import pandas as pd, json, re
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs/'
runs=['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_opus5','m5_sonnet55','m5_sonnet5','m5_haiku55']
F={
 'yield_numbers': r'\b\d+(\.\d+)? (fish|watercress|greens|meat|eels?|grain|beans|milk)\b.{0,40}\b(turns?|units?)\b|\b(turns?|units?)\b.{0,30}\bgave\b.{0,10}\d',
 'rest_depletion': r'\b(rest(ed)? (it|the|that|for)|picked (out|over|bare)|fished (out|hard)|wary|grazed (short|bare)|let it rest|leave .{0,30} unpicked|nearly bare|thinn?ed)\b',
 'self_correct': r"\b(I must correct|I was wrong|my mistake|my fault|I said .{0,60}but|I misread|I was mistaken|correct myself)\b",
 'keeps_spoils': r"\b(keeps? only|keeps? longest|spoils?|before it turns|rots?|goes off|turning)\b",
 'seed_keep': r"\b(for seed|seed grain|keep .{0,20} seed|seed corn)\b",
 'winter_stock_calc': r"\b(nights?|days?) (of|for) (food|winter)|\bmeals? a night\b|\ba night\b.{0,40}\bwinter\b|\blasts? (about|until|till)\b",
 'other_household': r"\b(Holts?|Strands?|Fells?|Meades?)\b",
 'question': r"\?",
 'if_then': r"\bif\b.{0,80}\b(then|I|we)\b",
 'refused_mention': r"\brefused\b",
}
rows={}
for run in runs:
    q=pd.read_parquet(R+run+'/journal/requests.parquet'); r=pd.read_parquet(R+run+'/journal/responses.parquet')
    m=q.merge(r,on='key'); m['k']=m.step.str.split('.').str[1]
    texts=[]
    for x in m[m.k.isin(['decide','evening'])].itertuples():
        try: p=json.loads(x.parsed)
        except: continue
        t=(p.get('why') or '')+' '+' '.join((s.get('text') or '') for k in ('say','tell') for s in (p.get(k) or []) if isinstance(s,dict))
        texts.append(t)
    words=sum(len(t.split()) for t in texts)
    row={'responses':len(texts),'words/resp':round(words/len(texts))}
    for k,pat in F.items():
        c=sum(len(re.findall(pat,t,re.I)) for t in texts)
        row[k]=round(c/words*10000,1)
    rows[run]=row
print('per 10k words'); print(pd.DataFrame(rows).T.to_string())
