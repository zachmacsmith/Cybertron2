src=open('docs/review/42_transport/herd_model.py').read().split("print('share of food")[0]
# away: from day A to B of each year the herd (all but the oxen, or all) feeds on far land: village grass rests, hay is still cut at home
src=src.replace("season=True,once=True","season=True,once=True,away=None,far=10,keepox=2")
src=src.replace("T=[];gaps=[]","T=[];gaps=[];KF=25*far;SF=KF")
src=src.replace("g=min(need,max(0,S-floor*K)); S-=g;","""out=away and away[0]<=d%32<away[1]
        nox=min(keepox,sum(x['r']=='ox' for x in H)) if out else len(H)
        home=min(need,nox) if out else need; gf=min(need-home,max(0,SF-floor*KF)) if out else 0; SF-=gf; SF=grow(SF,KF,w)
        g=min(home,max(0,S-floor*K)); S-=g; g+=gf;""")
src=src.replace("keepox=2","keepox=2,snow=0").replace("g=min(home,max(0,S-floor*K)); S-=g;","g=0 if (w and d%8<snow) else min(home,max(0,S-floor*K)); S-=g;")
exec(src)

print('applied', 'd%8<snow' in src, 'away' in src)
for h in (0,1,2,3,4): show(f'snow all winter, 4 plots, away, hay {h}, keep 8',plots=4,cull=8,away=(4,24),hayu=h,snow=8,n=250)
for h in (0,2,4): show(f'snow all winter, 2.5 plots, away, hay {h}, keep 8',plots=2.5,cull=8,away=(4,24),hayu=h,snow=8,n=250)
show('snow all winter, 4 plots, away, hay 3, keep 12',plots=4,cull=12,away=(4,24),hayu=3,snow=8,n=250)
show('snow all winter, 7 plots, stay, hay 3, keep 8',plots=7,cull=8,hayu=3,snow=8,n=250)
for l in (.16,): 
  for h in (0,2,4): show(f'snow 6, loss {l}, 4 plots, away, hay {h}, keep 8',plots=4,cull=8,away=(4,24),hayu=h,snow=6,lose=l,n=250)
