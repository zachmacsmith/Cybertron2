"""Each household's living drawn from its village's land, its holdings following from it, and the run gate's rounds
(landgen/society.py; WV-8, DV-6; design 05 §3.2)."""
import copy
import os
import sys

import pytest

from cybertron2.engine import livelihoods as LV
from cybertron2.engine.data import ITEMS
from cybertron2.landgen import society as SO, write as W

sys.path.insert(0, os.path.dirname(__file__))
import test_cybertron2_landgen as TL  # noqa: E402


@pytest.fixture(scope="module")
def made():
    s = TL.spec(households=[2, 2])
    s.update({"packs": ["wild"], "view": "beliefs"})
    return s, *W.generate(copy.deepcopy(s), people=True)


def _where(world):
    p2n = {pid: nid for nid, nd in world["nodes"].items() for pid in (nd.get("parcels") or {})}
    return {b["household"]: p2n[b["parcel"]] for b in world["buildings"].values() if (b.get("fittings") or {}).get("beds")}


def test_every_household_lives_by_a_row_its_village_affords(made):
    s, world, cells, report = made
    liv = report["living"]
    hh = {a["household"] for a in world["agents"].values() if a.get("household")}
    assert hh and set(liv["drew"]) == hh
    where = _where(world)
    for h, rows in liv["drew"].items():
        assert all(LV.ROWS[r]["status"] == "built" for r in rows)
        assert rows[0] == "cottager" or rows[0] in liv["affords"][where[h]], (h, rows)
    pins = (world.get("skills") or {}).get("households") or {}
    assert {h: p["livelihoods"] for h, p in pins.items()} == liv["drew"]          # written as the households' pins, and filled


def test_each_village_has_its_food_living_first_and_no_living_twice(made):
    _, world, _, report = made
    drew = report["living"]["drew"]
    by = {}
    for h, nid in sorted(_where(world).items()):
        by.setdefault(nid, []).append(h)
    for hs in by.values():
        firsts = [drew[h][0] for h in sorted(hs)]
        assert any(f in SO.FOOD for f in firsts)
        assert len(set(firsts) - {"cottager"}) == len([x for x in firsts if x != "cottager"])


def test_the_holdings_follow_the_living(made):
    _, world, _, report = made
    drew = report["living"]["drew"]
    mouths = {}
    for a in world["agents"].values():
        mouths[a["household"]] = mouths.get(a["household"], 0) + 1
    held = {}
    for nd in world["nodes"].values():
        for p in (nd.get("parcels") or {}).values():
            if p.get("holder"):
                held.setdefault(p["holder"], []).append(p)
    for h, rows in drew.items():
        if any(p["cover"] == "field" for p in held.get(h, [])):
            assert "farmer" in rows, (h, rows)                                   # a field held is farmed
        if "farmer" in rows and rows[0] != "farmer":
            assert any(p["cover"] == "field" for p in held.get(h, [])), h      # farming second only with a field
    for bid, b in world["buildings"].items():
        h = b.get("household")
        if (b.get("fittings") or {}).get("anvil"):
            assert drew[h][0] == "smith"
        if (b.get("fittings") or {}).get("beds"):
            assert b["fittings"]["beds"] >= mouths[h] + 1                       # a bed each and one spare (D4-86)
            food = sum(float(q) * float(ITEMS[i].get("food") or 0) for i, q in b["stock"].items())
            assert food >= mouths[h] * SO.EAT * SO.MARGIN_DAYS                   # to the first harvest and a margin
    for hid, hd in world["herds"].items():
        h = hd["holder"]
        assert drew[h][0] in ("herder", "farmer"), (hid, drew[h])
        grazing = sum(SO._grazing(p) for p in held.get(h, []))
        if drew[h][0] == "herder":
            assert hd["cows"] + hd["bulls"] + hd["young"] <= SO.HEADS_A_PLOT * grazing * SO.STOCKING + 1e-9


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
