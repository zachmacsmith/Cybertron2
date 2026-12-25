from common import *
import json
ext=json.load(open('/home/user/Cybertron2/docs/review/39_monoculture/ext100.json'))
def stock(r, start=349.0):
    g=T(r,'goods'); g=g[g.meals>0]
    s=g.assign(v=g.meals.where(g.gain,-g.meals)).groupby('day').v.sum()
    s=s.reindex(range(0,100),fill_value=0).cumsum()+start
    return s
out={}
for r in RUNS:
    s=stock(r); n=alive_nights(r).groupby('day').size().reindex(range(100),fill_value=0)
    out[SHORT[r]]=(s,n)
e=ext['m5_opus56']; print('check opus56: ext food vs recon (days 0..98 step 6)')
print([round(f) for f in e['food'][::3]]); print([round(out['opus56'][0][d]) for d in e['day'][::3]])
print('\nfood held (meals) / alive, at end of day d')
ds=[9,15,23,27,31,35,41,43,47,55,59,63,71,75,87]
print(f"{'run':14s}"+''.join(f'{d:>9d}' for d in ds))
for k,(s,n) in out.items():
    print(f'{k:14s}'+''.join(f"{s[d]:5.0f}/{n[d]:<3d}" if n[d] else f"{'-':>9s}" for d in ds))
print('\ndays of food in store (held / (alive*1.15))')
for k,(s,n) in out.items():
    print(f'{k:14s}'+''.join(f"{s[d]/(n[d]*1.15):9.1f}" if n[d] else f"{'-':>9s}" for d in ds))
