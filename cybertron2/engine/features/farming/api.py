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
    PRIMITIVES, built_over, field, holdings, plots_of, record, records, trampled,
)

FARM = ("LAND", "act", "against", "base", "claim_plots", "field_from_clearing", "beasts_note", "crop_words", "fail_chance", "fallow_gain", "fertility", "field_fertility",
        "frost_kills", "grazed_stubble", "ground_mult", "grow_days", "held_words", "main_crop", "manure_gain", "named",
        "names_of", "night", "normalise_crop", "projected_ripe", "ready", "season_run", "seed_crops", "seed_record",
        "soil_step", "sowing_times", "soil_word", "standing", "started", "team_shortfall")
"""Farming's behaviour, in farm.py."""


PROJECTION = ("best_year", "crop_work", "tool_mult", "ripening", "first_sowing")   # a field's year under a level, for the capacity model (projection.py, DA-25 item 4)
SIGNS = ("sign_view", "crop_context", "field_signs")   # farming's signs (signs.py: the rows and the crop's context)


def __getattr__(name):
    """Farming's behaviour, loaded on first use (a plain import, so the import graph sees it)."""
    from cybertron2.engine.features.farming import farm, projection, signs
    for names, mod in ((FARM, farm), (SIGNS, signs), (PROJECTION, projection)):
        if name in names:
            return getattr(mod, name)
    raise AttributeError(f"farming has no public {name!r} (engine/features/farming/api.py)")
