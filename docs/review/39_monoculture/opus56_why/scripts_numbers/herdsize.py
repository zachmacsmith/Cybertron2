from common import *
import json,re
pat=re.compile(r'the Fell (?:cattle|herd)[^:]*: ([^.;]+)')
for r in RUNS[:6]:
    d=T(r,'diaries'); out={}
    for _,x in d.iterrows():
        for s in json.loads(x.saw or '[]'):
            m=pat.search(s)
            if m: out.setdefault(x.day,set()).add(m.group(1)[:60])
    print(r, {k:sorted(v)[:2] for k,v in sorted(out.items()) if k in (0,10,20,30,40,50,60,70,80,90,98,99)})
