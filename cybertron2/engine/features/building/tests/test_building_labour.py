"""The labour tests of a worn mill grinding half until dressed and a leat silting with time, moved into building's folder: they read building's fittings_worked, is_worn and wear_factor, which no engine code outside building uses (DA-25 R5)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.data import FITTINGS
from cybertron2.engine.features.building import api as BL
from cybertron2.engine.here import Here
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.building import fitting_wear as _BUFITTING_WEAR   # its own module: not an interface name (DA-25 R5)


SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


ZERO = {"work_food": 0, "guard_food": 0, "over_units": 0, "fade_rate": 0, "step": 0, "wear": False}


def world(labour=None):
    s = copy.deepcopy(SPEC)
    if labour is not None:
        s["physics"] = {"labour": labour}
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def test_a_worn_mill_grinds_half_until_dressed():
    w = world()
    bid = "reed_house"
    b = w.s["buildings"][bid]
    b["fittings"]["millstones"] = 1
    life = FITTINGS["millstones"]["wear"]["life"]
    assert _BUFITTING_WEAR.fittings_worked(["water wheel"]) == ["water wheel", "millstones"]            # the river turns the same stones
    b["worn"] = {"millstones": {"used": life, "since": 0}}
    assert _BUFITTING_WEAR.is_worn(w.p, b, "millstones", w.d, w.year_days())
    assert _BUFITTING_WEAR.wear_factor(w.p, b, ["millstones"], w.d, w.year_days()) == 0.5
    assert not _BUFITTING_WEAR.is_worn(world(ZERO).p, b, "millstones", w.d, w.year_days())   # off: no wear
    here = Here(w, "Edric")
    BL.mend_fitting(here, bid, "millstones")
    assert not _BUFITTING_WEAR.is_worn(w.p, w.s["buildings"][bid], "millstones", w.d, w.year_days())


def test_a_leat_silts_with_time():
    w = world()
    b = {"built_day": 0}
    year = w.year_days()
    days = FITTINGS["water wheel"]["wear"]["years"] * year
    assert not _BUFITTING_WEAR.is_worn(w.p, b, "water wheel", int(days) - 1, year)
    assert _BUFITTING_WEAR.is_worn(w.p, b, "water wheel", int(days) + 1, year)
