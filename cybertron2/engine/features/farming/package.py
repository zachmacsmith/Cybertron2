"""Farming as a feature (DA-23; the core events design, LA-13): what it adds to the engine (engine/packages.py). A world may
switch farming off (its pack), but the core still imports its records' owner (the reap and shares primitives, a field's crops
seeded), so it is not unplugged: its manifest says so."""
from __future__ import annotations

from cybertron2.engine.packages import Package

PACKAGE = Package(
    name="farming",
    required=True,
    parcel={"claims": "cybertron2.engine.features.farming.state:sync"},
)
