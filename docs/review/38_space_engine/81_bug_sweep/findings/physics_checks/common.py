import json, glob, pandas as pd
RUNS = sorted(glob.glob('/home/user/sweep/data/runs/*'))
def tag(r): return r.split('/')[-1][:12]
def spec(r): return json.load(open(r+'/run.json'))['spec']
def changes(r):
    c = pd.read_parquet(r+'/journal/changes.parquet')
    c['a'] = c.arguments.map(json.loads)
    c['res'] = c.result.map(lambda x: json.loads(x) if isinstance(x,str) else None)
    c['cz'] = c.cause.map(lambda x: json.loads(x) if isinstance(x,str) else None)
    st = pd.read_parquet(r+'/journal/steps.parquet'); ok = set(zip(*[st[st.status=='committed'][k] for k in ('step','attempt')]))
    c = c[[k in ok for k in zip(c.step, c.attempt)]]      # drop aborted attempts' rows (they were rolled back)
    return c.sort_values('seq', kind='stable')
def events(r):
    e = pd.read_parquet(r+'/journal/events.parquet')
    st = pd.read_parquet(r+'/journal/steps.parquet'); ok = set(zip(*[st[st.status=='committed'][k] for k in ('step','attempt')]))
    return e[[k in ok for k in zip(e.step, e.attempt)]]
