"""Which keys of a world file the engine's load reads: World(spec) on a spec whose dicts record every key read.
Paths are generalised: a record under a table (nodes, parcels, buildings, ...) is '*'. Prints {path: [seed steps]}."""
import sys, io, json, contextlib, copy, yaml, os, glob, collections
sys.path.insert(0, "/home/user/Cybertron2")
os.environ.setdefault("PYTHONHASHSEED", "0")
from cybertron2.engine import world as WD

READS = collections.defaultdict(set)
STEP = ["(init)"]
TABLES = {"nodes", "parcels", "roads", "buildings", "herds", "agents", "households", "lines", "areas", "waters", "relations",
          "knows", "aware_of", "fittings", "stock", "holdings", "rooms", "goods", "children", "institutions", "things"}

class T(dict):
    __slots__ = ("_p",)
    def _rec(self, k):
        last = self._p.split(".")[-1]
        READS[self._p + "." + ("*" if last in TABLES else str(k))].add(STEP[0])
    def _wrap(self, k, v):
        p = self._p + "." + ("*" if self._p.split(".")[-1] in TABLES or self._p.endswith("*") and False else str(k))
        if self._p.split(".")[-1] in TABLES:
            p = self._p + ".*"
        return wrap(v, p)
    def __getitem__(self, k):
        self._rec(k); return self._wrap(k, dict.__getitem__(self, k))
    def get(self, k, d=None):
        self._rec(k)
        return self._wrap(k, dict.__getitem__(self, k)) if dict.__contains__(self, k) else d
    def __contains__(self, k):
        self._rec(k); return dict.__contains__(self, k)
    def items(self):
        for k in dict.keys(self):
            self._rec(k)
            yield k, self._wrap(k, dict.__getitem__(self, k))
    def values(self):
        for k, v in self.items(): yield v
    def __deepcopy__(self, memo):
        return wrap(copy.deepcopy(dict(self), memo), self._p)
    def copy(self):
        return wrap(dict(self), self._p)

def wrap(v, p):
    if isinstance(v, T): return v
    if isinstance(v, dict):
        t = T({k: x for k, x in v.items()}); t._p = p
        for k in list(dict.keys(t)):
            dict.__setitem__(t, k, wrap(dict.__getitem__(t, k), p + "." + ("*" if p.split(".")[-1] in TABLES else str(k))))
        return t
    if isinstance(v, list):
        return [wrap(x, p + "[]") for x in v]
    return v

steps = list(WD.SEED_STEPS)
def tracked(name, fn):
    def g(w, spec):
        STEP[0] = name
        return fn(w, spec)
    return g
WD.SEED_STEPS = tuple((n, tracked(n, f)) for n, f in steps)

def load(spec):
    STEP[0] = "(init)"
    with contextlib.redirect_stdout(io.StringIO()):
        WD.World(wrap(spec, "w"))

which = sys.argv[1:]
for path in which:
    spec = yaml.safe_load(open(path))
    try:
        load(spec)
        print("loaded", path, file=sys.stderr)
    except Exception as e:
        print("FAILED", path, type(e).__name__, str(e)[:200], file=sys.stderr)
json.dump({k: sorted(v) for k, v in sorted(READS.items())}, sys.stdout, indent=0)
