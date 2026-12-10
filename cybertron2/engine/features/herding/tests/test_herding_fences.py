"""D4-114: fences wear by the year, in herding's night. Split from tests/test_cybertron2_use_by_physics.py (DA-25 item 5a): it reads
herding's underscore rule _fences; the mending half is farming's (engine/features/farming/tests/test_farming_fences.py)."""
import copy

from cybertron2.engine.features.herding import herds as HD
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import parcels as PA

SPEC = load_spec("cybertron2/specs/plenty/brookend.yaml")


def test_a_new_fence_loses_nothing_in_a_whole_year():
    w = World(copy.deepcopy(SPEC))
    pid = "bk_west"
    par = w.s["parcels"][pid]
    need = PA.fence_need(par, "wood")["units"]
    par["fence"] = {"kind": "wood", "units": need, "level": 2, "built": True, "gate": "shut", "mend": 0.0, "pending": {}, "since": w.d}
    year = w.year_days()
    for _ in range(year):                                                    # a whole year: a new fence loses nothing in it
        rec = {"herds": []}
        HD._fences(w, rec)
        w.s["day"] += 1
    assert par["fence"]["level"] == 2
