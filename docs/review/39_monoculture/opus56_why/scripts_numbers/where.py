from common import *
for r in RUNS[:6]:
    n=alive_nights(r).copy(); n['yr']=n.day//16
    t=n.pivot_table(index=['household'],columns='yr',values='at',aggfunc=lambda s: ','.join(f"{k}:{v}" for k,v in s.value_counts().items()))
    print('==',r); print(t.to_string())
