"""A lake of a stated area, made on the drained land with its place on its shore (landgen/lakes.py; WV-8, design 04 §3.2.4)."""
import contextlib
import copy
import io

import numpy as np
import pytest

from cybertron2.landgen import lakes as LK, settle as ST, statement as SM, write as W
from cybertron2.specs import make_water_worlds as WW


def test_a_lake_is_stated_by_its_area_not_laid_as_a_bowl():
    s = WW.lake_spec(11)
    s["generate"]["features"][0] = {"kind": "lake", "name": "the_mere", "at": [0.5, 0.5], "r": 0.07}
    assert any("stated by its area" in f for f in SM.check(s))
    s["generate"]["features"][0] = {"kind": "lake", "name": "the_mere", "area_km2": 2.0, "near": "Meresby", "shape": "round"}
    assert any(".shape: not a setting of a stated lake" in f for f in SM.check(s))


def test_a_lake_near_a_place_with_no_position_needs_the_place_on_it():
    s = WW.lake_spec(11)
    pin = s["generate"]["places"]["Meresby"]
    del pin["at"]
    pin["on"] = "river"
    assert any("must be sited on it" in f for f in SM.check(s))
    pin["on"] = "lake"
    assert SM.check(s) == []


@pytest.fixture(scope="module")
def lake_world():
    s = WW.lake_spec(11)
    with contextlib.redirect_stdout(io.StringIO()):
        world, cells, report = W.generate(copy.deepcopy(s), people=False)
    return s, world, cells, report


def test_the_lake_is_made_at_its_area_and_the_place_sits_on_its_shore(lake_world):
    s, world, cells, report = lake_world
    assert not report["refused"]
    made = [e for e in report["_creation"] if e["event"] == "lake made"]
    assert made and made[-1]["name"] == "the_mere"
    want = s["generate"]["features"][0]["area_km2"]
    assert LK.BAND[0] * want <= made[-1]["area_km2"] <= LK.BAND[1] * want
    assert made[-1]["cut_max_m"] <= 6.0 and made[-1]["open_shore"] <= LK.BANK_LOW_MAX
    node = WW.node_of(world, "Meresby")
    x, y = world["nodes"][node]["xy"]
    lake = np.asarray(cells["lake"])
    d = np.hypot(np.asarray(cells["x"])[lake] - x, np.asarray(cells["y"])[lake] - y)
    assert d.min() <= 0.7                                                  # on the shore: within 4 cells of 150 m


def test_a_lake_the_land_cannot_hold_is_refused_by_name():
    s = WW.lake_spec(11)
    s["generate"]["features"][0]["area_km2"] = 400.0
    with pytest.raises(ST.Refused, match="the_mere: no lake of about 400 km"):
        with contextlib.redirect_stdout(io.StringIO()):
            W.generate(copy.deepcopy(s), people=False)
