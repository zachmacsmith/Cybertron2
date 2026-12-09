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
    "on": "layer", "model": "layer", "eco_day": "layer", "within_range": "layer", "SNARE_NIGHT": "layer",
    # the runs of fish
    "Net": "runs", "active": "runs", "runners_of": "runs", "run_window": "runs:_window",
    # a world's ecology read from its land, and the switches a world gives
    "features": "ecology", "kinds_off": "switches", "runs_off": "switches",
    # the wild's areas built from generated land, and the willow's table
    "build_areas": "areas:build", "WILLOW": "willow",
}


def __getattr__(name):
    """A name of the wild loaded from its module on first use."""
    at = LAZY.get(name)
    if at is None:
        raise AttributeError(f"the wild has no public {name!r} (engine/features/wild/api.py)")
    mod, _, attr = at.partition(":")
    import importlib
    return getattr(importlib.import_module(f"{__package__}.{mod}"), attr or name)
