import json,glob
S='/tmp/claude-0/s/132564341819/scratchpad/'; A=json.load(open(S+'rtc/up/charts/all.json'))
def tot(C,k):
    g=C['groups']; g=g.values() if isinstance(g,dict) else g
    return [sum(x[k][d] or 0 for x in g if k in x) for d in range(C['days'])]
for f in sorted(glob.glob(S+'rtc/out/runs/*/site/core.json')):
    c=json.load(open(f)); r=f.split('/')[-3]; C=A[r]; n=c['n']
    al=[sum(1 for x in c['pd'].values() if x[d] and not x[d].get('dead')) for d in range(n)]
    hf=[round(sum(sum(v) for v in c['hf'][d].values())+c['uf'][d],1) for d in range(n)]
    try: a=tot(C,'alive')
    except Exception as e: print(r,'groups',type(C['groups']),str(C['groups'])[:300]); break
    fo=C['food']; fo=fo if isinstance(fo,list) else {k:str(v)[:60] for k,v in fo.items()}
    ok=sum(x!=y for x,y in zip(al,a)); df=[abs(x-y) for x,y in zip(hf,fo)] if isinstance(fo,list) else fo
    b=sum(1 for p in c['people'].values() if p['born'] is not None); print(r[:30].ljust(31),'days',n,C['days'],'alive differs on',ok,'| food max gap',df if isinstance(df,dict) else (round(max(df),1),'of',max(fo)),'| born',b,'died',sum(p['died'] is not None for p in c['people'].values()),'| births/deaths catalogue',[ (x['births'],x['deaths']) for x in json.load(open(S+'perf/live.json'))['runs'] if x['name']==r])
