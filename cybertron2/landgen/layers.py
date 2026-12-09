"""The built world in layers, one a stage (DV-7, DV-10; design 07 A4b): each stage's output as data, so a build may start at any
stage from the layers before it, and a layer may be edited and the stages after it run again.

    land          the land: every field of physical.Land and its Grid (arrays and their facts), as make_land left it
    places        the sites and their land as parcels, roads, the other nodes, names; the people planned (their count and who
                  works); the land's fields the stage changed (laying out fields and woods changes cover, eco, band)
    holdings      the world as assembled: each household's living and the capital following from it (ground held, buildings,
                  herds, stores), the wild layer's land summary, the checks (a refused world stops here; DV-13)
    people        the world's top-level parts the people stage set (agents, tree, history, ...)
    work          the parts the work stage set: each person's knowledge of work, the keepers and the gear (DV-13), the holdings as
                  the run gate's rounds left them
    minds         the parts the minds stage set: what each person knows of the world (DV-14: the founders' seeded lines, the
                  hidden ways and wild places known), the run gate's verdict on the whole, and the economy

A stage reads only the layers before it: a build started at a stage is given those layers and nothing else, and the world it makes
is the world a whole build makes (tests/test_cybertron2_layers.py). From `holdings` on, a layer holds the world's top-level parts the
stage changed (`set`) or removed (`removed`); the world is those layers applied in order. Each layer also holds the report as the
stage left it.

A layer is JSON (a key that is not text is refused: JSON would bring it back changed) and, where it holds arrays, an .npz beside it (written by world_format into a built world's `stages/`). Arrays of
text (cover, eco, system) are written as text and read back as the object arrays the generator works on.
"""
from __future__ import annotations

import copy
import dataclasses
import json

import numpy as np

STAGES = ("land", "places", "holdings", "people", "work", "minds")


def _plain(x):
    """JSON's form of a value: tuples as lists, numpy values as Python's; keys and their order kept."""
    if isinstance(x, dict):
        return {(k.item() if isinstance(k, np.generic) else k): _plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    return x


def _keys_are_text(x, where="") -> None:
    """A JSON object's keys are text: a part whose keys are not would come back changed, so it is refused by name."""
    if isinstance(x, dict):
        for k, v in x.items():
            if not isinstance(k, str):
                raise TypeError(f"layer part {where or '.'} has a key that is not text: {k!r}")
            _keys_are_text(v, f"{where}.{k}")
    elif isinstance(x, (list, tuple)):
        for i, v in enumerate(x):
            _keys_are_text(v, f"{where}[{i}]")


def _same(a, b) -> bool:
    from cybertron2.world_format import sha
    return sha(a) == sha(b)


# ---------------------------------------------------------------------------------------------------------------- the land
def _fields(obj, skip=()) -> tuple[dict, dict]:
    """An object's attributes as (arrays, facts): an array is an array; a dict of arrays is arrays named `attr/key`; anything else
    is a fact (JSON)."""
    arrays, facts = {}, {}
    for k, v in vars(obj).items():
        if k in skip:
            continue
        if isinstance(v, np.ndarray):
            arrays[k] = v
        elif isinstance(v, dict) and v and all(isinstance(x, np.ndarray) for x in v.values()):
            for kk, x in v.items():
                arrays[f"{k}/{kk}"] = x
        else:
            facts[k] = _plain(v)
    return arrays, facts


def _store(arrays: dict) -> tuple[dict, dict]:
    """Arrays as an .npz holds them (no pickles): object arrays of text as text; (arrays, the dtype each had)."""
    out, kinds = {}, {}
    for k, a in arrays.items():
        kinds[k] = a.dtype.str if a.dtype != object else "object"
        out[k] = a.astype(str) if a.dtype == object else a
    return out, kinds


def _restore(arrays: dict, kinds: dict) -> dict:
    out = {}
    for k, a in arrays.items():
        a = np.asarray(a)
        out[k] = a.astype(object) if kinds.get(k) == "object" else a
    return out


def _attach(obj, arrays: dict, facts: dict) -> None:
    groups = {}
    for k, a in arrays.items():
        if "/" in k:
            top, sub = k.split("/", 1)
            groups.setdefault(top, {})[sub] = a
        else:
            setattr(obj, k, a)
    for top, d in groups.items():
        setattr(obj, top, d)
    for k, v in facts.items():
        setattr(obj, k, v)


def land_layer(reg) -> dict:
    """The land layer: physical.Land and its Grid, whole."""
    L = reg.L
    arrays, facts = _fields(L, skip=("g",))
    garr, gfacts = _fields(L.g)
    arrays.update({f"g.{k}": v for k, v in garr.items()})
    stored, kinds = _store({k: v.copy() for k, v in arrays.items()})
    if "anchors" in facts:
        facts["anchors"] = {k: list(v) for k, v in facts["anchors"].items()}
    return {"stage": "land", "facts": facts, "grid": gfacts, "kinds": kinds, "arrays": stored}


def read_land(layer: dict):
    """The Region a land layer holds."""
    from cybertron2.landgen import field as F, physical as P
    from cybertron2.landgen.write import Region
    arrays = _restore(layer["arrays"], layer["kinds"])
    g = F.Grid.__new__(F.Grid)
    _attach(g, {k[2:]: v for k, v in arrays.items() if k.startswith("g.")}, dict(layer["grid"]))
    L = P.Land.__new__(P.Land)
    L.g = g
    facts = copy.deepcopy(layer["facts"])
    if "anchors" in facts:
        facts["anchors"] = {k: tuple(v) for k, v in facts["anchors"].items()}
    _attach(L, {k: v for k, v in arrays.items() if not k.startswith("g.")}, facts)
    return Region(g, L)


# ---------------------------------------------------------------------------------------------------------------- the places
def _settlement(d: dict):
    from cybertron2.landgen import settle as ST
    d = dict(d)
    d["site"] = tuple(d["site"])
    d["parcels"] = [ST.Parcel(**{**p, "cells": [tuple(c) for c in p["cells"]]}) for p in d.get("parcels") or []]
    return ST.Settlement(**d)


def places_layer(land: dict, reg, pl, nodes: dict, report: dict) -> dict:
    """The places layer: the settlements and the other nodes with their parcels, the roads and the picture's road cells, the people
    planned (each household's size and its working; their past is built when the people are written), the nodes in the world's
    format; and the land's fields this stage changed."""
    arrays, facts = _fields(reg.L, skip=("g",))
    stored, kinds = _store(arrays)
    changed = {k: a for k, a in stored.items() if k not in land["arrays"] or land["arrays"][k].dtype != a.dtype
               or land["arrays"][k].shape != a.shape or not np.array_equal(land["arrays"][k], a)}
    if "anchors" in facts:
        facts["anchors"] = {k: list(v) for k, v in facts["anchors"].items()}
    fchanged = {k: v for k, v in facts.items() if k not in land["facts"] or not _same(land["facts"][k], v)}
    carry = {"settlements": [_plain(dataclasses.asdict(s)) for s in pl.settlements],
             "extra": [_plain(dataclasses.asdict(s)) for s in pl.extra],
             "roads": _plain(pl.roads), "pic": _plain(pl.pic), "tree": _plain(pl.tree), "nodes": _plain(nodes)}
    return {"stage": "places", "land_changed": {"facts": fchanged, "kinds": {k: kinds[k] for k in changed}, "arrays": changed},
            "carry": carry, "report": _report(report)}


def read_places(layer: dict, reg):
    """The Places and the nodes a places layer holds; the land's changed fields set on `reg`."""
    from cybertron2.landgen.write import Places
    ch = layer["land_changed"]
    facts = copy.deepcopy(ch["facts"])
    if "anchors" in facts:
        facts["anchors"] = {k: tuple(v) for k, v in facts["anchors"].items()}
    _attach(reg.L, _restore(ch["arrays"], ch["kinds"]), facts)
    c = copy.deepcopy(layer["carry"])
    settlements = [_settlement(d) for d in c["settlements"]]
    extra = [_settlement(d) for d in c["extra"]]
    villages = [s for s in settlements if s.kind != "vacant"]
    pic = {**c["pic"], "road_cells": [tuple(x) for x in c["pic"].get("road_cells") or []]}
    return Places(settlements, extra, c["roads"], pic, settlements + extra, villages, None, c["tree"]), c["nodes"]


# ---------------------------------------------------------------------------------------------------------------- the world
def world_layer(stage: str, before: dict, world: dict, report: dict, **more) -> dict:
    """A layer from `holdings` on: the world's top-level parts the stage set or removed, against the world before it."""
    world = _plain(world)
    return {"stage": stage, "set": {k: copy.deepcopy(v) for k, v in world.items() if k not in before or not _same(before[k], v)},
            "removed": [k for k in before if k not in world], "report": _report(report), **more}


def apply(world: dict, layer: dict) -> dict:
    out = {k: v for k, v in world.items() if k not in layer.get("removed", [])}
    out.update(copy.deepcopy(layer["set"]))
    return out


def _report(report: dict) -> dict:
    """The report as a stage left it: its own parts, without the generator's working objects (the land, the picture's inputs)."""
    return json.loads(json.dumps(_plain({k: v for k, v in report.items() if not str(k).startswith("_") or k == "_creation"}), default=str))


# ---------------------------------------------------------------------------------------------------------------- files
def dump(doc: dict) -> str:
    """A layer's document as JSON; a key that is not text is refused by name."""
    doc = _plain(doc)
    _keys_are_text(doc)
    return json.dumps(doc, ensure_ascii=False, separators=(",", ":"))


def load(text: str) -> dict:
    return json.loads(text)


def to_files(layer: dict) -> tuple[dict, dict]:
    """(the document, the arrays) a layer is written as."""
    if layer["stage"] == "land":
        return {k: v for k, v in layer.items() if k != "arrays"}, dict(layer["arrays"])
    if layer["stage"] == "places":
        ch = layer["land_changed"]
        return {**layer, "land_changed": {k: v for k, v in ch.items() if k != "arrays"}}, dict(ch["arrays"])
    return layer, {}


def from_files(doc: dict, arrays: dict) -> dict:
    if doc["stage"] == "land":
        return {**doc, "arrays": arrays}
    if doc["stage"] == "places":
        return {**doc, "land_changed": {**doc["land_changed"], "arrays": arrays}}
    return doc
