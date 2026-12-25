from common import *
from stock import stock
for r in RUNS:
    s=stock(r); p=T(r,'people'); n=alive_nights(r).groupby('day').size()
    sd=p[p.cause.isin(['starvation','hunger'])]
    vals=[(int(d), round(s[int(d)-1]/max(n.get(int(d)-1,1),1),1)) for d in sd.died]
    print(f"{SHORT[r]:14s} village food per head the day before each starvation death:", vals)
