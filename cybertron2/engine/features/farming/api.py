"""Farming's public interface (DA-24, rule A): every name code outside engine/features/farming/ may use. Nothing outside the folder
imports any other module of it.

Two halves, so that reading a field costs no import of the engine:
- **the holdings' records** (`state`, a leaf: it knows only the store): who holds which plots of a field, each holding's record
  (its crop and soil), and the operations that change them. Imported here at the top.
- **farming's behaviour** (`farm`: crops, soil, works, the acts on a field, their words and readiness; the capacity model's
  rules): it imports the engine, so it is loaded the first time one of its names is read (`__getattr__`), and importing this
  module stays a leaf.
"""
from __future__ import annotations

from cybertron2.engine.features.farming.state import (  # noqa: F401  the interface: the holdings' records
    became_field, built_over, crop_now, field, holdings, p_reap, p_set_share, p_shares, plots_of, record, records,
)

FARM = ("LAND", "act", "against", "base", "beasts_note", "crop_base", "crop_words", "fail_chance", "fallow_gain", "fertility", "field_fertility",
        "frost_kills", "grazed_stubble", "ground_mult", "grow_days", "held_words", "main_crop", "main_rec", "manure_gain", "named",
        "names_of", "night", "normalise_crop", "possessive", "projected_ripe", "rate", "ready", "season_run", "seed_crops", "seed_field", "seed_soil",
        "soil_step", "soil_word", "standing", "started", "team_shortfall", "the_crop", "the_part", "view", "weed_gain")
"""Farming's behaviour, in farm.py."""


SIGNS = ("sign_view", "crop_context", "field_signs")   # farming's signs (signs.py: the rows and the crop's context)


def __getattr__(name):
    """Farming's behaviour, loaded on first use (a plain import, so the import graph sees it)."""
    if name in FARM:
        from cybertron2.engine.features.farming import farm
        return getattr(farm, name)
    if name in SIGNS:
        from cybertron2.engine.features.farming import signs
        return getattr(signs, name)
    raise AttributeError(f"farming has no public {name!r} (engine/features/farming/api.py)")
