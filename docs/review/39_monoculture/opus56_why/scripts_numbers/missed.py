from common import *
print(f"{'run':14s} {'missed/100pd 0-29':>18s} {'30-99':>8s} {'all':>6s}  {'hunger>0 share':>14s}  {'starv deaths/100pd':>18s}")
for r in RUNS:
    out=[]
    for lo,hi in [(0,29),(30,99),(0,99)]:
        n=alive_nights(r,lo,hi); out.append(100*n.missed.sum()/max(len(n),1))
    n=alive_nights(r); hs=(n.hunger>0).mean()
    p=T(r,'people'); sd=p.cause.isin(['starvation','hunger']).sum()
    print(f"{SHORT[r]:14s} {out[0]:18.1f} {out[1]:8.1f} {out[2]:6.1f}  {hs:14.2f}  {100*sd/len(n):18.2f}")
