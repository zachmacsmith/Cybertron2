from common import *
print(f"{'run':14s} {'born':>4s} {'died<adult':>10s} {'starved':>7s} {'kid-nights':>10s} {'care acts':>9s} {'care/kidnight':>13s} {'kid missed/100':>14s} {'adult missed/100':>16s}")
for r in RUNS:
    p=T(r,'people'); n=alive_nights(r); a=T(r,'acts')
    b=p[p.born_in_run]
    kn=n[n.stage.isin(['infant','child'])]
    an=n[n.stage.isin(['adult','youth','elder'])]
    died_young=b[b.died.notna()&(b.died-b.born<24)]
    print(f"{SHORT[r]:14s} {len(b):4d} {len(died_young):10d} {died_young.cause.isin(['starvation','hunger']).sum():7d} {len(kn):10d} {(a.craft=='care').sum():9d} {(a.craft=='care').sum()/max(len(kn),1):13.2f} {100*kn.missed.mean():14.1f} {100*an.missed.mean():16.1f}")
