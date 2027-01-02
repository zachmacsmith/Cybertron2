# how many generations of choosing the gentlest make a dog of a wolf: nature 0 (wolf) to 1; children = parents' mean, drawn toward what is inherited
import random,statistics as st
def run(seed,sd,h2,pups,keep_every,start=.1,goal=.7):
    R=random.Random(seed); m=start; g=0; hist=[m]
    while m<goal and g<60:
        L=[(lambda a:(a,a+R.gauss(0,sd*(1-h2)**.5)))(m+R.gauss(0,sd*h2**.5)) for _ in range(pups)]   # inherited, shown
        L.sort(key=lambda x:-x[1]); ch=L[:2] if keep_every else R.sample(L,2)
        m=sum(a for a,_ in ch)/2; g+=1; hist.append(m)
    return g,hist
for sd in (.12,.16,.2):
  for p in (4,8):
    Q=[run(s,sd,.4,p,True) for s in range(500)]
    print('spread',sd,'pups',p,'generations to dog: median',st.median(q[0] for q in Q),'| nature after 3',round(st.mean(q[1][min(3,len(q[1])-1)] for q in Q),2),'after 6',round(st.mean(q[1][min(6,len(q[1])-1)] for q in Q),2))
# does a guard dog pay: wolves' kills a herd-night, measured in the runs in winter; other seasons from herd_model
W={'open':.117,'fenced':.071,'herded':.038,'both':.018}; other=(.024+.009+.006)*8
for k,v in W.items(): print(k,'cattle lost a year about',round(v*8+other*v/.117,2))
