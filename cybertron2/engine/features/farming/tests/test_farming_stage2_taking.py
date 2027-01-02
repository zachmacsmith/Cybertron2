"""Tests from tests/test_cybertron2_stage2_taking.py that reach inside farming (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

import copy
import pytest
from cybertron2.engine import day as DY
from cybertron2.engine import verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import people as PE
from cybertron2.engine.features.wild.tests.test_cybertron2_water5_river import adults, do, fresh, morning, pulse, river, water   # noqa: F401


def _give(w, who, item, n):
    w.apply("create", w.s["people"][who]["at"], dst=w.s["people"][who]["hands"], item=item, qty=float(n), why="test")


# ---------------------------------------------------------------------- the flax strip (u3 §1.3; B35)
def test_a_small_sowing_of_flax_is_a_strip_beside_the_main_crop():
    from cybertron2.engine.features.farming import strips as STR
    from cybertron2.engine.features.farming import api as FM, state as FMS
    w = World(load_spec("cybertron2/specs/valley_s5.yaml"))
    w.s["today"] = DY.blank_today()
    pid, par = next((p, x) for p, x in sorted(w.s["parcels"].items()) if x["cover"] == "field" and FM.standing(w, p))
    h, rec, crop = FM.standing(w, pid)[0]
    holder = h or next(c["claimant"] for c in w.s["claims"].values() if tuple(c["thing"]) == ("parcel", pid))
    who = next(m for m in w.s["institutions"][holder]["members"] if w.s["people"][m]["stage"] in ("adult", "elder")) \
        if holder in w.s["institutions"] else holder
    PE.placed(w.s, who, par["node"])
    _give(w, who, "flax seed", 1.0)
    before = copy.deepcopy(rec["crop"])
    r = V.do(Here(w, who), Mind(w, who), {"do": "work", "what": "sow", "item": "flax seed", "qty": 0.3, "at": par["name"]}).text
    assert "in a strip of" in r and "of a plot" in r, r
    rec = FMS.record(FMS.field(w, pid), h)
    assert rec["crop"]["kind"] == before["kind"] and rec["crop"]["seed"] == before["seed"]   # the main crop stands
    (s,) = STR.strips(FMS.field(w, pid), h)
    assert s["crop"] == "flax" and s["area"] == pytest.approx(0.3 / 11, abs=1e-4)
    assert STR.is_strip("flax", 2.75) and not STR.is_strip("flax", 3.0)            # up to a quarter of a plot
