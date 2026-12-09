"""Life as a feature (DA-23; the core events design, LA-13): what it adds to the engine (engine/packages.py). Every world needs it."""
from __future__ import annotations

from cybertron2.engine.packages import Package

PACKAGE = Package(
    name="life",
    required=True,
    person={"died": "cybertron2.engine.features.life.life:died"},
)
