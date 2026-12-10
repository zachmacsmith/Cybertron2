"""Tests from tests/test_cybertron2_evening.py that reach inside roads (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

from cybertron2.engine import day as DY
from cybertron2.engine.here import Here
from cybertron2.engine.world import World, load_spec


SPEC = "cybertron2/specs/combe.yaml"


def _world(**kw):
    s = load_spec(SPEC)
    s.update(kw)
    return World(s)


def test_no_sign_invents_an_act_and_a_byre_has_no_dwellers():
    import inspect
    from cybertron2.engine import signs as SG
    from cybertron2.engine.features.roads import signs as RSG             # the road's rows (roads' signs, the roads carve)
    src = inspect.getsource(SG) + inspect.getsource(RSG)
    for t in ("was heard weeping", "grey-faced and silent", "short with everyone"):
        assert t not in src                                                     # an act or a feeling the person did not choose
    w = _world()
    w.s["today"] = DY.blank_today()
    here = Here(w, "Ivo")
    byre = next(b for b, x in w.s["buildings"].items() if not x["fittings"].get("beds") and b in w.homes("Ivo"))
    texts = [f["text"] for f in __import__("cybertron2.engine.perceive", fromlist=["facts"]).facts(here)]
    assert not any(w.s["buildings"][byre]["name"] in t and ("near empty" in t or "baby crying" in t) for t in texts)
