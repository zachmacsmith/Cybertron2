"""Every built run's totals against its published chart file and the catalogue, and its files against their index. Prints only what differs."""
import json,glob,os
S='/tmp/claude-0/s/132564341819/scratchpad/'; A=json.load(open(S+'rtc/up/charts/all.json')); L={x['name']:x for x in json.load(open(S+'perf/live.json'))['runs']}
n_ok=0; bad=[]; size=0; worst=0; slow=[]
for d in sorted(glob.glob(S+'rtc/out/runs/*/site')):
    r=d.split('/')[-2]; log=S+f'rtc/{r}.log'; say=[l for l in open(log) if l.startswith('{"run"')] if os.path.exists(log) else []
    if not say: continue
    say=json.loads(say[-1]); c=json.load(open(d+'/core.json')); C=A[r]; n=c['n']; W=[]
    g=C['groups']; g=list(g.values()) if isinstance(g,dict) else g
    a=[sum(x['alive'][i] or 0 for x in g) for i in range(C['days'])]
    al=[sum(1 for x in c['pd'].values() if x[i] and not x[i].get('dead')) for i in range(n)]
    if n!=C['days']: W.append(f"days {n} v {C['days']}")
    k=sum(x!=y for x,y in zip(al,a)); 
    if k: W.append(f'alive differs on {k} days')
    fo=C['food'] if isinstance(C['food'],list) else None; hf=[sum(sum(v) for v in c['hf'][i].values())+c['uf'][i] for i in range(n)]
    gap=max((abs(x-y) for x,y in zip(hf,fo)),default=0) if fo else None
    if gap is None: W.append('no food line')
    elif gap>1: W.append(f'food gap {gap:.1f} of {max(fo)}')
    b=sum(p['born'] is not None for p in c['people'].values()); dd=sum(p['died'] is not None for p in c['people'].values())
    if (b,dd)!=(L[r]['births'],L[r]['deaths']): W.append(f"born/died {(b,dd)} v {(L[r]['births'],L[r]['deaths'])}")
    if say['unheard']: W.append(f"unheard {say['unheard']} of {say['messages']}")
    if say['trades unmatched']: W.append(f"trades unmatched {say['trades unmatched']}")
    for t,e in json.load(open(d+'/index.json'))['tables'].items():
        if os.path.getsize(f'{d}/{t}.parquet')!=e['size']: W.append(t+' size')
    size+=sum(os.path.getsize(d+'/'+x) for x in os.listdir(d)); n_ok+=not W
    if W: bad.append((r,W))
print(n_ok,'agree;',round(size/1e6),'MB'); print(*bad,sep='\n')
