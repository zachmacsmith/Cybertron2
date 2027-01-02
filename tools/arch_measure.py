#!/usr/bin/env python3
"""The overhaul's measures of encapsulation, counted on the syntax tree (Zach, 9 Dec, point 1; DA-20). tests/test_arch_ownership.py
holds their ceilings, which may only fall.

- writes outside the owner, per record kind: a state record (a key of the world's state: herds, people, containers, ...) changed
  from a module that is not its owner, in any spelling: a store or delete through `w.s["herds"]`, `w.s.get("herds")`, an alias of
  `w.s`, a view's live records (`here.herds()`, `w.goods(cid)`) or a local name bound from any of these; a mutating method on them
  (`pop`, `update`, `append`, ...); or a primitive (`w.apply("set", ref=("herd", ...))`, `w.apply("new_herd", ...)`), mapped to the
  kind it changes. The primitives themselves (functions registered in world.PRIMITIVES, named `p_*`) are the store, not counted;
  a primitive defined in its kind's owner is one of the owner's named operations, so applying it (`w.apply("create", ...)`) is a
  call of the owner, not a write from outside. A generic setter (GENERIC: one that takes the field or fields to write, as `set`,
  `set_thing`, `gear_night`, `transit`, `office`, `set_res`, `set_share`) is never an owner's operation, wherever it is defined.
- reads outside the owner, per record kind: each other place that reaches a record of that kind.
- the largest import cycle: the largest strongly connected set of cybertron2 modules, counting imports inside functions.
- imports inside functions: import statements of cybertron2 modules placed inside a function or method.
- a package's imports into the engine: import statements in the package's folder that name a cybertron2.engine module, and how
  many engine modules they name.
- slot kinds per package: the slots its manifest fills.

Run from the repository root:  python3 tools/arch_measure.py   (prints every measure)
"""
from __future__ import annotations

import ast
import collections
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PKG = ROOT / "cybertron2"

# Each record kind's owner: the modules (relative to cybertron2/) allowed to write it. A kind with no owner yet has none: every
# access to it is outside.
OWNERS = {
    "herds": ("engine/features/herding/state.py",),
    "containers": ("engine/owners/goods.py",),
    "people": ("engine/owners/people.py",),
    "buildings": ("engine/features/building/state.py",),
    "parcels": ("engine/owners/parcels.py",),                    # its stocks and ground
    "farming": ("engine/features/farming/state.py",),            # each parcel's crop, soil and holdings (s["farming"]["crops"], DA-24)
    "waters": ("engine/features/waters/bodies.py",),             # a water body's record and its shared stocks (D2-229)
    "wild": ("engine/features/wild/",),
    "mind": ("engine/minds.py", "engine/perceive.py", "engine/memory.py"),   # the minds' own modules (DG-1)
    "know": ("engine/knowledge.py", "engine/learning.py"),
    "roads": ("engine/features/roads/",),                     # a road's record (s["roads"]): roads' folder (the roads carve)
}

# Fields of a record that are another owner's, by (kind, field), written by the generic setters (set, set_thing, gear_night) only
# from that owner: of things (containers other than hands or a stock), the dead's (remains, carcasses), the set things' (snares,
# traps, nets) and a process's lot (processing/process.py: its lots are written by it alone); of a person, the body's. An owner's own generic
# setter, its field a variable, is inside it.
FACETS = {("containers", f): "engine/owners/dead.py" for f in ("cairn", "cairn_day", "cairn_by", "buried", "grave", "depth", "eaten",
                                                               "burnt", "dug", "cached", "birds")} | \
         {("containers", f): "engine/owners/sets.py" for f in ("set", "catch", "caught", "robbed", "robbed_by", "parcel", "gear", "pieces",
                                                               "lost")} | \
         {("containers", "lot"): "engine/features/processing/process.py"} | \
         {("people", "chore_carry"): "engine/book.py", ("people", "plan_next"): "engine/minds.py", ("people", "home_seen"): "engine/minds.py"} | \
         {("people", f): "engine/body/__init__.py" for f in ("walked", "tired", "slept_out", "stage", "pregnant", "father", "gap_until",
                                                           "cared")} | \
         {("buildings", f): "engine/features/processing/process.py" for f in ("smoke", "fire_hit")} | {("buildings", "worn"): "engine/features/building/fitting_wear.py"} | \
         {("buildings", f): "engine/settle.py" for f in ("raided", "theft")} | \
         {("buildings", "vermin"): "engine/features/wild/vermin.py", ("buildings", "sections"): "engine/features/wild/mills.py"} | \
         {("buildings", f): "engine/features/wild/weir.py" for f in ("weir_work", "gap", "gap_set")} | \
         {("parcels", "works"): "engine/features/farming/farm.py"}

# The world's state keys that are records.
KINDS = ("acts", "agreements", "books", "buildings", "claims", "containers", "events", "farming", "herds", "institutions", "know", "life",
         "mind", "nodes", "offers", "parcels", "people", "roads", "waters", "wild")

# A view's live records, by the method that returns them.
VIEWS = {"herds": "herds", "parcels": "parcels", "buildings": "buildings", "offers": "offers", "goods": "containers",
         "agreements": "agreements"}

# What each primitive changes (world.PRIMITIVES); "set" by its ref's kind.
PRIMS = {
    "transfer": "containers", "create": "containers", "destroy": "containers", "wear": "containers", "new_thing": "containers",
    "set_thing": "containers", "lay": "containers", "unlay": "containers", "gear_night": "containers", "rot": "containers",
    "mend": "containers",
    "draw": "parcels", "reap": "farming", "add_res": "parcels", "set_res": "parcels", "set_share": "farming", "shares": "farming", "plots": "parcels",
    "raise": "buildings",
    "new_herd": "herds", "split_herd": "herds",
    "admit": "institutions", "leave": "institutions", "found": "institutions", "office": "institutions", "learn": "know",
    "depart": "people", "arrive": "people", "harm": "people", "die": "people", "born": "people", "partner": "people",
    "transit": "people",
    "claim": "claims", "end_claim": "claims", "offer": "offers", "close_offer": "offers", "agree": "agreements",
    "leg": "agreements", "close_agreement": "agreements", "traces": "roads", "set_wild": "wild", "book": "books",
}
# The generic setters: primitives that write whichever field or fields their caller names. Applying one is a write from outside
# even when an owner defines it; its owner's own named operations wrap it.
GENERIC = {"set", "set_thing", "gear_night", "transit", "office", "set_res", "set_share"}
SET_KINDS = {"building": "buildings", "parcel": "parcels", "herd": "herds", "person": "people", "offer": "offers"}
MUTATORS = {"pop", "update", "setdefault", "append", "extend", "insert", "remove", "clear", "popitem", "add", "discard", "sort",
            "reverse"}


def _files():
    for p in sorted(PKG.rglob("*.py")):
        if "tests" not in p.relative_to(PKG).parts:                          # a feature's own tests are not engine code (DA-25 item 5a)
            yield p, p.relative_to(PKG).as_posix()


def _owner(kind, rel) -> bool:
    return any(rel == o or (o.endswith("/") and rel.startswith(o)) for o in OWNERS.get(kind, ()))


def _const(n):
    return n.value if isinstance(n, ast.Constant) and isinstance(n.value, str) else None


def _is_state(n, s_names) -> bool:
    """`x.s` (the world's state), or a local name bound to it."""
    return (isinstance(n, ast.Attribute) and n.attr == "s") or (isinstance(n, ast.Name) and n.id in s_names)


def _access(n, s_names):
    """The record kind this expression reaches directly, else None."""
    if isinstance(n, ast.Subscript) and _is_state(n.value, s_names) and _const(n.slice) in KINDS:
        return _const(n.slice)
    if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("get", "setdefault")
            and _is_state(n.func.value, s_names) and n.args and _const(n.args[0]) in KINDS):
        return _const(n.args[0])
    if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "table" and n.args
            and _const(n.args[0]) in KINDS):                             # a view's table by key (Here.table, NodeView.table)
        return _const(n.args[0])
    if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in VIEWS
            and not (isinstance(n.func.value, ast.Name) and n.func.value.id.isupper())):
        return VIEWS[n.func.attr]
    return None


class _Alias:
    """Names bound to records, by where each is bound: a name stands for what it was last bound to before the line read (`at`), so
    one rebound to a copy (wk = dict(wk)) no longer stands for the record. A binding to a container of records (a list, a sorted
    list, a comprehension) marks the name `elems`: changing the container itself (kills.append) is not a write to the records,
    changing one of them (kills[0]["x"] = ...) is."""

    def __init__(self):
        self.binds, self.at = {}, 0

    def bind(self, name, line, kind, elems):
        bs = self.binds.setdefault(name, {})
        if bs.get(line, (None,))[0] is None:                    # a later pass may know the kind an earlier could not
            bs[line] = (kind, elems)

    def lookup(self, name):
        bs = self.binds.get(name)
        if not bs:
            return None, False
        before = [ln for ln in bs if ln < self.at]
        return bs[max(before) if before else min(bs)]

    def get(self, name):
        return self.lookup(name)[0]


def _chain_kind(n, s_names, alias):
    """The kind a chain is rooted at: an access somewhere along it, or an aliased name at its root (not a container of records
    changed itself)."""
    m = n
    while True:
        k = _access(m, s_names)
        if k:
            return k
        if isinstance(m, (ast.Subscript, ast.Attribute)):
            m = m.value
        elif isinstance(m, ast.Call) and isinstance(m.func, ast.Attribute):
            m = m.func.value
        elif isinstance(m, ast.Name):
            kind, elems = alias.lookup(m.id)
            return None if elems and m is n else kind
        else:
            return None


def _holds_elems(v) -> bool:
    """A value that is a new container of records (their references), not a record itself."""
    if isinstance(v, ast.IfExp):
        return _holds_elems(v.body) or _holds_elems(v.orelse)
    if isinstance(v, ast.BoolOp):
        return any(_holds_elems(x) for x in v.values)
    if isinstance(v, (ast.ListComp, ast.GeneratorExp, ast.SetComp, ast.DictComp)):
        return True
    return isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id in ("list", "sorted", "reversed", "tuple")


def _value_kind(v, s_names, alias):
    """The kind of the records a value holds by reference (so a write through a name bound to it writes them): the chain itself,
    either branch of a conditional, the element of a comprehension, or the first argument of next, list, sorted, reversed, iter."""
    if isinstance(v, ast.IfExp):
        return _value_kind(v.body, s_names, alias) or _value_kind(v.orelse, s_names, alias)
    if isinstance(v, ast.BoolOp):
        return next((k for x in v.values if (k := _value_kind(x, s_names, alias))), None)
    if isinstance(v, (ast.ListComp, ast.GeneratorExp, ast.SetComp)):
        return _value_kind(v.elt, s_names, alias)
    if isinstance(v, ast.DictComp):
        return _value_kind(v.value, s_names, alias)
    if isinstance(v, ast.Call) and isinstance(v.func, ast.Name):
        if v.func.id in ("next", "list", "sorted", "reversed", "iter", "tuple") and v.args:
            return _value_kind(v.args[0], s_names, alias)
        return None
    if isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.func.attr == "copy":
        return None
    if isinstance(v, (ast.Subscript, ast.Attribute, ast.Name, ast.Call)):
        return _chain_kind(v, s_names, alias)
    return None


def _targets(t):
    if isinstance(t, ast.Name):
        yield t.id
    elif isinstance(t, (ast.Tuple, ast.List)):
        for e in t.elts:
            yield from _targets(e)
    elif isinstance(t, ast.Starred):
        yield from _targets(t.value)


def _scopes(tree):
    """Each function (and the module body) with the nodes that belong to it, nested functions excluded."""
    out = [(tree, None)]
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            out.append((n, n))
    for scope, fn in out:
        nodes = []
        stack = list(ast.iter_child_nodes(scope))
        while stack:
            x = stack.pop()
            if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)) and x is not scope:
                if isinstance(x, ast.ClassDef):
                    stack.extend(y for y in ast.iter_child_nodes(x) if not isinstance(y, (ast.FunctionDef, ast.AsyncFunctionDef)))
                continue
            nodes.append(x)
            stack.extend(ast.iter_child_nodes(x))
        yield fn, nodes


def _primitive_fns(tree):
    return {n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("p_")}


def owned_primitives() -> set:
    """The primitives an owner defines (`def p_<name>` in an owner's module): applying one calls the owner."""
    out = set()
    files = {(kind, o) for kind, paths in OWNERS.items() for o in paths} | {(kind, o) for (kind, _), o in FACETS.items()}
    for kind, o in sorted(files):
        if o.endswith(".py"):
            tree = ast.parse((PKG / o).read_text())
            out |= {n.name[2:] for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("p_")
                    and PRIMS.get(n.name[2:]) == kind}
    return out - GENERIC


def access_sites(only=None):
    """Every (kind, rel path, line, "read" | "write") outside the kind's owner."""
    sites, owned = [], owned_primitives()
    for p, rel in _files():
        if only and rel not in only:
            continue
        tree = ast.parse(p.read_text())
        prims = _primitive_fns(tree)
        skip = set()
        for f in prims:
            skip |= {id(x) for x in ast.walk(f)}
        for fn, nodes in _scopes(tree):
            if fn is not None and id(fn) in skip:
                continue
            s_names = {t for n in nodes if isinstance(n, ast.Assign) and _is_state(n.value, ()) for tt in n.targets for t in _targets(tt)}
            alias = _Alias()
            for _ in range(2):                                           # names bound from records, and names bound from those
                for n in nodes:
                    pairs = []
                    if isinstance(n, ast.Assign):
                        pairs = [(t, n.value, None) for t in n.targets]
                    elif isinstance(n, (ast.AnnAssign, ast.NamedExpr)) and n.value is not None:
                        pairs = [(n.target, n.value, None)]
                    elif isinstance(n, ast.For):                  # a comprehension's name lives in it alone: not an alias
                        pairs = [(n.target, n.iter, False)]       # a loop's name: each element, a record
                    for t, v, elems in pairs:
                        alias.at = n.lineno
                        k = _value_kind(v, s_names, alias)
                        for name in _targets(t):
                            alias.bind(name, n.lineno, k, _holds_elems(v) if elems is None else elems)
            writes, reads, facet = set(), set(), {}
            for n in nodes:
                alias.at = getattr(n, "lineno", 0)
                tgts = []
                if isinstance(n, (ast.Assign, ast.Delete)):
                    tgts = n.targets
                elif isinstance(n, (ast.AugAssign, ast.AnnAssign)):
                    tgts = [n.target]
                for t in tgts:
                    for tt in ([t] if not isinstance(t, (ast.Tuple, ast.List)) else t.elts):
                        if isinstance(tt, (ast.Subscript, ast.Attribute)):
                            k = _chain_kind(tt.value, s_names, alias)
                            if k:
                                writes.add((k, tt.lineno))
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
                    if n.func.attr in MUTATORS:
                        if n.func.attr == "setdefault" and _is_state(n.func.value, s_names) and n.args and _const(n.args[0]) in KINDS:
                            writes.add((_const(n.args[0]), n.lineno))
                        else:
                            k = _chain_kind(n.func.value, s_names, alias)
                            if k:
                                writes.add((k, n.lineno))
                    elif n.func.attr == "apply" and n.args and _const(n.args[0]):
                        prim = _const(n.args[0])
                        k = None if prim in owned else PRIMS.get(prim)
                        if prim == "set":
                            ref = next((kw.value for kw in n.keywords if kw.arg == "ref"), None)
                            k = SET_KINDS.get(_const(ref.elts[0])) if isinstance(ref, ast.Tuple) and ref.elts else "unknown"
                        if prim in ("set", "set_thing", "gear_night") and k:
                            fv = next((kw.value for kw in n.keywords if kw.arg == "field"), None)
                            if _const(fv) is not None:
                                fo = FACETS.get((k, _const(fv)))
                                if fo:
                                    facet[n.lineno] = fo
                            elif rel in {o for (kk, _), o in FACETS.items() if kk == k}:
                                facet[n.lineno] = rel             # an owner's own generic setter
                        if k:
                            writes.add((k, n.lineno))
                k = _access(n, s_names)
                if k:
                    reads.add((k, n.lineno))
            for k, line in writes:
                if not (rel == facet[line] if line in facet else _owner(k, rel)):
                    sites.append((k, rel, line, "write"))
            for k, line in reads - writes:
                if not _owner(k, rel):
                    sites.append((k, rel, line, "read"))
    return sorted(set(sites))


def outside(kind_filter=None) -> dict:
    """{kind: {"write": n, "read": n}} outside each kind's owner."""
    out = collections.defaultdict(lambda: {"write": 0, "read": 0})
    for k, _, _, how in access_sites():
        if kind_filter is None or k == kind_filter:
            out[k][how] += 1
    return dict(out)


def _module(rel):
    return "cybertron2." + rel[:-3].replace("/", ".").removesuffix(".__init__")


def _imports(tree, mod):
    """(module named, inside a function) for each cybertron2 import in a tree."""
    fn_nodes = set()
    for f in ast.walk(tree):
        if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
            fn_nodes |= {id(x) for x in ast.walk(f) if x is not f}
    pkg = mod.rsplit(".", 1)[0]
    for n in ast.walk(tree):
        names = []
        if isinstance(n, ast.Import):
            names = [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            base = n.module or ""
            if n.level:
                base = ".".join(pkg.split(".")[: len(pkg.split(".")) - n.level + 1]) + ("." + base if base else "")
            names = [base] + [f"{base}.{a.name}" for a in n.names]
        for x in names:
            if x.startswith("cybertron2"):
                yield n, x, id(n) in fn_nodes
    for n in tree.body:                                                  # an interface's names loaded on first use (`LAZY`): its imports
        if (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "LAZY" for t in n.targets)
                and isinstance(n.value, ast.Dict)):
            for v in n.value.values:
                if isinstance(v, ast.Constant) and isinstance(v.value, str):
                    yield n, f"{pkg}.{v.value.partition(':')[0]}", False


def import_graph():
    mods = {_module(rel): p for p, rel in _files()}
    g = collections.defaultdict(set)
    inside = 0
    for m, p in mods.items():
        seen = set()
        for n, x, inner in _imports(ast.parse(p.read_text()), m):
            if x in mods and x != m:
                g[m].add(x)
            if inner and id(n) not in seen:
                seen.add(id(n))
                inside += 1
    return mods, g, inside


def largest_cycle() -> int:
    mods, g, _ = import_graph()
    index, low, on, stack, best, i = {}, {}, set(), [], [0], [0]

    def strong(v):
        index[v] = low[v] = i[0]
        i[0] += 1
        stack.append(v)
        on.add(v)
        for w in g[v]:
            if w not in index:
                strong(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            n = 0
            while True:
                x = stack.pop()
                on.discard(x)
                n += 1
                if x == v:
                    break
            best[0] = max(best[0], n)

    sys.setrecursionlimit(10000)
    for v in sorted(mods):
        if v not in index:
            strong(v)
    return best[0]


def imports_inside_functions() -> int:
    return import_graph()[2]


def package_imports(folder="engine/features/wild") -> tuple:
    """(import statements, modules named) from a feature's folder (relative to cybertron2/) out of it: into the core and into other
    features (DA-23). A module is a file, so a subpackage (engine/owners/, a feature's folder) counts as the modules named in it."""
    own = "cybertron2." + folder.strip("/").replace("/", ".")
    out = lambda x: x.startswith("cybertron2.") and x != own and not x.startswith(own + ".")
    stmts, named = 0, set()
    for p, rel in _files():
        if not rel.startswith(folder.strip("/") + "/"):
            continue
        tree = ast.parse(p.read_text())
        for n, x, _ in _imports(tree, _module(rel)):
            if out(x) and (ROOT / (x.replace(".", "/") + ".py")).exists():
                named.add(x)                                                 # a module, at any depth (a subpackage is its modules)
        stmts += sum(1 for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))
                     and any(out(x) for x in ([a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""])))
    return stmts, len(named)


def package_reads() -> int:
    """The core's read sites of the packages (QA-67): calls of packages.slot, calls, records, keyed or hook outside packages.py, so a slot
    nested in a mapping is not counted lower than the places that read it."""
    n = 0
    for p in sorted((ROOT / "cybertron2").rglob("*.py")):
        rel = str(p.relative_to(ROOT))
        if rel.endswith("engine/packages.py") or not rel.startswith("cybertron2/engine/") or rel.startswith("cybertron2/engine/features/"):
            continue
        tree = ast.parse(p.read_text())
        names = {a.asname or a.name for x in ast.walk(tree) if isinstance(x, ast.ImportFrom) and x.module == "cybertron2.engine"
                 for a in x.names if a.name == "packages"}
        n += sum(1 for x in ast.walk(tree) if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute)
                 and isinstance(x.func.value, ast.Name) and x.func.value.id in names and x.func.attr in ("slot", "calls", "records", "keyed", "hook"))
    return n


def slot_kinds(module="cybertron2.engine.features.wild.package") -> int:
    sys.path.insert(0, str(ROOT))
    import dataclasses
    import importlib
    pk = importlib.import_module(module).PACKAGE
    return sum(1 for f in dataclasses.fields(pk) if f.name != "name" and getattr(pk, f.name))



# ---------------------------------------------------------------------------------------------------------------------- features
# The locality queue (DA-24): a feature carved whole has one public interface module; code outside its folder imports only that,
# and reads none of its records. Counted per feature from the syntax tree.
FEATURE_RECORDS = {"herding": ("herds",), "farming": ("farming",), "building": ("buildings",), "wild": (), "woods": (), "life": (), "waters": ("waters",), "weather": (), "stores": (), "roads": ("roads",), "gear": (), "processing": ()}
FEATURE_INTERFACE = {"herding": "api", "farming": "api", "wild": "api", "woods": "api", "life": "api", "building": "api", "waters": "api", "weather": "api", "stores": "api", "roads": "api", "gear": "api", "processing": "api", "bots": "api"}
# A feature whose records are fields of another kind's record: {field: the record it is read on}, None for any, "set" for a set
# thing's `set` (a name bound from a `set` access, or the access itself). Reads of them outside the folder and outside the field's
# FACETS owner are counted with the feature's reads.
FEATURE_FIELDS = {"gear": {"pieces": None, "gear": "set"},     # a container's pieces; a set thing's laid gear and its pieces
                  "processing": {"lot": None, "holds_kg": None}}   # a lot on a thing; a container fitting's hold (a bare "process" key is
#                                                                  left out: a lot's, a fitting's and a technique's alike)


def feature_use(feat) -> dict:
    """How code outside a feature's folder reaches it: the modules importing it (core, other features, outside the engine), the
    names they use from it, the outside modules importing any of its modules but its interface, and the reads of its records."""
    pre = f"cybertron2.engine.features.{feat}"
    folder = f"engine/features/{feat}/"
    iface = FEATURE_INTERFACE.get(feat)
    importers, names, past = collections.defaultdict(set), set(), set()
    for p, rel in _files():
        if rel.startswith(folder):
            continue
        mod = _module(rel)
        tree = ast.parse(p.read_text())
        aliases = {}
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom) and n.module and (n.module == pre or n.module.startswith(pre + ".")):
                if n.module == pre:                                          # from features.x import mod as A
                    for a in n.names:
                        aliases[a.asname or a.name] = a.name
                        importers[mod].add(a.name)
                else:                                                        # from features.x.mod import name
                    sub = n.module[len(pre) + 1:].split(".")[0]
                    importers[mod].add(sub)
                    names.update(f"{sub}.{a.name}" for a in n.names)
            elif isinstance(n, ast.Import):
                for a in n.names:
                    if a.name.startswith(pre + "."):
                        sub = a.name[len(pre) + 1:].split(".")[0]
                        aliases[a.asname or a.name] = sub
                        importers[mod].add(sub)
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in aliases:
                names.add(f"{aliases[n.value.id]}.{n.attr}")
        if iface and importers.get(mod, set()) - {iface}:
            past.add(mod)
    kinds = FEATURE_RECORDS.get(feat, ())
    reads = sum(1 for k, rel, _, how in access_sites() if k in kinds and how == "read" and not rel.startswith(folder))
    reads += len(field_reads(feat))
    eng = "cybertron2.engine."
    return {"core": sum(1 for m in importers if m.startswith(eng) and not m.startswith(eng + "features.")),
            "features": sum(1 for m in importers if m.startswith(eng + "features.")),
            "outside": sum(1 for m in importers if not m.startswith(eng)),
            "names": len(names), "past interface": len(past) if iface else len(importers), "reads": reads}

def _set_access(n) -> bool:
    """An expression that reaches a set thing's `set` (c["set"], c.get("set"), (c.get("set") or {}))."""
    return any((isinstance(x, ast.Subscript) and _const(x.slice) == "set") or
               (isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr == "get" and x.args and _const(x.args[0]) == "set")
               for x in ast.walk(n))


def field_reads(feat) -> list:
    """(rel path, line, field) of each read of a feature's fields (FEATURE_FIELDS) outside its folder and the field's FACETS owner:
    x[f], x.get(f), f in x and f not in x, where x is the record the field is read on."""
    fields = FEATURE_FIELDS.get(feat) or {}
    if not fields:
        return []
    folder = f"engine/features/{feat}/"
    owners = {o for (_, f), o in FACETS.items() if f in fields}
    out = []
    for p, rel in _files():
        if rel.startswith(folder) or rel in owners:
            continue
        tree = ast.parse(p.read_text())
        for fn, nodes in _scopes(tree):
            sets = {t for n in nodes if isinstance(n, ast.Assign) and _set_access(n.value) for tt in n.targets for t in _targets(tt)}
            on_set = lambda x: _set_access(x) or (isinstance(x, ast.Name) and x.id in sets)
            for n in nodes:
                hits = []
                if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Load):
                    hits = [(_const(n.slice), n.value)]
                elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args:
                    hits = [(_const(n.args[0]), n.func.value)]
                elif isinstance(n, ast.Compare) and len(n.ops) == 1 and isinstance(n.ops[0], (ast.In, ast.NotIn)):
                    hits = [(_const(n.left), n.comparators[0])]
                for f, on in hits:
                    if f in fields and (fields[f] is None or on_set(on)):
                        out.append((rel, n.lineno, f))
    return sorted(set(out))


def private_uses(where="tests") -> dict:
    """Per feature, the uses of its underscore names from outside its folder (an import of one, or an attribute through an alias of
    one of its modules), in `where` ("cybertron2", "tools" or "tests"): the conventions Python does not enforce, counted. "tests" holds
    tests/ and each feature's own tests (DA-25 item 5a), so a feature's test using another feature's underscore names counts there."""
    pre = "cybertron2.engine.features"
    out = collections.Counter()
    files = sorted((ROOT / where).rglob("*.py"))
    if where == "tests":
        files += sorted((ROOT / "cybertron2/engine/features").glob("*/tests/*.py"))
    for p in files:
        rel = str(p.relative_to(ROOT))
        if where == "cybertron2" and "/tests/" in rel:
            continue
        tree = ast.parse(p.read_text())
        alias = {}
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom) and n.module and (n.module == pre or n.module.startswith(pre + ".")):
                sub = n.module[len(pre) + 1:].split(".")[0] if n.module != pre else None
                for a in n.names:
                    feat = sub or a.name
                    if f"engine/features/{feat}/" in rel:
                        continue
                    if a.name.startswith("_") and not a.name.startswith("__"):
                        out[feat] += 1
                    alias[a.asname or a.name] = feat
            elif isinstance(n, ast.Import):
                for a in n.names:
                    if a.name.startswith(pre + ".") and a.asname:           # import features.x.mod as A
                        feat = a.name[len(pre) + 1:].split(".")[0]
                        if f"engine/features/{feat}/" not in rel:
                            alias[a.asname] = feat
        for n in ast.walk(tree):
            if (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias
                    and n.attr.startswith("_") and not n.attr.startswith("__")):
                out[alias[n.value.id]] += 1
    return dict(out)


def test_module_reaches() -> dict:
    """Per feature, the tests outside its folder that import one of its modules other than its interface (DA-25 item 5b), as
    (test file, module) pairs: a test of another feature that seeds or patches this one's records, or a test in tests/ not yet
    moved. Each pair counts once, however often the module is read."""
    pre = "cybertron2.engine.features."
    feats = {q.parent.name for q in (ROOT / "cybertron2/engine/features").glob("*/api.py")}
    out = collections.Counter()
    files = sorted((ROOT / "tests").glob("test_*.py")) + sorted((ROOT / "cybertron2/engine/features").glob("*/tests/*.py"))
    for p in files:
        rel = p.relative_to(ROOT).parts
        own = rel[3] if rel[0] == "cybertron2" else None
        hits = set()
        for n in ast.walk(ast.parse(p.read_text())):
            mods = []
            if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith(pre):
                rest = n.module[len(pre):].split(".")
                mods = [(rest[0], a.name) for a in n.names] if len(rest) == 1 else [(rest[0], rest[1])]
            elif isinstance(n, ast.Import):
                mods = [tuple(a.name[len(pre):].split(".")[:2]) for a in n.names if a.name.count(".") > 3 and a.name.startswith(pre)]
            hits |= {(f, m) for f, m in mods if f in feats and f != own and m != "api"}
        for f, _ in hits:
            out[f] += 1
    return dict(out)


def two_way() -> list:
    """The core modules that are both floor and caller (DA-25 rule R3): imported by a feature module and importing one, counting
    imports inside functions. A floor file names no feature; a caller file is imported by none; the target is none of either kind."""
    mods, g, _ = import_graph()
    feat = "cybertron2.engine.features"
    core = {m for m in mods if m.startswith("cybertron2.engine.") and not m.startswith(feat)}
    stood_on = {x for m, xs in g.items() if m.startswith(feat + ".") for x in xs if x in core}
    names = {m for m in core if any(x.startswith(feat + ".") for x in g.get(m, ()))}
    return sorted(m[len("cybertron2.engine."):] for m in stood_on & names)


def stands_on_feature() -> dict:
    """The core modules a feature imports that reach a feature through core imports alone (DA-25 rule R3, read transitively): {module:
    the first such chain}. two_way counts direct imports only; a floor file importing a caller that imports a feature is on this list."""
    mods, g, _ = import_graph()
    feat = "cybertron2.engine.features"
    core = {m for m in mods if m.startswith("cybertron2.engine.") and not m.startswith(feat)}
    stood_on = {x for m, xs in g.items() if m.startswith(feat + ".") for x in xs if x in core}
    out = {}
    for m in sorted(stood_on):
        seen, q, hit = {m: None}, [m], None
        while q and not hit:
            x = q.pop(0)
            for y in sorted(g.get(x, ())):
                if y.startswith(feat + "."):
                    hit = (x, y)
                    break
                if y in core and y not in seen:
                    seen[y] = x
                    q.append(y)
        if hit:
            path = [hit[0]]
            while seen[path[-1]] is not None:
                path.append(seen[path[-1]])
            short = [x[len("cybertron2.engine."):] for x in reversed(path)]
            out[short[0]] = " -> ".join(short + [hit[1][len(feat) + 1:]])
    return out


def core_use() -> dict:
    """How the features reach the core (DA-24's interfaces phase): for each core module (cybertron2.engine.<m>, outside
    engine/features), the feature folders importing it, the feature modules importing it and the distinct names they use (a name
    imported from it, or an attribute through an alias of it). The modules most leaned on are where small interfaces pay first."""
    eng, pre = "cybertron2.engine", "cybertron2.engine.features"
    feats, mods, names = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
    for p in sorted((ROOT / "cybertron2/engine/features").rglob("*.py")):
        rel = str(p.relative_to(ROOT))
        if "/tests/" in rel:
            continue
        feat = rel.split("/")[3]
        tree = ast.parse(p.read_text())
        alias = {}
        def core(m):
            return m.startswith(eng + ".") and not m.startswith(pre)
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom) and n.module and (n.module == eng or core(n.module)):
                for a in n.names:
                    full = n.module + "." + a.name
                    if _is_module(full):                                 # from engine import data as DT
                        m = full[len(eng) + 1:]
                        feats[m].add(feat); mods[m].add(rel); alias[a.asname or a.name] = m
                    elif n.module != eng:                                # from engine.data import ITEMS
                        m = n.module[len(eng) + 1:]
                        feats[m].add(feat); mods[m].add(rel); names[m].add(a.name)
            elif isinstance(n, ast.Import):
                for a in n.names:
                    if core(a.name):
                        m = a.name[len(eng) + 1:]
                        feats[m].add(feat); mods[m].add(rel)
                        if a.asname:
                            alias[a.asname] = m
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias:
                names[alias[n.value.id]].add(n.attr)
    return {m: {"features": len(feats[m]), "modules": len(mods[m]), "names": len(names[m])}
            for m in sorted(feats, key=lambda m: (-len(mods[m]), -len(names[m]), m))}


def _is_module(dotted) -> bool:
    """Whether a dotted cybertron2 name is a module or package (a file or a folder), not a name inside one."""
    rel = ROOT / dotted.replace(".", "/")
    return rel.with_suffix(".py").exists() or (rel / "__init__.py").exists()


def main():
    o = outside()
    print("| record | writes outside its owner | reads outside its owner | owner |")
    print("|---|---|---|---|")
    for k in sorted(o, key=lambda k: -(o[k]["write"] + o[k]["read"])):
        print(f"| {k} | {o[k]['write']} | {o[k]['read']} | {', '.join(OWNERS.get(k, ())) or 'none yet'} |")
    print()
    s, m = package_imports()
    print(f"largest import cycle: {largest_cycle()} modules")
    print(f"imports inside functions: {imports_inside_functions()}")
    print(f"wild's imports out of its folder: {s} statements, {m} modules")
    print(f"wild's slot kinds: {slot_kinds()}")


if __name__ == "__main__":
    main()
