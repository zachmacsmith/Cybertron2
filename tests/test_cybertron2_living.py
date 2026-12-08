"""Each household's living drawn from its village's land, filled, and the run gate inside the stage (landgen/living.py; WV-8 A3)."""
import copy
import os
import sys

import pytest

from cybertron2.engine import livelihoods as LV
from cybertron2.landgen import living as LIV, write as W

sys.path.insert(0, os.path.dirname(__file__))
import test_cybertron2_landgen as TL  # noqa: E402


@pytest.fixture(scope="module")
def made():
    s = TL.spec(households=[2, 2])
    s.update({"packs": ["wild"], "view": "beliefs"})
    return s, *W.generate(copy.deepcopy(s), people=True)


def test_every_household_lives_by_a_row_its_village_affords(made):
    s, world, cells, report = made
    liv = report["living"]
    hh = {a["household"] for a in world["agents"].values() if a.get("household")}
    assert hh and set(liv["drew"]) == hh
    where = {h: nid for nid, hs in LIV.villages(world).items() for h in hs}
    for h, rows in liv["drew"].items():
        assert all(LV.ROWS[r]["status"] == "built" for r in rows)
        assert rows[0] == "cottager" or rows[0] in liv["affords"][where[h]], (h, rows)
    pins = (world.get("skills") or {}).get("households") or {}
    assert {h: p["livelihoods"] for h, p in pins.items()} == liv["drew"]          # written as the households' pins, and filled


def test_each_village_has_its_food_living_first_and_no_living_twice(made):
    _, world, _, report = made
    drew = report["living"]["drew"]
    for nid, hs in LIV.villages(world).items():
        firsts = [drew[h][0] for h in hs]
        assert firsts[0] in LIV.FOOD
        assert len(set(firsts) - {"cottager"}) == len([x for x in firsts if x != "cottager"])


def test_the_run_gate_is_a_check_and_the_needs_left_unmet_are_named(made):
    _, _, _, report = made
    g = report["checks"]["run gate"]
    assert g["kind"] == "design" and set(g["detail"]) == {"refuse", "warn", "text"}
    for gap in report["living"]["gaps"]:
        assert gap["lever"] and gap["households"]


def test_a_household_stated_by_hand_keeps_its_living(made):
    s, world, _, report = made
    h = sorted(report["living"]["drew"])[0]
    s2 = copy.deepcopy(s)
    s2["skills"] = {"households": {h: {"livelihoods": ["cottager"]}}}
    w2, _, r2 = W.generate(s2, people=True)
    assert w2["skills"]["households"][h]["livelihoods"] == ["cottager"]
    assert h not in r2["living"]["rounds"][-1]["drew"]
