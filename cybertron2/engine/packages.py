"""The packages (W-112; proposals/feature_packages.md §4; target.md §15): a feature that is a package declares, in one manifest
(`PACKAGE` in its `package.py`), what it adds to the engine, slot by slot; the core reads the slots and names no package.

`INSTALLED` is the composition root: the packages, in load order. A manifest names its code by dotted path ("module:attribute"),
resolved when a slot is read, so loading the manifests imports no feature code and no import runs in a circle.

The slots, each built when a feature first needed it (target.md §15 item 6), and the core module that reads it:

| Slot | Holds | Read by |
|---|---|---|
| `rows` | (table, how, ref): rows or fields joined onto a shared table (`_joined`'s layers) | data.py |
| `night` | (name, ref, after): a part of the night, run after the named core part | night.parts |
| `here` | (namespace, ref): a class (here, world) giving the package's reads at a place: `here.<namespace>` | here.Here |
| `work` | {point: ref or refs}: a package's parts of a technique's work, each point's arguments declared (`HOOKS`) | verbs._technique, verbs (take), verbs._tend, knowledge.ready |
| `day` | {point: ref or refs}: a package's parts of the day: at dawn, the plans, an act's cost, after the acts, a lesson, a bot's units left |
| `signs` | {point: ref or refs}: what a package adds to the signs: at a place, on a parcel, a parcel's context, after the facts, how a kill is read, the readings one has |
| `building` | {point: ref or refs}: a package's parts of buildings: a building's line as seen, a rate at its fittings |
| `place` | {point: ref or refs}: what a package says of a place's state: water in spate, rats about, a stock stocked at a world's making |
| `yields` | (kind, ref): a technique's yield kind and its handler (work.Work) | verbs._technique |
| `renewal` | (name, {rule, context?, after?}): a nightly renewal rule, one record (`RECORDS`) | renewal |
| `monuments` | (monument, {site?, upgrade?, repair?, sound?, broke_signs?}): a monument kind's own parts, one record (`RECORDS`) | verbs, knowledge, signs (`keyed`) |
| `when` | (key, ref (here, value) -> bool): a condition a sign row's `when` may name | perceive |
| `faces` | (verb, ref (argument maker) -> [faces]): faces a package adds to a core act | verbs.VERB |
| `who` | (name, ref (here) -> bool): a condition a shape may name | iface.allowed |
| `builds` | modules with reads(what), build(here, mind, a, party, what), left(here, what, a): parts a package builds | verbs._build |
| `sets` | modules with sets(thing), set_gap(here, mind, a), set_cost(here, a): things a package sets | verbs._set, verbs.cost |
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

INSTALLED = ("cybertron2.wild",)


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


# The keyed records (QA-67): a slot whose entries are (key, {part: ref}), each part declared once here with the positional
# arguments the core calls it with and whether a record must have it. `packages()` checks the shape with no import; `check()`
# reads every part's source and checks it takes those arguments, still with no import.
RECORDS = {
    "renewal": {"rule": (3, True),                     # (params, res, context) -> S
                "context": (3, False),                 # (w, parcel id, season) -> fields for the rule's context
                "after": (6, False)},                  # (w, parcel, parcel id, key, res, fields): after the rule's night
    "monuments": {"site": (5, False),                  # (here, mind, a, parcel id, row) -> {materials, units, rec}: its site, checked
                  "upgrade": (6, False),               # (here, mind, a, party, building, to) -> words or None: its own upgrade
                  "repair": (3, False),                # (here, building id, skill) -> words: its own mending
                  "sound": (1, False),                 # (building) -> bool: sound by its own measure
                  "broke_signs": (1, False)},          # (building) -> (rows, context fields): its own signs of a break
}

# The hooks (QA-67): a slot that is a mapping {point: ref, or a tuple of refs}, each point declared once here with the positional
# arguments the core calls it with, checked at load from the source. A core site reads `hook("work.lead")`: the point's callables from every package, in load order.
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
    "building": {"line": 2,             # (here, building) -> words: added to a building's line as anyone sees it
                 "fitting_rate": 3},    # (here, building, fittings) -> factor: a rate on work at a building's fittings
    "place": {"spate": 2,       # (w, parcel id) -> bool: water in spate or flood on a parcel tonight
              "rats": 2,        # (w, node) -> rats a km2 about a place
              "stocked": 2},    # (spec, stock key) -> bool: whether a parcel's stock is stocked at a world's making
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
                why = _takes(path, parts[part][0])
                if why:
                    raise TypeError(f"slot {name!r}, {k!r}: {part}: {why}")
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


def _takes(path: str, n: int) -> str:
    """'' if the function a manifest names takes `n` positional arguments, else why not: read from its module's source, so no
    package code is imported to check it."""
    mod, _, attr = path.partition(":")
    if mod not in _DEFS:
        spec = importlib.util.find_spec(mod)
        if spec is None or not spec.origin or not spec.origin.endswith(".py"):
            return f"{path}: no module {mod!r}"
        _DEFS[mod] = {x.name: x for x in ast.parse(pathlib.Path(spec.origin).read_text()).body
                      if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))}
    fn = _DEFS[mod].get(attr)
    if fn is None:
        return f"{path} is not a function defined at the top of its module"
    a = fn.args
    most = len(a.posonlyargs) + len(a.args)
    least = most - len(a.defaults)
    if n < least or (n > most and a.vararg is None) or any(d is None for d in a.kw_defaults):
        return f"{path} does not take {n} arguments (it takes {least} to {most if a.vararg is None else 'any'})"
    return ""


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
    """A keyed slot's records, each part resolved: [(key, {part: object})]."""
    return [(k, {part: ref(path) for part, path in rec.items()}) for k, rec in slot(name)]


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
