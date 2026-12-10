"""Tests from tests/test_cybertron2_stage1_basis.py that reach inside wild (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

from cybertron2.engine.here import Here, Mind
from cybertron2.engine.features.wild import notices as WNO
from tests.test_cybertron2_water5_river import adults, do, fresh, no_new_runs, pulse, river, water   # noqa: E402,F401
from cybertron2.engine.features.wild import riverside as WRS


def test_the_edge_reaches_a_run_where_the_water_holds_no_resident_fish(river, monkeypatch):
    """Q-79 bug 1: hand fishing was refused at a run with no resident fish ("there is no fish at ...")."""
    no_new_runs(monkeypatch)
    w = fresh(river)
    node = "Saltwell"
    pid = water(w, node)
    w.s["parcels"][pid]["res"].pop("fish", None)
    w.s["parcels"][pid]["res"]["shallows"]["S"] = 0.0                               # the edge draws the shallows (u1 §2, stage 2)
    who = adults(w, node)[0]
    r = do(w, who, {"do": "gather", "what": "fish by hand", "at": w.s["parcels"][pid]["name"]})
    assert r.startswith("Refused") and "fished out for now, and nothing is running" in r   # no run: the water's own reason
    pulse(w, node, kind="eel", n=400.0)
    assert WRS.run_here(w, node, pid)
    r = do(w, who, {"do": "gather", "what": "fish by hand", "at": w.s["parcels"][pid]["name"]})
    assert not r.startswith("Refused"), r


def test_a_trap_set_turns_up_no_antler(river):
    """u2 §6 fault 15: water acts read the hunt's finds (antler, a cat); set gear in water reads the water's own rows."""
    w = fresh(river)
    node = "Saltwell"
    pid = water(w, node)
    who = adults(w, node)[0]
    for n in range(30):
        out = WNO.work_notices(Here(w, who), Mind(w, who), "trap in water", pid)
        assert "antler" not in out and "cat" not in out
