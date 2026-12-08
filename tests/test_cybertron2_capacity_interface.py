"""The capacity interface (DV-10; design 07 A4; cybertron2/capacity/interface.py): the generator asks capacity only through it, and
what stands behind it gives the numbers the generator has always sized and checked worlds by."""
import ast
import copy
import pathlib

import pytest

from cybertron2.capacity import interface as CI
from cybertron2.engine import capacity as C
from cybertron2.engine.world import World, load_spec

GENERATOR = ("cybertron2/landgen", "cybertron2/peoplegen")


def _imports(path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            yield from (f"{node.module}.{a.name}" for a in node.names)
        elif isinstance(node, ast.Import):
            yield from (a.name for a in node.names)


def test_the_generator_asks_capacity_only_through_its_interface():
    bad = []
    for root in GENERATOR:
        for f in sorted(pathlib.Path(root).rglob("*.py")):
            for name in _imports(f):
                inside = name.startswith("cybertron2.capacity") and name != "cybertron2.capacity.interface"
                if inside or name.startswith("cybertron2.engine.capacity") or name == "cybertron2.engine.capacity":
                    bad.append(f"{f}: {name}")
    assert not bad, bad


@pytest.fixture(scope="module")
def w():
    return World(copy.deepcopy(load_spec("cybertron2/specs/wide_s7.yaml")))


def test_a_hearths_year_is_the_seasons_cold_nights_and_the_rest(w):
    assert CI.need_over("heat", CI.year_colds(w), w.p) == pytest.approx(C.hearth_heat(w))
    assert CI.year_colds({"season_days": 8}) == [1.0] * 8 + [0.0] * 24
    assert CI.need_over("food", CI.year_colds(w), w.p) == pytest.approx(w.year_days() * float(w.p["ration"]))


def test_what_a_place_keeps_is_its_parcels_a_year_against_its_needs(w):
    for nid in w.s["nodes"]:
        k = CI.keeps(w, nid)
        pars = [p for p in w.s["parcels"].values() if p["node"] == nid]
        assert k["a_year"]["food"] == pytest.approx(sum(CI.parcel_a_year(p)["food"] for p in pars), abs=0.06)
        assert k["a_year"]["heat"] == pytest.approx(sum(CI.parcel_a_year(p)["heat"] for p in pars), abs=0.06)
        assert k["keeps"] == min(k["people"].values()) and k["binds"] in CI.NEEDS


def test_a_unit_of_land_gives_what_a_parcel_of_it_gives():
    assert CI.land_a_year("field", 3)["food"] == 3 * CI.land_a_year("field")["food"] > 0
    wood = CI.land_a_year("wood")
    assert wood["food"] > 0 and wood["heat"] > 0 and CI.land_a_year("wood", wood="scrub")["heat"] < wood["heat"]
    with pytest.raises(KeyError):
        CI.land_a_year("moor")
