"""The packages (W-112; proposals/feature_packages.md §4; target.md §15): a feature that is a package declares, in one manifest
(`PACKAGE` in its `package.py`), what it adds to the engine; the core reads it through this module and names no package.

`INSTALLED` is the composition root: the packages, in load order. A manifest names its code by dotted path ("module:attribute"),
resolved when the core first reads it, so loading the manifests imports no feature code and no import runs in a circle. At load
each named function is checked, from its source, to take the arguments the core passes it (QA-67).

A manifest fills three kinds of slot (QA-67):

- **hooks** (`HOOKS`): {point: ref or refs}, each point's arguments declared once; the core reads `hook("work.lead")`.
  `work` (a technique's work, the tend act), `day` (the day's steps), `signs` (what is sensed), `building` (its own fields as it
  is made, its line, a rate at its fittings), `place` (spate, rats, what is stocked), `person` (a feature's answer to a death,
  called inside the primitive where the feature's code ran: the core events design, LA-13), `parcel` (a feature's answer to the
  claims on a parcel changing: a field's holdings follow them), `goods` (a feature's answer to goods made, gone, moved and worn
  in a container, inside the goods' owner's primitives: gear's pieces).
- **keyed records** (`RECORDS`): (key, {part: ref}), each part's arguments declared; the core reads `records(name)` or
  `keyed(name, key)`. `renewal` (a nightly rule: rule, context, after), `monuments` (a monument kind: site, upgrade, repair, sound,
  broke_signs).
- **registries** (`REGISTRIES`): declarative entries the core joins or orders by their own key, each checked at load:

| Slot | Holds | Read by |
|---|---|---|
| `rows` | (table, how, ref, [late or ("after", row)]): rows or fields joined onto a shared table (`_joined`'s layers); rows added right after a row of it | data.py |
| `night` | (name, ref, after): a part of the night, run after the named core part | night.parts |
| `here` | (namespace, ref): a class (here, world) giving the package's reads at a place: `here.<namespace>` | here.Here |
| `yields` | (kind, ref): a technique's yield kind and its handler (work.Work) | work.handlers |
| `when` | (key, ref (here, value) -> bool): a condition a sign row's `when` may name | perceive |
| `faces` | (verb, ref (argument maker) -> [faces]): faces a package adds to a core act | verbs.VERB |
| `who` | (name, ref (here) -> bool): a condition a shape may name | iface.allowed |
| `builds` | modules with reads(what), build(here, mind, a, party, what), left(here, what, a): parts it builds | building's acts.build |
| `sets` | modules with sets(thing), set_gap(here, mind, a), set_cost(here, a): things it sets | verbs._set, verbs.cost |
| `goods_kinds` | (kind, ref () -> goods): goods added to a kind a book's rule may name, or a kind added | book.kind_goods |
| `seed` | (name, ref (w, spec), after): a step of a world's making, after the named core step | world.seed_steps |
| `bot_policies` | modules registering livelihood policies (bots_livelihood.policy) when read | bots_livelihood |
"""
from __future__ import annotations

import ast
import importlib
import importlib.util
import pathlib
from dataclasses import dataclass, field

INSTALLED = ("cybertron2.engine.features.life", "cybertron2.engine.features.gear", "cybertron2.engine.features.farming", "cybertron2.engine.features.woods", "cybertron2.engine.features.wild")


@dataclass(frozen=True)
class Package:
    name: str
    rows: tuple = ()
    night: tuple = ()
    here: tuple = ()
    yields: tuple = ()
    place: dict = field(default_factory=dict)
    building: dict = field(default_factory=dict)
    signs: dict = field(default_factory=dict)
    day: dict = field(default_factory=dict)
    work: dict = field(default_factory=dict)
    renewal: tuple = ()
    monuments: tuple = ()
    when: tuple = ()
    faces: tuple = ()
    who: tuple = ()
    builds: tuple = ()
    sets: tuple = ()
    goods_kinds: tuple = ()
    seed: tuple = ()
    bot_policies: tuple = ()
    person: dict = field(default_factory=dict)
    goods: dict = field(default_factory=dict)
    parcel: dict = field(default_factory=dict)
    required: bool = False             # a feature every world needs: the unplug test does not switch it off (DA-23)


# The keyed records (QA-67): a slot whose entries are (key, {part: ref}), each part declared once here with the positional
# arguments the core calls it with and whether a record must have it. `packages()` checks the shape with no import; `check()`
# reads every part's source and checks it takes those arguments, still with no import.
RECORDS = {
    "renewal": {"rule": (3, True),                     # (params, res, context) -> S
                "context": (3, False),                 # (w, parcel id, season) -> fields for the rule's context
                "after": (6, False),                   # (w, parcel, parcel id, key, res, fields): after the rule's night
                "nightly": (None, False)},             # a value: False for a rule its package's own night runs (the woods')
    "monuments": {"site": (5, False),                  # (here, mind, a, parcel id, row) -> {materials, units, rec}: its site, checked
                  "upgrade": (6, False),               # (here, mind, a, party, building id, to) -> words or None: its own upgrade
                  "repair": (3, False),                # (here, building id, skill) -> words: its own mending
                  "sound": (2, False),                 # (here or World, building id) -> bool: sound by its own measure
                  "broke_signs": (2, False)},          # (here or World, building id) -> (rows, context fields): its own signs of a break
}

# The hooks (QA-67): a slot that is a mapping {point: ref, or a tuple of refs}, each point declared once here with the positional
# arguments the core calls it with, checked at load from the source. A core site reads `hook("work.lead")`: the point's callables
# from every package, in load order.
HOOKS = {
    "work": {"lead": 3,        # (here, technique row, act) -> leader or None: who leads one's work (a party's hunt)
             "check": 5,       # (here, tech, technique row, act, leader) -> act: a package's checks once the ways are known
             "meet": 2,        # (here, parcel id) -> words or None: what meets one at a site, ending the act (also at a heap)
             "extra": 1,       # (work): more that a technique's work gave, after its yield
             "notices": 4,     # (here, mind, tech, parcel id) -> words: what working a parcel showed of it
             "ready": 6,       # (here, tech, technique row, parcel id, parcel, draws) -> words, '' (ready) or None
             "tend": 3},       # (here, mind, act) -> words: what the tend act does with a package's placed things (set gear)
    "day": {"dawn": 1,           # (w): at dawn, after the arrivals, before the spec's signs
            "plans": 2,          # (w, plans): the day's plans read before the acts
            "act_cost": 4,       # (here, act, cost, units left) -> cost: a package's own cost of an act
            "after_acts": 1,     # (w) -> {person: [lines]}: settled after the day's acts
            "taught": 4,         # (w, teacher, learner, tech): what a package passes on with a lesson
            "bot_spare": 2},     # (day, plan): what a livelihood bot does with units left
    "signs": {"place": 2,              # (here, add): what a place shows someone there
              "parcel": 5,             # (here, parcel id, parcel, about, add): for each parcel here
              "parcel_context": 4,     # (here, parcel id, parcel, context): fields set on a parcel's sign context
              "facts": 2,              # (here, add): signs after the place's own facts
              "kill_reading": 1,       # (killer) -> (reading, expert's reading) or None: how a beast killed by it is read
              "practised": 1},         # (mind) -> set: readings a package gives one (a row's knows)
    "building": {"made": 1,             # (building as given) -> {field: value}: a package's own fields on a building made or raised
                 "line": 2,             # (here, building id) -> words: added to a building's line as anyone sees it
                 "fitting_rate": 3},    # (here, building id, fittings) -> factor: a rate on work at a building's fittings
    "goods": {"created": 5,     # (w, container, item, before, after): goods made in or taken up into a container (the owner's
                                # own records, lent to the hook inside its primitive)
              "destroyed": 5,   # (w, container, item, before, after): goods gone from a container
              "moved": 7,       # (w, source, destination, item, source before, destination before, qty): goods moved
              "wear": 4,        # (w, container, item, uses) -> True (broke), False, or None (not this package's good)
              "life": 2},       # (item, w) -> a tool's life in standard uses, or None (not this package's)
    "person": {"died": 2},      # (w, person): a feature's answer to a death, inside the die primitive after the remains are laid
    "parcel": {"claims": 3},    # (w, parcel id, carry): the claims on a parcel changed (made, ended, plots moved, seeded, inherited);
                                # carry: a holding that lost all its plots hands its standing crop on (seeding, inheritance)
    "place": {"stocks": 4,      # (cover, size, state, year) -> {key: stock}: stocks seeded on a parcel at a world's making, taking
                                # from the parcel's state what they read (the woods' trees, young growth and dead wood)
              "spate": 2,       # (w, parcel id) -> bool: water in spate or flood on a parcel tonight
              "rats": 2,        # (w, node) -> rats a km2 about a place
              "stocked": 2},    # (spec, stock key) -> bool: whether a parcel's stock is stocked at a world's making
}

# The registries (QA-67): entries the core joins or orders by their own key. Each is declared with whether its key is unique
# across the packages, where its reference stands in the entry, and what that reference must be: a function taking n arguments, a
# class whose instances take n, a name at the top of its module (a table, or a function of the table), or a module with the
# named functions and their arguments. A night part's or a seed step's anchor is checked where the core builds its order
# (night.parts, world.seed_steps), which holds the core's names.
REGISTRIES = {
    "rows": {"unique": False, "ref": 2, "is": "name"},                  # (table, how, ref, [late or ("after", row)])
    "night": {"unique": True, "ref": 1, "is": ("function", 1)},         # (name, ref (night), after)
    "here": {"unique": True, "ref": 1, "is": ("class", 2)},             # (namespace, class (here, world))
    "yields": {"unique": True, "ref": 1, "is": ("function", 1)},        # (kind, ref (work))
    "when": {"unique": True, "ref": 1, "is": ("function", 2)},          # (key, ref (here, value))
    "faces": {"unique": False, "ref": 1, "is": ("function", 1)},        # (verb, ref (argument maker))
    "who": {"unique": True, "ref": 1, "is": ("function", 1)},           # (name, ref (here))
    "goods_kinds": {"unique": True, "ref": 1, "is": ("function", 0)},   # (kind, ref ())
    "seed": {"unique": True, "ref": 1, "is": ("function", 2)},          # (name, ref (w, spec), after)
    "builds": {"unique": False, "ref": None, "is": ("module", {"reads": 1, "build": 5, "left": 3})},
    "sets": {"unique": False, "ref": None, "is": ("module", {"sets": 1, "set_gap": 3, "set_cost": 2})},
    "bot_policies": {"unique": False, "ref": None, "is": ("module", {})},
}

_LOADED: tuple | None = None
_REFS: dict = {}
_DEFS: dict = {}
_KEYED: dict = {}


def packages() -> tuple:
    """The installed packages' manifests, in load order."""
    global _LOADED
    if _LOADED is None:
        loaded = tuple(importlib.import_module(m + ".package").PACKAGE for m in INSTALLED)
        _check(loaded)
        _LOADED = loaded
    return _LOADED


def check() -> None:
    """The installed packages checked again (a test's)."""
    _check(packages())


def _check(loaded) -> None:
    """At load, with no import of a package's code: names once, a keyed slot's records in shape, a hook's points declared, and each
    part or point a function taking the arguments the core passes it, read from its source."""
    names = [p.name for p in loaded]
    if len(set(names)) != len(names):
        raise ValueError(f"two packages share a name: {names}")
    for name, parts in RECORDS.items():
        entries = [x for p in loaded for x in getattr(p, name)]
        _shape(name, parts, entries)
        for k, rec in entries:
            for part, path in rec.items():
                if parts[part][0] is None:                      # a value part: a flag, not a reference
                    if not isinstance(path, bool):
                        raise TypeError(f"slot {name!r}, {k!r}: {part} is a flag (True or False), not {path!r}")
                    continue
                why = _takes(path, parts[part][0])
                if why:
                    raise TypeError(f"slot {name!r}, {k!r}: {part}: {why}")
    for name, reg in REGISTRIES.items():
        entries = [x for p in loaded for x in getattr(p, name)]
        if reg["unique"]:
            keys = [x[0] for x in entries]
            if len(set(keys)) != len(keys):
                raise ValueError(f"slot {name!r}: a key given twice: {keys}")
        for x in entries:
            if name == "rows" and len(x) > 3 and x[3] != "late" and not (
                    isinstance(x[3], tuple) and len(x[3]) == 2 and x[3][0] == "after" and isinstance(x[3][1], str) and x[1] == "add"):
                raise TypeError(f"slot 'rows': {x[2]}: the fourth part is \"late\" or (\"after\", a row), on rows added: {x[3]!r}")
            why = _is(x if reg["ref"] is None else x[reg["ref"]], reg["is"])
            if why:
                raise TypeError(f"slot {name!r}: {why}")
    for p in loaded:
        for name, points in HOOKS.items():
            unknown = set(getattr(p, name)) - set(points)
            if unknown:
                raise ValueError(f"package {p.name!r}, hook {name!r}: unknown points {sorted(unknown)}")
            for point, x in getattr(p, name).items():
                for path in [x] if isinstance(x, str) else x:
                    why = _takes(path, points[point])
                    if why:
                        raise TypeError(f"hook {name}.{point}: {why}")


def _defs(mod: str) -> dict | None:
    """The names defined at the top of a module, from its source ({name: its ast node}), or None if there is no such module."""
    if mod not in _DEFS:
        spec = importlib.util.find_spec(mod)
        if spec is None or not spec.origin or not spec.origin.endswith(".py"):
            _DEFS[mod] = None
        else:
            out, lazy = {}, {}
            for x in ast.parse(pathlib.Path(spec.origin).read_text()).body:
                if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    out[x.name] = x
                elif isinstance(x, (ast.Assign, ast.AnnAssign)):
                    for t in (x.targets if isinstance(x, ast.Assign) else [x.target]):
                        if isinstance(t, ast.Name):
                            out[t.id] = x
                            if t.id == "LAZY" and isinstance(x.value, ast.Dict):
                                lazy = {k.value: v.value for k, v in zip(x.value.keys, x.value.values)
                                        if isinstance(k, ast.Constant) and isinstance(v, ast.Constant)}
            _DEFS[mod] = out
            pkg = mod.rsplit(".", 1)[0]
            for name, at in lazy.items():                               # an interface's names loaded on first use (`LAZY`):
                src, _, attr = at.partition(":")                        # each name's own definition, in the module that holds it
                node = (_defs(f"{pkg}.{src}") or {}).get(attr or name)
                if node is not None:
                    out[name] = node
    return _DEFS[mod]


def _arity(fn, n: int, skip: int = 0) -> str:
    """'' if a function's node takes `n` positional arguments (after `skip`: a method's self), else what it takes."""
    a = fn.args
    most = len(a.posonlyargs) + len(a.args) - skip
    least = most - len(a.defaults)
    if n < least or (n > most and a.vararg is None) or any(d is None for d in a.kw_defaults):
        return f"does not take {n} arguments (it takes {least} to {most if a.vararg is None else 'any'})"
    return ""


def _takes(path: str, n: int) -> str:
    """'' if the function a manifest names takes `n` positional arguments, else why not: read from its module's source, so no
    package code is imported to check it."""
    return _is(path, ("function", n))


def _is(path: str, what) -> str:
    """'' if a manifest's reference is what its slot declares (a function or class taking n, a name, a module with its functions),
    else why not; read from the source."""
    mod, _, attr = path.partition(":")
    defs = _defs(mod)
    if defs is None:
        return f"{path}: no module {mod!r}"
    if what == "name":
        return "" if attr in defs else f"{path} is not defined at the top of its module"
    kind, n = what
    if kind == "module":
        for fn, k in n.items():
            why = _is(f"{mod}:{fn}", ("function", k))
            if why:
                return why
        return ""
    node = defs.get(attr)
    if kind == "function":
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return f"{path} is not a function defined at the top of its module"
        why = _arity(node, n)
    else:
        if not isinstance(node, ast.ClassDef):
            return f"{path} is not a class defined at the top of its module"
        init = next((x for x in node.body if isinstance(x, ast.FunctionDef) and x.name == "__init__"), None)
        why = _arity(init, n, skip=1) if init is not None else ("" if n == 0 else f"has no __init__ taking {n} arguments")
    return f"{path} {why}" if why else ""


def _shape(name, parts, entries) -> None:
    """A keyed slot's entries: each (key, {part: ref}) with known parts, the required ones there, and no key twice."""
    keys = [k for k, _ in entries]
    if len(set(keys)) != len(keys):
        raise ValueError(f"slot {name!r}: a key given twice: {keys}")
    for k, rec in entries:
        unknown = set(rec) - set(parts)
        missing = {x for x, (_, req) in parts.items() if req} - set(rec)
        if unknown or missing:
            raise ValueError(f"slot {name!r}, {k!r}: unknown parts {sorted(unknown)}, missing {sorted(missing)}")


def ref(path: str):
    """The object a manifest names: 'module:attribute', or a whole 'module' for a slot of modules."""
    if path not in _REFS:
        mod, _, attr = path.partition(":")
        m = importlib.import_module(mod)
        _REFS[path] = getattr(m, attr) if attr else m
    return _REFS[path]


def slot(name: str) -> list:
    """Every installed package's entries in a slot, in load order."""
    if name not in Package.__dataclass_fields__ or name == "name":
        raise KeyError(f"no slot {name!r}")
    return [x for p in packages() for x in getattr(p, name)]


def calls(name: str) -> list:
    """A slot of references, resolved."""
    return [ref(x) for x in slot(name)]


def records(name: str) -> list:
    """A keyed slot's records, each reference resolved and each value part as given: [(key, {part: object})]."""
    return [(k, {part: (path if RECORDS[name][part][0] is None else ref(path)) for part, path in rec.items()})
            for k, rec in slot(name)]


def _paths(name: str, point: str) -> list:
    """A hook point's references from every package, in load order."""
    out = []
    for p in packages():
        x = getattr(p, name).get(point, ())
        out += [x] if isinstance(x, str) else list(x)
    return out


def hook(path: str) -> list:
    """A hook point ("work.lead"), resolved: its callables from every package, in load order."""
    name, _, point = path.partition(".")
    if point not in HOOKS.get(name, {}):
        raise KeyError(f"no hook point {path!r}")
    return [ref(x) for x in _paths(name, point)]


def keyed(name: str, key) -> dict:
    """One record of a keyed slot, its parts resolved; {} when no package gives that key (the core's own)."""
    if name not in _KEYED:
        _KEYED[name] = dict(records(name))
    return _KEYED[name].get(key) or {}
