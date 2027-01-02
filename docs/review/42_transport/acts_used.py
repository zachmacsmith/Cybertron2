import os,collections,statistics as st,pyarrow.parquet as pq
# how many different acts/crafts a person uses in a run, and how much of their acts the most used make up; when each was first tried
for g in ('wealdmarch','m1b_opus','m1b_haiku','m5_opus','fairwater'):
    n=[];top=[];late=[];runs=0
    for r in sorted(os.listdir('.')):
        p=r+'/tables/acts.parquet'
        if not r.startswith(g) or not os.path.exists(p): continue
        runs+=1;P=collections.defaultdict(collections.Counter);F={}
        for x in pq.read_table(p,columns=['day','actor','verb','craft']).to_pylist():
            k=(x['verb'],x['craft']);P[x['actor']][k]+=1;F.setdefault((x['actor'],k),x['day'])
        for a,c in P.items():
            t=sum(c.values())
            if t<60: continue
            n.append(len(c));top.append(sum(v for _,v in c.most_common(5))/t)
            f=min(d for (b,_),d in F.items() if b==a);late.append(sum(1 for (b,_),d in F.items() if b==a and d>f+16)/len(c))
    if n: print(g,runs,'people',len(n),'different acts: median',st.median(n),'max',max(n),'| top five share',round(st.median(top),2),'| first done after 16 days',round(st.median(late),2))
