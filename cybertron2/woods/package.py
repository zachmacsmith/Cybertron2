"""The woods as a package (WA-19; QA-68): what it adds to the engine (engine/packages.py)."""
from __future__ import annotations

from cybertron2.engine.packages import Package

PACKAGE = Package(
    name="woods",
    place={"stocks": "cybertron2.woods.forests:stocks"},
    work={"extra": "cybertron2.woods.forests:extra", "ready": "cybertron2.woods.forests:ready"},
    rows=(("RESOURCES", "add", "cybertron2.woods.rows:RESOURCES", ("after", "game")),
          ("TECHNIQUES", "add", "cybertron2.woods.rows:FELLING", ("after", "hunt")),
          ("TECHNIQUES", "add", "cybertron2.woods.rows:CUTTING", ("after", "clear"))),
    renewal=tuple((rule, {"rule": f"cybertron2.woods.forests:{rule}", "nightly": False}) for rule in ("slow", "young", "dead")),
    night=(("woods", "cybertron2.woods.forests:night_part", "growth"),),
)
