import pandas as pd, json, os
R='/tmp/claude-0/s/877522414548/scratchpad/w1/runs'
RUNS=['m5_opus56','m5_opus56_s2312','m5_sonnet56','m5_opus55','m5_sonnet55','m5_opus5','m5_sonnet5','m5_haiku55','m5_haiku45','m5_sonnet45']
SHORT={r:r.replace('m5_','') for r in RUNS}
_c={}
def T(run,t):
    k=(run,t)
    if k not in _c: _c[k]=pd.read_parquet(f'{R}/{run}/tables/{t}.parquet')
    return _c[k]
def alive_nights(run,lo=0,hi=999):
    n=T(run,'nights'); n=n[n.alive & (n.day>=lo)&(n.day<=hi)]; return n
def pdays(run,lo=0,hi=999): return len(alive_nights(run,lo,hi))
