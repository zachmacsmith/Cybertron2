"""Sowing, ripening, reaping and rot of a field's crop, its crop read with farming's own records (DA-25 R5: field is no engine code's)."""

import copy
from cybertron2.engine import day as DY
from cybertron2.engine import verbs as V
from cybertron2.engine.features.farming import api as FM, state as FMS
from cybertron2.engine import night as NT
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


def test_farming_sow_ripen_reap_and_rot():
    w = world()
    FMS.field(w.s, "brook_field")["crop"] = None
    w.s["containers"][w.hands("Hamo")]["goods"]["grain"] = 6
    from cybertron2.engine.world import SEASONS
    w.start = (SEASONS.index("spring"), -w.d)
    assert do(w, "Hamo", do="work", what="sow", at="Brook Field", item="grain").startswith("You sowed")
    c = FMS.field(w.s, "brook_field")["crop"]
    assert c["lying"] and c["ripe_day"] == w.d + FM.grow_days(w.year_days(), "grain")   # spring: a full season's growth (D4-106)
    for _ in range(FM.grow_days(w.year_days(), "grain")):
        NT.fields_night(w)
        w.s["day"] += 1
    c = FMS.field(w.s, "brook_field")["crop"]
    assert c["progress"] == 1.0 and abs(c["quality"] - 1.0) < 1e-9 and w.d >= c["ripe_day"]
    left = c["left"]
    w.s["day"] = c["ripe_day"] + c["window"]
    NT.fields_night(w)
    assert FMS.field(w.s, "brook_field")["crop"]["left"] < left          # rotting after the window (D2-12)
