"""The packages (W-112; proposals/feature_packages.md §4; target.md §15): a feature that is a package declares, in one manifest
(`PACKAGE` in its `package.py`), what it adds to the engine, slot by slot; the core reads the slots and names no package.

`INSTALLED` is the composition root: the packages, in load order. A manifest names its code by dotted path ("module:attribute"),
resolved when a slot is read, so loading the manifests imports no feature code and no import runs in a circle.

The slots, each built when a feature first needed it (target.md §15 item 6), and the core module that reads it:

| Slot | Holds | Read by |
|---|---|---|
| `rows` | (table, how, ref): rows or fields joined onto a shared table (`_joined`'s layers) | data.py |
| `place_signs` | (here, add) sources: what a place shows someone there | signs._aftermath |
| `parcel_signs` | (here, pid, parcel, about, add) sources, for each parcel here | signs._aftermath |
| `night` | (name, ref, after): a part of the night, run after the named core part | night.parts |
| `dawn` | refs (w): run at dawn, after the arrivals, before the spec's signs | day.dawn |
| `here` | (namespace, ref): a class (here, world) giving the package's reads at a place: `here.<namespace>` | here.Here |
| `yields` | (kind, ref): a technique's yield kind and its handler (work.Work) | verbs._technique |
| `work_meet` | refs (here, parcel) -> words or None: what meets one at a site before the work, ending the act | verbs._technique |
| `work_extra` | refs (work): more that a technique's work gave, after its yield | verbs._technique |
| `work_notices` | refs (here, mind, tech, parcel) -> words: what working a parcel showed of it | verbs._technique |
| `builds` | modules with reads(what), build(here, mind, a, party, what), left(here, what, a): parts a package builds | verbs._build |
| `sites` | (site, ref (here, mind, a, parcel, row) -> {materials, units, rec}): a monument's site, checked and costed | verbs._monument |
| `upgrades` | refs (here, mind, a, party, building, to) -> words or None: a package's own upgrade | verbs._upgrade |
| `repairs` | refs (here, building id, skill) -> words or None: a package's own mending | verbs._repair |
| `sets` | modules with sets(thing), set_gap(here, mind, a), set_cost(here, a): things a package sets | verbs._set, verbs.cost |
| `building_lines` | refs (here, building) -> words: added to a building's line as anyone sees it | prompt.building_line |
| `bot_policies` | modules registering livelihood policies (bots_livelihood.policy) when read | bots_livelihood |
| `bot_spare` | refs (day, plan): what a livelihood bot does with units left | bots_livelihood._common_b |
| `plans` | refs (w, plans): the day's plans read before the acts | day.acts |
| `act_cost` | refs (here, act, cost, units left) -> cost: a package's own cost of an act | day.acts |
| `after_acts` | refs (w) -> {person: [lines]}: settled after the day's acts | day.acts |
| `work_lead` | refs (here, technique row, act) -> leader or None: who leads one's work | verbs._technique |
| `work_check` | refs (here, tech, technique row, act, leader) -> act: a package's checks once the ways are known | verbs._technique |
"""
from __future__ import annotations

import importlib
from dataclasses import dataclass

INSTALLED = ("cybertron2.wild",)


@dataclass(frozen=True)
class Package:
    name: str
    rows: tuple = ()
    place_signs: tuple = ()
    parcel_signs: tuple = ()
    night: tuple = ()
    dawn: tuple = ()
    here: tuple = ()
    yields: tuple = ()
    work_meet: tuple = ()
    work_extra: tuple = ()
    work_notices: tuple = ()
    builds: tuple = ()
    sites: tuple = ()
    upgrades: tuple = ()
    repairs: tuple = ()
    sets: tuple = ()
    building_lines: tuple = ()
    bot_policies: tuple = ()
    bot_spare: tuple = ()
    plans: tuple = ()
    act_cost: tuple = ()
    after_acts: tuple = ()
    work_lead: tuple = ()
    work_check: tuple = ()


_LOADED: tuple | None = None
_REFS: dict = {}


def packages() -> tuple:
    """The installed packages' manifests, in load order."""
    global _LOADED
    if _LOADED is None:
        _LOADED = tuple(importlib.import_module(m + ".package").PACKAGE for m in INSTALLED)
        names = [p.name for p in _LOADED]
        if len(set(names)) != len(names):
            raise ValueError(f"two packages share a name: {names}")
    return _LOADED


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
