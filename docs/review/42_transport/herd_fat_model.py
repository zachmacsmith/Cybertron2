src=open('docs/review/42_transport/herd_model.py').read().split("print('share of food")[0]
# away: from day A to B of each year the herd (all but the oxen, or all) feeds on far land: village grass rests, hay is still cut at home
src=src.replace("season=True,once=True","season=True,once=True,away=None,far=10,keepox=2")
src=src.replace("T=[];gaps=[]","T=[];gaps=[];KF=25*far;SF=KF")
src=src.replace("g=min(need,max(0,S-floor*K)); S-=g;","""out=away and away[0]<=d%32<away[1]
        nox=min(keepox,sum(x['r']=='ox' for x in H)) if out else len(H)
        home=min(need,nox) if out else need; gf=min(need-home,max(0,SF-floor*KF)) if out else 0; SF-=gf; SF=grow(SF,KF,w)
        g=min(home,max(0,S-floor*K)); S-=g; g+=gf;""")
src=src.replace("keepox=2","keepox=2,snow=0").replace("g=min(home,max(0,S-floor*K)); S-=g;","g=0 if (w and d%8<snow) else min(home,max(0,S-floor*K)); S-=g;")

n0=src
src=src.replace("snow=0","snow=0,cap=1.0,fgain=.02",1)
a="x['c']=min(1,x['c']+gain) if f>=.9 else max(0,x['c']-lose*(1-f))"
assert a in src
src=src.replace(a,"x['c']=(min(1,x['c']+gain) if x['c']<1 else min(cap,x['c']+(fgain if (not w and (out or S>.5*K)) else 0))) if f>=.9 else max(0,x['c']-lose*(1-f))")

src=src.replace("cap=1.0,","cap=1.0,cold=.12,",1)
assert "max(0,x['c']-lose*(1-f))" in src
src=src.replace("max(0,x['c']-lose*(1-f))","max(0,x['c']-(cold if w else lose)*(1-f))")
exec(src)

import math
for c,n in ((1,'strong'),(1.25,'fat'),(1.4,'very fat')): print(n,'no food: mild or stalled',math.ceil((c-.2)/.12-1e-9),'winter in the open',math.ceil((c-.2)/.18-1e-9))
for cap in (1.0,1.25,1.4):
  for cold,l in ((.18,'open'),(.12,'stalled')):
    for h in (0,1,2): show(f'fat to {cap}, winter {l}, hay {h}, keep 10',plots=40,cull=10,hayu=h,snow=8,cap=cap,cold=cold,n=200)
show('left alone: fat 1.25, open',plots=40,cull=0,hayu=0,guard=0,snow=8,cap=1.25,cold=.18,n=200)
show('left alone: fat 1.4, open',plots=40,cull=0,hayu=0,guard=0,snow=8,cap=1.4,cold=.18,n=200)
for h in (2,4): show(f'grow: fat 1.25, stalled, hay {h}, no cull',plots=40,cull=0,hayu=h,snow=8,cap=1.25,cold=.12,n=150)
