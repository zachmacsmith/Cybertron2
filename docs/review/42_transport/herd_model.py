import random,statistics as st
# one village herd, 100 days, seasons of 8 days from spring. New rules (condition, growing, in calf) against today's.
WOLF={0:(.024,.009),1:(.009,.0),2:(.006,.0),3:(.117,.018)}   # measured kills a herd-night: open and alone / fenced and herded
def grow(S,K,w): 
    r=.32*(.1 if w else 1); return min(K,S+r*S*(1-S/K)+.01*(K-S)*(0 if w else 1))
def run(plots,new,hayu,guard,cull,seed,wolf=1.0,rand_first=True,breed=.15,lose=.05,weak=True,floor=.05):
    R=random.Random(seed); K=25*plots; S=K*.9; hay=0.
    H=[dict(r=x,a=a,c=.8,p=0,m=0) for x,a in [('cow',20)]*5+[('bull',20)]+[('calf',3)]*2+[('ox',20)]*2]; hungry=0; births=0.; D=dict(starved=0,wolf=0,born=0,killed=0,old=0); trace=[]
    for d in range(100):
        q=d%32//8; w=q==3
        if hayu and not w:
            f={0:.5,1:1,2:.3}[q]; h=min(hayu*.7*f,max(0,S-.35*K)); S-=h; hay+=h      # leaves the sward standing
        need=sum(.5 if x['r']=='calf' and new else 1 for x in H); g=min(need,max(0,S-floor*K)); S-=g; b=min(need-g,hay); hay-=b; fed=(g+b)/need if need else 1
        S=grow(S,K,w)
        def die(x,why): H.remove(x); D[why]+=1
        if new:
            for x in list(H):
                x['a']+=1; x['c']=min(1,x['c']+.03) if fed>=.9 else max(0,x['c']-lose*(1-fed))
                if x['r']=='calf' and x['a']>=12: x['r']='cow' if R.random()<.5 else 'ox'
                if x['c']<.2 and R.random()<.15: die(x,'starved'); continue
                if x['a']>40 and R.random()<.03: die(x,'old'); continue
                if x['p']:
                    x['p']-=1
                    if x['p']==0: H.append(dict(r='calf',a=0,c=.7,p=0,m=0)); D['born']+=1; x['m']=8
                elif x['m']: x['m']-=1
                elif x['r']=='cow' and x['c']>.5 and any(y['r']=='bull' for y in H) and R.random()<breed: x['p']=8
            if not any(y['r']=='bull' for y in H):
                o=[y for y in H if y['r']=='ox' and y['a']<14]
                if o: o[0]['r']='bull'
        else:
            hungry=0 if fed>=.9 else hungry+1
            order=['calf','cow','ox','bull']
            if hungry>=4 and H: die(min(H,key=lambda x:order.index(x['r'])),'starved')
            c=sum(x['r']=='cow' for x in H)
            if fed>=.9 and c and any(x['r']=='bull' for x in H):
                births+=c*.595/32
                if births>=1: births-=1; H.append(dict(r='calf',a=0,c=.8,p=0,m=0)); D['born']+=1
        if H and R.random()<WOLF[q][guard]*wolf:
            if new: x=min(H,key=lambda x:(x['c']*(.5 if x['r']=='calf' else 1)*R.uniform(.3,1)))
            else: x=min(H,key=lambda x:['calf','cow','ox','bull'].index(x['r']))
            die(x,'wolf')
        if cull and q==2 and d%8==7:
            k=sum(x['r']!='calf' for x in H)
            while len(H)>cull: 
                o=[x for x in H if x['r'] in('ox','calf')] ; 
                if len([x for x in o if x['r']=='ox'])<=2: o=[x for x in H if x['r'] in('calf','cow')]
                if not o: break
                die(max(o,key=lambda x:x['a']),'killed')
        trace.append(len(H))
    return trace,D

def show(lbl,n=400,**k):
    T=[run(seed=s,**k) for s in range(n)]; e=[t[-1] for t,_ in T]
    print(lbl.ljust(46),'end',round(st.mean(e),1),'none',f'{100*sum(x==0 for x in e)//n}%',{x:round(st.mean(D[x] for _,D in T),1) for x in T[0][1]})

for P in (2.5,5,7):
  for fl in (.05,.15,.25):
    for lbl,h,g,c in (('hay+guard',3,1,0),('hay+guard+cull8',3,1,8),('nothing',0,0,0)):
      show(f"{P} plots new floor {fl} {lbl}",n=300,plots=P,new=1,hayu=h,guard=g,cull=c,floor=fl)
