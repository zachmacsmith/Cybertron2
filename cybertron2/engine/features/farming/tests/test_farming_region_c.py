"""Region C's null arm keeping itself, its field read with farming's own records (DA-25 R5: field is no engine code's)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.farming import state as FMA


PATH = "cybertron2/specs/region_c1.yaml"


def world(path=PATH, **patch):
    s = copy.deepcopy(load_spec(path))
    s.update(patch)
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


def test_the_null_arm_has_the_same_people_and_can_keep_itself():
    w1, w0 = world(), world("cybertron2/specs/region_c0.yaml")
    assert sorted(w1.living()) == sorted(w0.living())
    assert FMA.field(w0.s, "aw_field")["crop"] and w0.s["parcels"]["bf_copse"]["res"]["wood"]["S"] >= 100
