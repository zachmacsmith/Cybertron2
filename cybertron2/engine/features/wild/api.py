"""The wild's public interface (DA-24, rule A): every name code outside engine/features/wild/ may use, its manifest included.
Nothing outside the folder imports any other module of it.

Importing this module imports only the wild's leaves (its kinds' table), since the engine reads the wild's rows while its own data
tables are still loading; every other name is loaded from its module the first time it is read. `LAZY` maps each such public
name to "module" (the same name there) or "module:attribute", a literal table that the import measure (tools/arch_measure.py)
reads as this module's imports and the manifest's check (engine/packages.py) follows to the name's source.
"""
from __future__ import annotations

from cybertron2.engine.features.wild.kinds import (  # noqa: F401  the interface: the wild's kinds and their tables
    DISEASES, KINDS, NEAR_PEOPLE, RUNS, STORE_STOPS, TAKEN, WHEN,
)

LAZY = {
    # the layer: whether a world has the wild, its model and day, how far one ranges
    "on": "layer", "model": "layer", "eco_day": "layer", "within_range": "groups", "SNARE_NIGHT": "setgear",
    # the runs of fish
    "Net": "runs", "active": "runs", "runners_of": "runs", "run_window": "runs:_window",
    # a world's ecology read from its land, and the switches a world gives
    "features": "ecology", "kinds_off": "switches", "runs_off": "switches",
    # the wild's areas built from generated land, and the willow's table
    "build_areas": "areas:build", "WILLOW": "willow",
    # its projection for the tools (DA-25 item 4): the first day a run of fish opens
    "first_run": "projection",
    # the manifest's references (package.py), by the module that holds them
    # its acts, yields and work points
    "check": "acts", "den": "acts", "extra": "acts", "forage": "acts", "gap_here": "acts", "guard": "acts", "lead": "acts",
    "meet": "acts", "notices": "acts", "pest": "acts", "ready": "acts", "shut": "acts", "site": "acts", "take": "acts",
    "watch": "acts", "young": "acts",
    # a livelihood bot's spare units
    "spare": "bot",
    # its night and its fields on a building made
    "made": "mills", "night_part": "layer",
    # what a lesson passes on
    "teach_familiar": "methods",
    # parties of hunters
    "cost": "parties", "resolve": "parties", "settle": "parties",
    # set gear tended
    "tend_verb": "placed",
    # the shallows' and willows' renewal
    "shallows": "renewal", "shallows_context": "renewal", "willow": "renewal", "willow_after": "renewal",
    "willow_context": "renewal",
    # the river's carried goods and its dawn
    "carried": "river", "dawn_events": "river",
    # its rows joined onto the engine's tables
    "FITTINGS": "rows", "ITEMS": "rows", "TECHNIQUES": "rows", "covers": "rows", "fresh_food": "rows", "gap_face": "rows",
    "kinds": "rows", "methods": "rows", "monuments": "rows", "plants": "rows", "set_words": "rows", "weir_args": "rows",
    "wild_food": "rows",
    # its seed steps
    "shallows_and_willow": "seed", "wild": "seed",
    # what is sensed of it
    "broke": "signs", "eaten": "signs", "flow_is": "signs", "ice": "signs", "kill_reading": "signs", "loads": "signs",
    "mast": "signs", "practised": "signs", "presence": "signs", "rare": "signs", "rats": "signs", "river": "signs",
    "sick": "signs", "sites": "signs", "spate": "signs", "thaw": "signs", "traces": "signs", "wary": "signs", "when": "signs",
    # what a world stocks
    "res_on": "switches",
    # its reads at a place
    "View": "view",
    # the weir: its site, upgrade, repair and line
    "building_line": "weir", "mill_rate": "weir", "repair": "weir", "river_site": "weir", "sound": "weir", "upgrade": "weir",
}


def __getattr__(name):
    """A name of the wild loaded from its module on first use."""
    at = LAZY.get(name)
    if at is None:
        raise AttributeError(f"the wild has no public {name!r} (engine/features/wild/api.py)")
    mod, _, attr = at.partition(":")
    import importlib
    return getattr(importlib.import_module(f"{__package__}.{mod}"), attr or name)
