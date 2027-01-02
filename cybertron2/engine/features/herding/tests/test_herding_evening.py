"""Tests from tests/test_cybertron2_evening.py that reach inside herding (its own modules, tables or underscore rules), moved into its folder by function with the helpers they need (DA-25 item 5a)."""

from cybertron2.engine import tags as TG, verbs as V
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.features.herding import state as HO
from cybertron2.engine.features.herding import api as HG, herds as HGH
from cybertron2.engine.world import World, load_spec


SPEC = "cybertron2/specs/combe.yaml"


def _world(**kw):
    s = load_spec(SPEC)
    s.update(kw)
    return World(s)


def test_split_herds_get_their_own_tags_and_a_name_is_known_to_the_household():
    w = _world(tags=True)
    h1 = next(iter(w.s["herds"]))
    assert w.s["herds"][h1]["name"].endswith("(H1)")
    new = HO.break_off(w, w.s["herds"][h1]["node"], h1, {"cows": 1})
    assert w.s["herds"][new]["tag"] == "H2" and w.s["herds"][new]["name"].endswith("(H2)")
    here = Here(w, "Ivo")
    assert HG.herd_meant(here, "H2") == new and HG.herd_meant(here, "the herd (H1)") == h1
    out = V.do(here, Mind(w, "Ivo"), {"do": "name", "thing": "H2", "as": "the Brook strays"}).text
    assert out.startswith("You named H2") and TG.names_of(w, "Margery").get("H2") == "the Brook strays"
    assert HG.herd_meant(Here(w, "Margery"), "the Brook strays") == new
    assert TG.render(w, "Margery", "cows on the Common (H2)") == "cows on the Common (H2: the Brook strays)"
    h = w.s["herds"][h1]
    HO.part(w, h["node"], h1, new, {r: int(h.get(r, 0)) for r in HO.ROLES}, float(h.get("in_milk", 0.0)))   # all driven into H2
    assert HG.herd_meant(Here(w, "Ivo"), "the Hobb cattle") == new                      # by name, the group that has beasts in it


def test_groups_that_are_no_more_leave_the_list_of_ones_beasts():
    w = _world(tags=True)
    h1 = next(iter(w.s["herds"]))
    node = w.s["herds"][h1]["node"]
    new = HO.break_off(w, node, h1, {"cows": 1})
    HGH.remember(w, "Ivo", new, "saw")
    HGH.remember(w, "Ivo", h1, "saw")
    assert set(w.s["mind"]["Ivo"]["beasts"]) == {h1, new}
    HO.merge(w, node, h1, new)                                                  # it rejoined: no beasts left in the group
    HGH.remember(w, "Ivo", h1, "saw")
    assert set(w.s["mind"]["Ivo"]["beasts"]) == {h1}
