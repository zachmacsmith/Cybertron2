"""Life's public interface (DA-24 rule A): every name code outside engine/features/life/ may use. Nothing outside the folder
imports any other module of it.

Life's behaviour (life.py: a person's stage and age, pregnancy, birth, care, work by age, ageing and death, a household's rules
when one dies) imports the engine, so it is loaded the first time one of its names is read (`__getattr__`), and importing this
module stays a leaf."""
from __future__ import annotations

LIFE = ("MINOR", "age_line", "care_gifts", "carried_weight", "children_work", "dawn", "days_old", "death_told", "dial", "elder_from",
        "feeders", "grows_in", "in_gap", "infants_of", "lifespan", "night", "on", "ration_factor", "settle", "showing", "spans",
        "stage_of", "unit_penalty")
"""Life's behaviour, in life.py."""


def __getattr__(name):
    """Life's behaviour, loaded on first use (a plain import, so the import graph sees it)."""
    if name in LIFE:
        from cybertron2.engine.features.life import life
        return getattr(life, name)
    raise AttributeError(f"life has no public {name!r} (engine/features/life/api.py)")
