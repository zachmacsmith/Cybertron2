"""The lake fixes' test of the roads' own fight trace (a fight on the road leaves a trace). Moved from tests/test_cybertron2_lake_fixes.py (DA-25 item 5a): it reads the roads' underscore rules."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.roads import signs as _ROSIGNS   # its own module: not an interface name (DA-25 R5)


LAKE = load_spec("cybertron2/specs/water/lake.yaml")


def world():
    w = World(copy.deepcopy(LAKE))
    w.s["today"] = DY.blank_today()
    return w


def test_a_fight_on_the_road_leaves_a_trace_that_day_and_the_next():
    from cybertron2.engine.features.roads import roads as RD
    w = world()
    rid = next(iter(w.s["roads"]))
    RD._fight_trace(w, {"road": rid, "pos": 1}, "Ralf", "Baldwin")
    tr = [x for x in w.s["traces"] if x["kind"] == "fight"]
    assert tr and set(tr[0]["by"]) == {"Ralf", "Baldwin"}
    from cybertron2.engine.features.roads import api as RDA                # the road's rows (roads' signs)
    x = _ROSIGNS.trace_context(w, tr[0])
    got = [r["text"](x) for r in _ROSIGNS.TRACE if r["when"](x)]
    assert any("trampled and scuffed, dark spots of blood" in g for g in got)
    assert any("two people fought here" in g for g in got)
