"""Package C's test of whose herd a finder knows, moved into herding's folder: it calls herding's whose_herd, which no engine code outside herding uses (DA-25 R5)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.features.herding import api as HG
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.herding import road as _HEROAD   # its own module: not an interface name (DA-25 R5)


SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(roads=None, **patch):
    s = copy.deepcopy(SPEC)
    if roads is not None:
        s["roads"] = roads
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def test_a_finder_knows_its_own_beasts_and_its_neighbours_but_not_strangers():
    w = world()
    hid = "cattle"
    holder = w.claims_on(("herd", hid))[0]["claimant"]
    own = next(n for n in w.living() if holder in (n, w.household_of(n)))
    assert "your own" in _HEROAD.whose_herd(w, own, hid)
    neighbour = next(n for n in w.living() if w.at(n) == w.at(own) and holder not in (n, w.household_of(n)))
    assert "You know them" in _HEROAD.whose_herd(w, neighbour, hid)
    stranger = next(n for n in w.living() if w.at(n) != w.at(own))
    assert "cannot tell" in _HEROAD.whose_herd(w, stranger, hid)
