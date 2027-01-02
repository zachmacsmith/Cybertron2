import random,statistics as st
WOLF={0:(.024,.009),1:(.009,.0),2:(.006,.0),3:(.117,.018)}
def grow(S,K,w):
    r=.32*(.1 if w else 1); return min(K,S+r*S*(1-S/K)+.01*(K-S)*(0 if w else 1))
def run(plots,seed,hayu=3,guard=1,cull=8,lose=.12,gain=.05,die=.25,gest=4,rest=4,old=64,grown=12,floor=.15,cows=5,bp=.3,wolf=1,dry=None,season=True,once=True):
    R=random.Random(seed); K=25*plots; S=K*.9; hay=0.; N=[0]
    def B(r,a,c=.8,p=0): N[0]+=1; return dict(i=N[0],r=r,a=a,c=c,p=p,m=0,last=None)
    H=[B('cow',R.randint(12,30),p=0) for _ in range(cows)]+[B('bull',18)]+[B('calf',3),B('calf',5)]+[B('ox',18),B('ox',18)]
    D=dict(starved=0,wolf=0,born=0,killed=0,old=0); T=[];gaps=[];cd=0;thin=0;bs=[0]*4
    for d in range(100):
        q=d%32//8; w=q==3; cd+=sum(x['r']=='cow' for x in H)
        if hayu and not w:
            h=min(hayu*.7*{0:.5,1:1,2:.3}[q],max(0,S-.35*K)); S-=h; hay+=h
        nd={x['i']:(.5 if x['r']=='calf' else 1) for x in H}; need=sum(nd.values())
        g=min(need,max(0,S-floor*K)); S-=g; b=min(need-g,hay); hay-=b; F=g+b; got={}
        half=F/2; left=F-half if need else 0
        if dry is not None: F=need*dry; half=F/2; left=F/2
        for x in sorted(H,key=lambda x:-x['c']):            # half shared evenly, half by the strong first
            e=half*nd[x['i']]/need; t=min(nd[x['i']]-e,left) if nd[x['i']]>e else 0; left-=t; got[x['i']]=min(1,(e+t)/nd[x['i']])
        S=grow(S,K,w)
        def dead(x,why): H.remove(x); D[why]+=1
        for x in list(H):
            x['a']+=1; f=got[x['i']]; x['c']=min(1,x['c']+gain) if f>=.9 else max(0,x['c']-lose*(1-f))
            if x['r']=='calf' and x['a']>=grown: x['r']='cow' if R.random()<.5 else 'ox'
            if x['c']<.2 and R.random()<die: dead(x,'starved'); continue
            if x['a']>old and R.random()<.03: dead(x,'old'); continue
            if x['p']:
                x['p']-=1
                if not x['p']:
                    H.append(B('calf',0,.7)); D['born']+=1; bs[q]+=1; x['m']=rest
                    if x['last'] is not None: gaps.append(d-x['last'])
                    x['last']=d
            elif x['m']: x['m']-=1
            elif x['r']=='cow' and x['c']>.5 and any(y['r']=='bull' for y in H) and (not season or (d%32) in range(2,12)) and (not once or x['last'] is None or d//32>x['last']//32) and R.random()<bp: x['p']=gest
        if not any(y['r']=='bull' for y in H):
            o=[y for y in H if y['r']=='ox' and y['a']<grown+2]
            if o: o[0]['r']='bull'
        if H and R.random()<WOLF[q][guard]*wolf: dead(min(H,key=lambda x:x['c']*(.5 if x['r']=='calf' else 1)*R.uniform(.3,1)),'wolf')
        if cull and q==2 and d%8==7:
            while len(H)>cull:
                o=[x for x in H if x['r'] in('ox','calf')]
                if sum(x['r']=='ox' for x in o)<=2: o=[x for x in H if x['r'] in('calf','cow')]
                if not o: break
                dead(max(o,key=lambda x:x['a']),'killed')
        T.append(len(H))
    return T,D,gaps,cd,bs
def show(lbl,n=300,**k):
    Q=[run(seed=s,**k) for s in range(n)]; e=[x[0][-1] for x in Q]; g=sum((x[2] for x in Q),[]); cd=sum(x[3] for x in Q)
    print(lbl.ljust(50),'end',round(st.mean(e),1),'none',f'{100*sum(x==0 for x in e)//n}%',{a:round(st.mean(x[1][a] for x in Q),1) for a in Q[0][1]},'calves/cow/yr',round(32*sum(x[1]['born'] for x in Q)/max(1,cd),2),'gap',round(st.mean(g),1) if g else '-')

print('share of food: days to first death, half the herd, last')
for dry in (0,.25,.5,.75):
    r=[run(20,s,dry=dry,cull=0,wolf=0,old=999,bp=0,hayu=0)[0] for s in range(200)]
    f=lambda k:st.median(next((i+1 for i,x in enumerate(T) if x<=k),100) for T in r)
    print('  ',dry,f(9),f(5),f(0))
for P in (2.5,4,5,6,7,8):
    show(f'{P} plots kept well',plots=P); show(f'{P} plots hay+guard no cull',plots=P,cull=0); show(f'{P} plots nothing',plots=P,cull=0,guard=0,hayu=0)
Q=[run(6,s) for s in range(300)]; print('births by season',[sum(x[4][i] for x in Q) for i in range(4)])
show('6 plots kept well, kill to 7',plots=6,cull=7); show('6 plots kept well, kill to 6',plots=6,cull=6)
show('6 plots, hay 5, kill to 8',plots=6,hayu=5); show('5 plots, hay 5, kill to 6',plots=5,hayu=5,cull=6)
show('6 plots well, not guarded',plots=6,guard=0)
