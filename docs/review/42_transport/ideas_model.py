# ideas: one roll for each person, idea and state of knowledge (no re-rolls by asking again) against a fresh roll at every asking
import random,statistics as st
def p(hard,know,fit): return max(0,min(.95,fit*(1-hard)*know))         # hard 0..1, know: share of what leads to it, fit: how near the words are
def ever(q,asks,fresh,R): return any(R.random()<q for _ in range(asks if fresh else 1))
R=random.Random(1)
for name,h in(('tie a dog to a post',.05),('a raised bed for seed',.4),('a spinning wheel',.85)):
    for k,l in((.2,'little related'),(.9,'skilled in what leads to it')):
        for f,fl in((.4,'vague'),(1,'exact')):
            q=p(h,k,f); print(f"{name:24}{l:28}{fl:6} once {q:.2f} | asked on 20 days: rolled each time {sum(ever(q,20,1,R) for _ in range(4000))/4000:.2f}, one roll {sum(ever(q,20,0,R) for _ in range(4000))/4000:.2f}")
