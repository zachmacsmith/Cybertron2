"""Building's public interface (DA-24, rule A): every name code outside engine/features/building/ may use. Nothing outside the
folder imports any other module of it.

Two halves, so that reading a building costs no import of the engine:
- **a building's record** (`state`, a leaf: it knows only the store): its shelter in levels and condition, the work on it, its
  words, its door and fire, and the load steps that make and seed it. Imported here at the top.
- **building's behaviour** (`buildings`: rooms, floor and ground in spaces, stores and what fits, costs, levels, lines and their
  reading; `acts`: building, writing, mending; `signs`: what a building shows): it imports the engine, so it is loaded the first time one of its names is read (`__getattr__`), and importing this
  module stays a leaf.
"""
from __future__ import annotations

from cybertron2.engine.features.building.state import (  # noqa: F401  the interface: a building's record
    COND_OF_LEVEL, LEVELS, LEVEL_OF_COND, at_level, broke, building, built, changed, check_spec,
    described, door, exists, fell_in, finer, finished, fire_died, fire_tonight, fitted, fitted_as, fitting_work, fittings, ids,
    kept, level, levelled, line_faded, line_gone, line_written, lit, lost_condition, mending, monument, name_of, node_of, parcel_of,
    rebuilt_in, refloored, repaired, rooms_now, seeded, store_of, structure_of, unfinished, went_off, works,
)
from cybertron2.engine.features.building.fitting_wear import (  # noqa: F401  a fitting's wear (a leaf: it reads only the rows)
    mend_fitting, wore, work_at, worked,
)

BUILDINGS = ("bedless", "cap_text", "entered", "floor", "full_note", "gaps", "ground_free",
             "ground_total", "install", "level_word", "levels_on", "places", "read", "room", "burnt", "room_cost",
             "room_words", "rooms", "seed_rooms", "set_level", "sound", "space", "space_cap", "spot_words", "stall_share",
             "storeys", "tier", "tier_cost", "tier_up", "upgrade_cost", "vaulted")   # buildings.py


ACTS = ("build", "build_cost", "build_reads", "erase", "works_words", "write", "write_units", "y_repair")   # acts.py: the build,
#                                                          write and erase verbs, their units, the repair yield, works in words

SIGNS = ("building_context", "building_signs", "raid_context")   # signs.py: what a building shows, its rows and context

WORDS = ("building_line", "ground_words", "tier_words")   # words.py: a building and a parcel's ground in the prompt's words

NIGHT = ("fires", "heat", "night", "shelter", "wear")   # night.py: a building's night (a camp falling in,
#                    breaks, wear in levels), its fires and their heat, a sleeper's shelter

PROJECTION = ("year_upkeep",)   # projection.py: a building's breaks over a run of nights and its repair, for the tools (DA-25 item 4)

SEED = ("made", "seed")   # seed.py: a building made from its record (seeding, a raise), the world file's buildings


def __getattr__(name):
    """Building's behaviour, loaded on first use (a plain import, so the import graph sees it)."""
    if name in BUILDINGS:
        from cybertron2.engine.features.building import buildings
        return getattr(buildings, name)
    if name in ACTS:
        from cybertron2.engine.features.building import acts
        return getattr(acts, name)
    if name in SIGNS:
        from cybertron2.engine.features.building import signs
        return getattr(signs, name)
    if name in WORDS:
        from cybertron2.engine.features.building import words
        return getattr(words, name)
    if name in NIGHT:
        from cybertron2.engine.features.building import night
        return getattr(night, name)
    if name in PROJECTION:
        from cybertron2.engine.features.building import projection
        return getattr(projection, name)
    if name in SEED:
        from cybertron2.engine.features.building import seed
        return getattr(seed, name)
    raise AttributeError(f"building has no public {name!r} (engine/features/building/api.py)")
