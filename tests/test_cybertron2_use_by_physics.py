"""D4-114: what is physically there can be used; a claim makes the use seen, it does not stop it. Beasts here can be worked (the
millstones, the plough, a pack ox) whoever holds them. Fences wearing by the year and a fallen one keeping half its build are tested in
herding's and farming's own folders (DA-25 item 5a)."""
import copy

from cybertron2.engine.features.farming import api as FM

from cybertron2.engine.features.herding import api as HU
from cybertron2.engine.here import Here
from cybertron2.engine.world import World, load_spec

SPEC = load_spec("cybertron2/specs/plenty/brookend.yaml")


def world():
    return World(copy.deepcopy(SPEC))


def test_another_households_ox_can_turn_the_millstones_and_it_is_seen():
    w = world()
    here = Here(w, "Walter")
    hid = next(iter(w.s["herds"]))
    assert not HU.own_or_free(here, hid)                                     # the Crofts' herd
    assert HU.working(here, "oxen", 1) == [hid]                          # physics: it is here, so it can be worked
    t = {"animals": {"oxen": 1}}
    assert FM.team_shortfall(here, t) == ""
    n = len(w.s["events"]) if isinstance(w.s.get("events"), list) else None
    note = FM.beasts_note(here, t)
    assert "which the Crofts hold" in note
    crofts = Here(w, "Hugh")
    assert FM.beasts_note(crofts, t) == ""                                    # one's own: nothing to note
