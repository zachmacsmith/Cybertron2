"""Tests from tests/test_cybertron2_package_f.py that reach inside woods (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.capacity import keeps as CP
from cybertron2.engine.features.woods import forests as FO
from cybertron2.engine.features.herding import state as HOS
from cybertron2.engine.world import World, load_spec


SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(**parcels):
    s = copy.deepcopy(SPEC)
    for pid, x in parcels.items():
        node = next(n for n, v in s["nodes"].items() if pid in v["parcels"])
        s["nodes"][node]["parcels"][pid].update(x)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def days(w, n):
    for _ in range(n):
        FO.night(w)
        w.s["day"] += 1


COPSE = {"cover": "forest", "size": 1, "state": {"wood": {"kind": "copse"}}}


def test_a_copse_left_alone_keeps_its_trees_and_sheds_firewood_felled_it_turns_to_scrub():
    w = world(alder_copse=COPSE)
    res = w.s["parcels"]["alder_copse"]["res"]
    assert res["wood"]["S"] == 2880 and res["young"]["K"] == 240 and res["dead"]["S"] == 300   # x 9.6 and x 6 (D2-288, W-97)
    assert abs(CP.wood_flow(w.s["parcels"]["alder_copse"]) - 108) < 3                 # about 108 bundles a year (18 of the old 60 kg)
    days(w, 24)
    assert res["wood"]["S"] >= 2870
    w2 = world(alder_copse=COPSE)
    p2 = w2.s["parcels"]["alder_copse"]
    p2["res"]["wood"]["S"] = 864                                                       # felled to 30%
    days(w2, 1)
    assert p2["cover"] == "scrub" and CP.wood_flow(p2) < CP.wood_flow(w.s["parcels"]["alder_copse"]) - 36


def test_young_growth_regrows_ungrazed_and_not_under_a_herd():
    w = world(alder_copse=COPSE)
    y = w.s["parcels"]["alder_copse"]["res"]["young"]
    y["S"] = 10
    days(w, 6)
    grown = y["S"]
    assert grown > 11
    w2 = world(alder_copse=COPSE)
    y2 = w2.s["parcels"]["alder_copse"]["res"]["young"]
    y2["S"] = 10
    hid = next(iter(w2.s["herds"]))
    HOS.move(w2, "millbrook", hid, "alder_copse")
    days(w2, 6)
    assert y2["S"] == 10


def test_dead_wood_rots_slower_in_winter():
    """QA-89 (DA-24 rule E.4 for the woods): a night's rot of dead wood is slowed in winter by the share that slows the trees'
    growth (the night's `slow`); with nothing shed, summer's rot takes more."""
    summer = FO.dead({}, {"S": 10.0}, {"trees": 0.0, "year": 32.0})
    winter = FO.dead({}, {"S": 10.0}, {"trees": 0.0, "year": 32.0, "slow": 0.5})
    assert summer < winter < 10.0
    assert abs((10.0 - winter) - 0.5 * (10.0 - summer)) < 1e-3
