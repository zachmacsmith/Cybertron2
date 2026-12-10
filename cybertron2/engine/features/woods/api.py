"""The woods' public interface (DA-24 rule A): everything outside engine/features/woods/ imports this module only. The core reaches
the woods through its package's slots (package.py); the tools (landgen's settling, capacity's fuel) take its seeding and its
stand's year (the projection) from here."""
from __future__ import annotations

from cybertron2.engine.features.woods.forests import (  # noqa: F401  the interface
    seed,          # a parcel's stocks from its world file
    year_take,     # the stand's year at its best steady take, for the capacity model (DA-25 item 4)
)
