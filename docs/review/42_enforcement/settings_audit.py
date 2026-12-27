"""Settings a world must name to get: every key the engine reads from a world file, the packs its rows need, and how many worlds name each."""
import subprocess,re,sys,yaml,collections as C,json
from concurrent.futures import ProcessPoolExecutor
ref=sys.argv[1]; g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
files=g('ls-tree','-r','--name-only',ref).split('\n')
reads=C.defaultdict(set); packs=C.Counter()
for f in files:
    if not (f.startswith('cybertron2/engine/') or f.startswith('cybertron2/wild/')) or not f.endswith('.py'): continue
    t=g('show',f'{ref}:{f}')
    for m in re.finditer(r'(?:\bw\.spec|\(w\.spec or \{\}\)|\bspec|\bworld|here\.w\.spec|\(spec or \{\}\)|getattr\(w, "spec", None\) or \{\}\))(?:\.get\("(\w+)"([^)]*)\)|\["(\w+)"\])',t): reads[m[1] or m[3]].add(f.split('/')[-1]+(m[2] or ''))
    for m in re.finditer(r'"pack": (?:"(\w+)"|\[([^\]]+)\])',t):
        for p in ([m[1]] if m[1] else re.findall(r'\w+',m[2])): packs[p]+=1
def load(f):
    try: d=yaml.load(g('show',f'{ref}:{f}'),Loader=yaml.CSafeLoader)
    except Exception: return f,None
    return f,({k:(v if not isinstance(v,(dict,list)) or k in('packs','packs_off','systems') else (bool(v))) for k,v in d.items()} if isinstance(d,dict) else None)
if __name__=='__main__':
    ys=[f for f in files if f.startswith('cybertron2/specs/') and f.endswith('.yaml')]
    with ProcessPoolExecutor(4) as ex: W={f:d for f,d in ex.map(load,ys) if d and 'nodes' in d}
    json.dump(W,open(sys.argv[2],'w')); print('worlds',len(W)); print('packs in rows',dict(packs)); print('pack use',C.Counter(p for d in W.values() for p in (d.get('packs') or d.get('systems') or [])))
    for k in sorted(reads,key=lambda k:sum(k in d for d in W.values())): 
        n=sum(k in d for d in W.values()); print(f'{k:20} {n:4}  {sorted(reads[k])[:4]}')
