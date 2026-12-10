"""Herding's public interface (DA-24, rule A): every name code outside engine/features/herding/ may use. Nothing outside the folder
imports any other module of it.

Two halves, so that reading a herd costs no import of the engine:
- **the herds' records** (`state`, a leaf: it knows only the store): the herd's words and counts, and the operations that change a
  herd, each a thing that happens to it in the world (DA-20). Imported here at the top.
- **herding's behaviour** (`herds`: fences, wandering, splitting, herds on the roads, pack oxen; `husbandry`: the acts on a herd
  and the herds' feeding): it imports the engine, so it is
  loaded the first time one of its names is read (`__getattr__`), and importing this module stays a leaf.
- **its projection** (`projection`, a leaf, DA-25 item 4): the beasts the herds hold, as the tools count them (`beasts`).
"""
from __future__ import annotations

from cybertron2.engine.features.herding.state import (  # noqa: F401  the interface: the herds' records
    ROLE_WORD, head, lose, seed, sicken, watch,
    grazing_at, names_at, out_at, place, prey, watched, PRIMITIVES,
)
from cybertron2.engine.features.herding.rows import DRIVE_VERB, drive_shapes  # noqa: F401  herding's act rows (data)
from cybertron2.engine.features.herding.projection import beasts  # noqa: F401  its projection for the tools (DA-25 item 4), a leaf

HERDS = ("capacity", "night", "stray", "arrive_with", "lead_ox", "pack_ox_for", "pack_oxen", "leading", "remember_at_start", "notice_own")                       # herding's behaviour, in herds.py
SIGNS = ("herd_signs", "driven_signs")   # herding's signs, in signs.py (the rows and their contexts)
ROAD = ("register_fuse", "road_morning", "on_the_road")   # herds on the road (road.py)
PLACE = ("herds_here", "herd_names", "herds_on", "herd_parcel", "herd_home", "herd_lines", "herd_meant", "herd_tag", "tagged_here",
         "pack_ox", "capacity_here")   # the herds where one is, asked with the place view (place.py, DA-25 item 2a)
HUSBANDRY = ("YIELDS", "working", "drive", "feed", "own_or_free", "not_ready")   # the acts on a herd, feeding (husbandry.py)


def __getattr__(name):
    """Herding's behaviour, loaded on first use (a plain import, so the import graph sees it)."""
    if name in HERDS:
        from cybertron2.engine.features.herding import herds
        return getattr(herds, name)
    if name in SIGNS:
        from cybertron2.engine.features.herding import signs
        return getattr(signs, name)
    if name in HUSBANDRY:
        from cybertron2.engine.features.herding import husbandry
        return getattr(husbandry, name)
    if name in PLACE:
        from cybertron2.engine.features.herding import place
        return getattr(place, name)
    if name in ROAD:
        from cybertron2.engine.features.herding import road
        return getattr(road, name)
    raise AttributeError(f"herding has no public {name!r} (engine/features/herding/api.py)")
