"""Stage 1's test that a build act costs what is left and every act practises, moved into building's folder with the buildings tests whose helpers it uses (DA-25 item 5a)."""

from cybertron2.engine.here import Here
from cybertron2.engine import verbs as V                                     # noqa: E402
from cybertron2.engine.features.wild.tests.test_cybertron2_water5_river import adults, do, fresh, no_new_runs, pulse, river, water   # noqa: E402,F401


# ---------------------------------------------------------------------- a build act costs what is left; practice for every act
def test_a_build_act_costs_what_is_left_and_every_act_practises():
    """D2-324 (u7 §5.4): a build act on a work with little left costs 1 unit, not a flat 2; u7 §5.2: each act practises."""
    from test_cybertron2_buildings import do as bdo, world as bworld   # the buildings tests beside it (this folder)
    w = bworld()
    r = bdo(w, "Ivo", do="build", what="small room", at="Combe Moor", name="Test Hut")
    assert r.startswith("You began Test Hut"), r
    bid = next(b for b, x in w.s["buildings"].items() if x["name"] == "Test Hut")
    sk0 = float((w.s["know"]["Ivo"].get("small room") or {}).get("skill", 1.0))
    assert V.cost(Here(w, "Ivo"), {"do": "build", "what": "small room", "at": "Test Hut"}) == 2
    w.s["buildings"][bid]["unfinished"]["units_left"] = 0.6
    assert V.cost(Here(w, "Ivo"), {"do": "build", "what": "small room", "at": "Test Hut"}) == 1
    w.s["buildings"][bid]["unfinished"]["units_left"] = 4.0
    bdo(w, "Ivo", do="build", what="small room", at="Test Hut")
    sk1 = float(w.s["know"]["Ivo"]["small room"]["skill"])
    assert sk1 > sk0                                                                 # practised on an act that did not finish it
