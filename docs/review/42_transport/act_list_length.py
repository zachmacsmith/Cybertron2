# the list of acts a person is shown at the start: lines, characters, whole system prompt, names only "known of". RUNS: a folder of stored runs
import json,sys,statistics as st
sys.path.insert(0,'.')
from cybertron2.engine.world import World
from cybertron2.engine import iface, prompt as PR
from cybertron2.engine.here import Here, Mind
for r in ('m1b_opus56','wealdmarch_10_ash-heads-opus55_reed-heads-opus56'):
    spec=json.load(open('RUNS/'+r+'/run.json'))['spec']
    w=World(spec); R=[]
    from cybertron2.engine import run as RN
    w.s["today"]=RN.blank_today()
    for n in list(w.s["people"])[:60]:
        try:
            h=Here(w,n);m=Mind(w,n);L=iface.lines(h,m);R.append((len([x for x in L if x.startswith('- ')]),len('\n'.join(L)),len(PR.system_prompt(h,m)),sum(len(x) for x in L if 'known of, not how' in x)))
        except Exception as e: print(n,repr(e)[:200]); break
    print(r,len(R),[st.median(x[i] for x in R) for i in range(4)] if R else '', [max(x[i] for x in R) for i in range(4)] if R else '')
    print('\n'.join(L)[:200])
