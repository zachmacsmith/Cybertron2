"""Herding's public interface (DA-24, rule A): every name code outside engine/features/herding/ may use. Nothing outside the folder
imports any other module of it.

Two halves, so that reading a herd costs no import of the engine:
- **the herds' records** (`state`, a leaf: it knows only the store): the herd's words and counts, and the operations that change a
  herd, each a thing that happens to it in the world (DA-20). Imported here at the top.
- **herding's behaviour** (`herds`: fences, wandering, splitting, herds on the roads, pack oxen; `husbandry`: the acts on a herd
  and the herds' feeding): it imports the engine, so it is
  loaded the first time one of its names is read (`__getattr__`), and importing this module stays a leaf.
"""
from __future__ import annotations

from cybertron2.engine.features.herding.state import (  # noqa: F401  the interface: the herds' records
    ROLE_OF, ROLE_WORD, ROLES,
    apart, ate, calve, driven, gestate, head, herd_words, hunger, lactate, lose, merge, milk, move, p_new_herd, p_split_herd,
    part, recount, seed, settle, sicken, strayed, tend, unled, watch,
    at, by_tag, counted_at, exists, find, grazing_at, held_by, held_on, home_at, name_of, names_at, on_parcel, pack_with, parcel_of,
    tag_of,
)
from cybertron2.engine.features.herding.rows import DRIVE_VERB, drive_shapes  # noqa: F401  herding's act rows (data)

HERDS = ("night", "split", "follow", "accompany", "arrive_with", "drive_stretch", "on_stretch", "lead_ox", "led_by", "pack_ox_for",
         "pack_oxen", "feed_pack", "remember", "leading")     # herding's behaviour, in herds.py
SIGNS = ("herd_signs", "driven_signs")   # herding's signs, in signs.py (the rows and their contexts)
ROAD = ("road_finds", "road_splits", "searching_for", "herd_chance", "whose_herd", "register_fuse")   # herds met on the road and their calls, in road.py
HUSBANDRY = ("KINDS", "act", "drive", "feed", "own_or_free", "herd_capacity", "not_ready", "unready")   # the acts on a herd and the herds' feeding, in husbandry.py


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
    if name in ROAD:
        from cybertron2.engine.features.herding import road
        return getattr(road, name)
    raise AttributeError(f"herding has no public {name!r} (engine/features/herding/api.py)")
