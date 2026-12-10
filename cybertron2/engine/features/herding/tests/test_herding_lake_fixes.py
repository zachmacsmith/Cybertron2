"""The lake fixes' test of herding's own choice of herd (herding unnamed takes one's own household's herd). Moved from tests/test_cybertron2_lake_fixes.py (DA-25 item 5a): it reads herding's underscore rules."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.here import Here
from cybertron2.engine.world import World, load_spec


LAKE = load_spec("cybertron2/specs/water/lake.yaml")


def world():
    w = World(copy.deepcopy(LAKE))
    w.s["today"] = DY.blank_today()
    return w


# ---------------------------------------------------------------------- 3. herding one's own household's beasts
def test_herding_unnamed_takes_ones_own_households_herd():
    w = world()
    assert {w.s["herds"][h]["parcel"] for h in ("ward_cattle", "marsh_cattle")} == {"Meresby_5"}
    from cybertron2.engine.features.herding import husbandry as HU
    hid = HU._herd_on(Here(w, "Ralf"), "Meresby_5", {})
    assert hid == "marsh_cattle"
    assert HU._herd_on(Here(w, "Baldwin"), "Meresby_5", {}) == "ward_cattle"
    assert HU._herd_on(Here(w, "Ralf"), "Meresby_5", {"thing": "the Ward cows (H3)"}) == "ward_cattle"   # named: as named
