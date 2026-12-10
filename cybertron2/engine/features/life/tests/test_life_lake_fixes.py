"""The lake fixes' test of life's own death at night (a death told to the household). Moved from tests/test_cybertron2_lake_fixes.py (DA-25 item 5a): it reads life's underscore rules."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.features.life import life as LF
from cybertron2.engine.world import World, load_spec
from cybertron2.engine import perceive as PC
from cybertron2.engine.owners import body as BO


LAKE = load_spec("cybertron2/specs/water/lake.yaml")


def world():
    w = World(copy.deepcopy(LAKE))
    w.s["today"] = DY.blank_today()
    return w


def house(w, hh):
    """The household's dwelling (claims, not a field: D4-36)."""
    return next(b for b in w.homes(w.members(hh)[0]) if (w.s["buildings"][b].get("fittings") or {}).get("beds"))


# ---------------------------------------------------------------------- 1. a death told to the household and the housemates
def test_a_death_in_the_night_is_told_to_the_whole_household_and_who_slept_there():
    w = world()
    dead, others = "Ralf", [n for n in w.members("Marsh") if n != "Ralf"]
    guest = "Baldwin"                                                           # a Ward who slept at Marsh House that night
    where = {n: house(w, w.household_of(n)) for n in w.living()}
    where[guest] = house(w, "Marsh")
    told = LF.death_told(w, dead, where)
    assert set(others) <= set(told["concerns"]) and guest in told["concerns"] and dead not in told["concerns"]
    assert told["about"] == [f"building:{house(w, 'Marsh')}"]
    w.s["people"][dead]["born"] = -400                                          # far into old age: dies tonight
    BO.grew(w, w.place_of(("person", dead)), dead, "elder")
    out = {"old_age": []}
    LF._old_age(w, out, where)
    assert dead in out["old_age"]
    e = next(e for e in w.s["events"] if e["kind"] == "death" and e["target"] == dead)
    assert set(others) <= set(e["concerns"]) and "family" in e["tags"]
    f = {"about": list(e["about"]) + [f"person:{dead}"], "actor": None}
    assert all(PC.happened_to(w, n, f) for n in others)                       # in their own house: read in full
