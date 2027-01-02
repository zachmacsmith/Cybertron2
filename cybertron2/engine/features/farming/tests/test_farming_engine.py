"""Taking a field's crop without the right, its crop set with farming's own records (DA-25 R5)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine import verbs as V
from cybertron2.engine.features.farming import state as FMS
from cybertron2.engine.here import Here, Mind
from cybertron2.engine.world import World, load_spec


SPEC = load_spec("cybertron2/specs/valley_s5.yaml")


def world(**over):
    s = copy.deepcopy(SPEC)
    s.update(over)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def do(w, who, **a):
    return V.do(Here(w, who), Mind(w, who), a).text


def test_taking_without_the_right_is_theft_and_using_against_a_claim_is_seen():
    w = world()
    r = do(w, "Sibyl", do="take", item="grain", qty=1, **{"from": "Hale House"})
    assert "not yours" in r and w.s["today"]["thefts"]
    FMS.field(w.s, "long_field")["crop"]["ripe_day"] = 0
    r = do(w, "Tiffany", do="work", what="reap", at="Long Field")
    assert "Reeds also claim" in r                                       # the Hales claim it too: a dispute, seen
