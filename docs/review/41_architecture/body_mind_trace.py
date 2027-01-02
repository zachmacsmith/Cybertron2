"""Log who reads and writes each person's record, mind and skill, and which world tables are read while a prompt is written.
Counts only; changes nothing in play (dict subclasses in place of dicts). Writes JSON to $C2TRACE at exit.

Instrument for body_mind_map.md (WF-1). Put this folder and the tree to measure on PYTHONPATH, then, before a bot run:
    import body_mind_trace; body_mind_trace.install()        # with C2TRACE=out.json in the environment
Play is unchanged by it (valley_s5, 4 days: the day, turn, perception and memory records are identical with and without)."""
import atexit, json, os, sys, threading, collections
LOG = collections.Counter()           # (record, key, op, effective site, phase)
PROMPT = collections.Counter()        # (builder, line function, table)
STEP = ["-"]; PHASE = threading.local()
ROOT = None
SKIP_FN = {"apply", "do", "_set", "p_set", "me", "store", "of", "get", "slot", "put", "has", "harm", "__init__"}
PASS_FILES = ("minds.py", "owners/body.py", "owners/people.py")

def rel(fn):
    i = fn.find("cybertron2/engine/")
    return fn[i + 18:] if i >= 0 else None

def site():
    f = sys._getframe(2)
    while f is not None:
        r = rel(f.f_code.co_filename)
        n = f.f_code.co_name
        if r is None or r in PASS_FILES or (n in SKIP_FN and r in ("state.py", "here.py", "world.py", "perceive.py")):
            f = f.f_back; continue
        if n in ("<lambda>", "<genexpr>", "<listcomp>", "<dictcomp>", "<setcomp>"):
            return f"{r}:{f.f_lineno}:{f.f_code.co_qualname.split('.<locals>')[0]}"
        return f"{r}:{f.f_lineno}:{n}"
    return "outside"

def phase(): return getattr(PHASE, "v", "") 

class T(dict):
    __slots__ = ("tag",)
    def _l(self, k, op):
        s = site()
        if s.startswith(("journal.py", "outside", "exchange.py")): return
        LOG[(self.tag, str(k), op, s, phase(), STEP[0])] += 1
    def __getitem__(self, k): self._l(k, "r"); return dict.__getitem__(self, k)
    def get(self, k, d=None): self._l(k, "r"); return dict.get(self, k, d)
    def __contains__(self, k): self._l(k, "r"); return dict.__contains__(self, k)
    def __setitem__(self, k, v): self._l(k, "w"); dict.__setitem__(self, k, v)
    def setdefault(self, k, d=None): self._l(k, "s"); return dict.setdefault(self, k, d)
    def update(self, *a, **kw):
        for k in dict(*a, **kw): self._l(k, "w")
        dict.update(self, *a, **kw)
    def pop(self, k, *d): self._l(k, "w"); return dict.pop(self, k, *d)
    def __deepcopy__(self, memo):
        import copy
        return {copy.deepcopy(k, memo): copy.deepcopy(v, memo) for k, v in dict.items(self)}
    def __reduce__(self): return (dict, (dict(dict.items(self)),))

class S(dict):
    """The world's top table: logs which table is read while a prompt is being written, and by which prompt function."""
    __slots__ = ()
    def _l(self, k):
        b = phase()
        if not b: return
        f = sys._getframe(2); line = None; near = None
        while f is not None:
            r = rel(f.f_code.co_filename)
            if r:
                near = near or f"{r}:{f.f_code.co_qualname.split('.<locals>')[0]}"
                if r in ("prompt.py", "view.py", "core.py", "iface.py", "evening.py") and f.f_code.co_name[0] != "<":
                    line = f"{r}:{f.f_code.co_name}"; break
            f = f.f_back
        PROMPT[(b, line, str(k), near)] += 1
    def __getitem__(self, k): self._l(k); return dict.__getitem__(self, k)
    def get(self, k, d=None): self._l(k); return dict.get(self, k, d)

def wrap(w):
    s = w.s
    for table, tag in (("people", "person"), ("mind", "mind"), ("know", "skill")):
        for n, rec in list(dict.items(s.get(table) or {})):
            if type(rec) is dict:
                t = T(rec); t.tag = tag; dict.__setitem__(s[table], n, t)
    for n, m in list(dict.items(s.get("mind") or {})):       # the day's part of a mind, where talk lands
        td = dict.get(m, "today")
        if type(td) is dict:
            t = T(td); t.tag = "mind.today"; dict.__setitem__(m, "today", t)
    if type(s) is dict:
        w.s = S(s)

def install():
    from cybertron2.engine import world as W, prompt as PR, view as VI, evening as EV, memory as ME, day as D, perceive as PC
    i0 = W.World.__init__
    def init(self, *a, **k):
        i0(self, *a, **k); wrap(self)
    W.World.__init__ = init
    from cybertron2.engine import state as ST
    a0 = ST.State.apply
    def apply(self, prim, place, **kw):
        out = a0(self, prim, place, **kw)
        if prim == "born": wrap(self)
        return out
    ST.State.apply = apply
    def ph(mod, name, label):
        f = getattr(mod, name)
        def g(*a, **k):
            old = phase(); PHASE.v = label
            try: return f(*a, **k)
            finally: PHASE.v = old
        g.__wrapped__ = f; g.__name__ = name
        setattr(mod, name, g)
    ph(PR, "system_prompt", "system"); ph(VI, "turn", "morning"); ph(EV, "prompt", "evening"); ph(EV, "answer_prompt", "evening answer")
    ph(EV, "meeting_block", "meeting block"); ph(EV, "meeting_prompt", "meeting")
    for n, l in (("talk_prompt", "talk"), ("lighten_prompt", "lighten"), ("fuse_prompt", "urgent"), ("meeting_wave_prompt", "road meeting"),
                 ("road_opening", "road opening"), ("schema_for", "schema")):
        if hasattr(PR, n): ph(PR, n, l)
    ph(D, "memory_text", "memory")
    for i, (name, t, step, fn) in enumerate(D.DAY):
        def mk(fn, name):
            def g(r, d, day):
                STEP[0] = name; wrap(r.w)
                try: return fn(r, d, day)
                finally: STEP[0] = "-"
            return g
        g = mk(fn, name); D.DAY = D.DAY[:i] + ((name, t, step, g),) + D.DAY[i + 1:]
        if name in D.EVENTS: D.EVENTS[name] = g
    atexit.register(dump)

def dump():
    p = os.environ.get("C2TRACE")
    if not p: return
    json.dump({"log": [[*k, v] for k, v in LOG.items()], "prompt": [[*k, v] for k, v in PROMPT.items()]}, open(p, "w"))
