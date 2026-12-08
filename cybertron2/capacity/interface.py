"""The capacity interface: everything the generator asks of capacity, and nothing else (DV-10; design 07 A4).

The generator (landgen) imports this module and no other part of capacity, nor engine/capacity.py
(tests/test_cybertron2_capacity_interface.py). What stands behind it today is a stand-in: the yearly flows the generator has always
sized and checked worlds by (engine/capacity.py: a field plot's grain less its seed, a wood unit's wild food and its firewood's
steady flow, a hearth's heat by the season's cold nights). The full model (D4-102, capacity/model.py) and the engine's needs
(engine/needs.py) are to be built behind this interface later; the generator's calls do not change when they are.

What a caller can ask:

    NEEDS                       the needs capacity reads: food, heat
    bearer(need)                the people sharing one bearer of a need: food a person (1), heat a hearth (PEOPLE_A_HEARTH)
    need_a_night(need, cold, physics=None)   a bearer's need a night; `cold` the night's share of cold (0 to 1); `physics` a
                                World's own (w.p), else the engine's
    need_over(need, colds, physics=None)     the same over nights, one share of cold a night
    year_colds(calendar)        each night of a year's share of cold, from a world's calendar (a spec's `calendar`, or a World)
    run_colds(world, days, nodes=None)   each night of a run's, where the people of `nodes` sleep
    land_a_year(kind, size=1, wood="managed wood")   {need: what a unit of land gives a year for good}: kind field or wood
    parcel_a_year(par)          {need: what a parcel of a world gives a year for good}
    keeps(world, node)          what a place's land keeps for good a year: {"a_year": {need: ...}, "people": {need: people kept},
                                "keeps": the fewer, "binds": the need that binds}

`level` (D4-102's bare, standing, worked, best, ceiling) is not yet a parameter: the stand-in reads one level, its own. Which level
the generator sizes and checks against is decided with the full model (design 05, open question 1).
"""
from __future__ import annotations

from cybertron2.engine import capacity as _C, forests as _FO
from cybertron2.engine.data import PHYSICS as _P

NEEDS = ("food", "heat")


def bearer(need: str) -> float:
    return {"food": 1.0, "heat": float(_C.PEOPLE_A_HEARTH)}[need]


def need_a_night(need: str, cold: float = 0.0, physics=None) -> float:
    p = physics or _P
    if need == "food":
        return float(p["ration"])
    if need == "heat":
        hp = p["heat"]
        return float(hp["cold"]) * float(cold) + float(hp["normal"]) * (1.0 - float(cold))
    raise KeyError(need)


def need_over(need: str, colds, physics=None) -> float:
    return sum(need_a_night(need, k, physics) for k in colds)


def year_colds(calendar) -> list:
    """A year's nights, the season's (winter's) cold and the rest not: from a World (its season length) or a spec's calendar."""
    sd = int(calendar.season_len) if hasattr(calendar, "season_len") else int((calendar or {}).get("season_days", 6))
    return [1.0] * sd + [0.0] * (3 * sd)


def run_colds(world, days: int, nodes=None) -> list:
    """A run's nights from the world's day: the share of the people of `nodes` (all, if None) whose night is cold (D4-111)."""
    from cybertron2.capacity import cal as CL
    return [CL.cold_share(world, d, nodes) for d in range(world.d, world.d + days)]


def land_a_year(kind: str, size: int = 1, wood: str = "managed wood") -> dict:
    """What a unit of land of a kind gives for good a year: a field its grain less its seed; a wood its wild food and its firewood's
    heat (the wood's kind as forests.seed lays it)."""
    if kind == "field":
        return {"food": float(size) * (_C.PLOT["grain"] - _C.PLOT["seed"]), "heat": 0.0}
    if kind == "wood":
        res = _FO.seed("forest" if wood != "scrub" else "scrub", size, {"wood": {"kind": wood}})
        return {"food": float(size) * _C.WILD, "heat": _C.wood_flow({"res": res}) * _C.FIREWOOD_HEAT}
    raise KeyError(kind)


def parcel_a_year(par: dict) -> dict:
    """What a world's parcel gives for good a year, by its cover and its woods as they stand."""
    food = 0.0
    if par["cover"] == "field":
        food = float(par["size"]) * (_C.PLOT["grain"] - _C.PLOT["seed"])
    elif par["cover"] in ("forest", "scrub"):
        food = float(par["size"]) * _C.WILD
    return {"food": food, "heat": _C.wood_flow(par) * _C.FIREWOOD_HEAT}


def keeps(world, node) -> dict:
    """What a place's land keeps for good a year, against the people living there."""
    c = _C.node(world, node)
    return {"a_year": {"food": c["food"], "heat": c["heat"]}, "people": {"food": c["food_people"], "heat": c["heat_people"]},
            "keeps": c["keeps"], "binds": c["binds"], "living": c["people"]}
