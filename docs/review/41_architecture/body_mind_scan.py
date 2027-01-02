"""Where the engine reads and writes people's bodies, minds and skill, by syntax tree (body_mind_map.md, WF-1). Each site: (record, key,
op, file:line, function, spelling). Run: python3 body_mind_scan.py TREE [out.json]. It cannot see keys held in a variable."""
import ast, pathlib, json, sys, collections
ROOT = pathlib.Path(sys.argv[1]) / "cybertron2" / "engine"
BODY = {"hunger","missed","wounded","pregnant","father","gap_until","tired","walked","slept_out","cared","frailty","attack","defence","ate_raw"}
BODYPUB = {"stage","alive","sex","born","died","cause"}
MINDP = {"notes","pinned","interests","home_seen","concerns","plan_next","relations","messages"}
MINDM = {"of","get","slot","put","new","has","remember_land"}
NOT_PERSON = {"x.kinds"}
out = []
def const(n): return n.value if isinstance(n, ast.Constant) and isinstance(n.value, str) else None
def src(n):
    try: return ast.unparse(n)
    except Exception: return "?"
for p in sorted(ROOT.rglob("*.py")):
    r = str(p.relative_to(ROOT))
    if "/tests/" in r or r.startswith("tests"): continue
    t = ast.parse(p.read_text())
    par = {}
    for n in ast.walk(t):
        for c in ast.iter_child_nodes(n): par[c] = n
    def fn(n):
        while n in par:
            n = par[n]
            if isinstance(n, (ast.FunctionDef,)): return n.name
        return "<module>"
    for n in ast.walk(t):
        key = op = base = None
        if isinstance(n, ast.Subscript) and const(n.slice):
            key, base = const(n.slice), n.value
            op = "w" if isinstance(n.ctx, (ast.Store, ast.Del)) else "r"
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("get","setdefault","pop") and n.args and const(n.args[0]):
            key, base = const(n.args[0]), n.func.value
            op = "r" if n.func.attr == "get" else "w"
        if key:
            b = src(base); rec = None
            if key in BODY: rec = "body"
            elif key in MINDP: rec = "mind-on-person"
            elif key in ("mind","know") and b in ("s","w.s","self.s","self.w.s","self._w.s","day.w.s","here._w.s","w2.s","w"): rec = {"mind":"mind-table","know":"skill-table"}[key]
            elif b.endswith("mind.store"): rec = "mind.store"
            elif b.startswith(("MD.of(","PC.store(","store(w")): rec = "mind.store"
            if rec: out.append([rec, key, op, f"{r}:{n.lineno}", fn(n), b[:60]]); continue
        if isinstance(n, ast.Call):
            f = src(n.func)
            if f.startswith("MD.") and f[3:] in MINDM: out.append(["mind via minds.py", src(n.args[2])[:25] if len(n.args)>2 else "*", "w" if f[3:] in ("slot","put","new","remember_land") else "r", f"{r}:{n.lineno}", fn(n), f])
            elif f == "PC.store" or (f=="store" and r=="perceive.py"): out.append(["mind via perceive.store","*","?",f"{r}:{n.lineno}",fn(n),f])
            elif f.startswith("BO."): out.append(["body event", f[3:], "w", f"{r}:{n.lineno}", fn(n), f])
            elif f.endswith(".apply") and n.args and const(n.args[0]) in ("harm","die","born","learn"): out.append([f"apply {const(n.args[0])}", const(n.args[0]), "w", f"{r}:{n.lineno}", fn(n), f])
            elif f.endswith(".apply") and n.args and const(n.args[0])=="set":
                kw={k.arg:k.value for k in n.keywords}
                if const(kw.get("field")) in BODY|BODYPUB|MINDP: out.append(["apply set person", const(kw["field"]), "w", f"{r}:{n.lineno}", fn(n), f])
            elif f.split(".")[-1] in ("yield_mult","base_units","tired_units","tired") : out.append(["body question", f.split(".")[-1], "r", f"{r}:{n.lineno}", fn(n), f])
            elif f in ("LF.units","LF.units_here","units_here","LF.ration_factor","LF.late_pregnancy","LF.status","LF.failing","LF.showing","LF.load","LF.load_here","here.body","self._strength","_strength","LF.death_told","death_told"): out.append(["body question", f, "r", f"{r}:{n.lineno}", fn(n), f])
            elif f.startswith("KN.") or (f.startswith("LR.")): out.append(["skill question", f, "w" if f[3:] in ("tried","saw","seed","seed_world","_set","taught") else "r", f"{r}:{n.lineno}", fn(n), f])
        if isinstance(n, ast.Attribute) and n.attr == "know" and src(n.value).split(".")[-1] in ("mind","self","m") : out.append(["skill direct mind.know","know","r",f"{r}:{n.lineno}",fn(n),src(n)])
        if isinstance(n, ast.Attribute) and n.attr == "_w" and src(n.value).split(".")[-1] in ("here","view","best['here']","h") and r!="here.py": out.append(["round the gateway","_w","r",f"{r}:{n.lineno}",fn(n),src(par.get(n,n))[:60]])
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2], "w"))
C=collections.defaultdict(list)
for x in out: C[x[0]].append(x)
for k,v in C.items():
    fs=collections.Counter(x[3].split(":")[0] for x in v)
    print(f"{k}: {len(v)} sites, {len(fs)} files :: "+", ".join(f"{a} {b}" for a,b in fs.most_common(40)))
print("\nBODY reads by key:")
for k,c in collections.Counter(x[1] for x in C["body"]).most_common(): print(k,c,[f"{x[3]}{'*' if x[2]=='w' else ''}({x[5]})" for x in C["body"] if x[1]==k][:60])
