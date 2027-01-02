"""The capacity model's check of farming's projection (a sowing gives what the model expects). Moved from tests/test_cybertron2_capacity.py (DA-25 item 5a): it reads the projection's underscore _sowing."""

import copy
from cybertron2.capacity import levels as LVL
from cybertron2.engine.features.farming import projection as RO
from cybertron2.engine.features.farming import api as FM, farm as FMF, state as FMS
from cybertron2.engine.data import PHYSICS
from cybertron2.engine.here import Here, Mind
from cybertron2.engine import day as DY
from cybertron2.engine import verbs as V
from cybertron2.engine.world import World, load_spec


def test_a_sowing_gives_what_the_model_expects():
    spec = load_spec("cybertron2/specs/valley_s5.yaml")
    w = World(copy.deepcopy(spec))
    w.s["today"] = DY.blank_today()
    FMS.field(w.s, "long_field")["crop"] = None
    from cybertron2.engine.world import SEASONS
    w.start = (SEASONS.index("spring"), -w.d)                                       # grain's sowing window
    w.s["containers"][w.hands("Edric")]["goods"]["grain"] = float(PHYSICS["farming"]["plot_seed"])
    V.do(Here(w, "Edric"), Mind(w, "Edric"), {"do": "work", "what": "sow", "at": "Long Field", "item": "grain"}).text
    c = FMS.field(w.s, "long_field")["crop"]
    lv = LVL.LEVELS["standing"]
    fert = FMS.field(w.s, "long_field")["fertility"]
    model = RO._sowing("grain", fert, lv, FM.ground_mult(w.p, w, "long_field"), None) / (1 - FMF.fail_chance(PHYSICS["farming"], None, "grain"))
    engine = c["base"] / c["area"]
    assert model <= engine * 1.0001 and engine <= model * (1 + float(PHYSICS["master_yield"])) + 1e-6, (model, engine)
