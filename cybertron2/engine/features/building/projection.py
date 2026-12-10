"""Building's projection for the tools (DA-25 item 4): a building's expected breaks over a run of nights and the repair one break
takes, from the night's own chance (night.break_chance) and its repair (buildings.repair_need). The capacity model's upkeep asks
this and no other piece of building's."""
from __future__ import annotations

from cybertron2.engine.features.building.buildings import repair_need
from cybertron2.engine.features.building.night import break_chance


def year_upkeep(p, b, colds) -> dict:
    """A building given as a record (built or not) under physics `p`: its expected breaks over the nights whose cold is in `colds`
    (each 1, 0, or the share of the people whose night is cold), and the repair one break takes ({materials, units})."""
    return {"breaks": sum(break_chance(p, b.get("structure"), c) for c in colds), "need": repair_need(b)}
