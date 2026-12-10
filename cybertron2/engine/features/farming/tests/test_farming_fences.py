"""D4-114: a fallen fence keeps half its build; fencing is a field work. Split from tests/test_cybertron2_use_by_physics.py (DA-25
item 5a): it reads farming's underscore rule _fence; the year's wear is herding's (engine/features/herding/tests/test_herding_fences.py)."""
import copy

from cybertron2.engine.features.farming import farm as FM
from cybertron2.engine.data import FENCES
from cybertron2.engine.here import Here
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.owners import parcels as PA

SPEC = load_spec("cybertron2/specs/plenty/brookend.yaml")


def test_a_fallen_fence_mended_keeps_half_its_build():
    w = World(copy.deepcopy(SPEC))
    pid = "bk_west"
    par = w.s["parcels"][pid]
    need = PA.fence_need(par, "wood")["units"]
    par["fence"] = {"kind": "wood", "units": need, "level": 0, "built": True, "gate": "shut", "mend": 0.0, "pending": {}, "since": w.d}
    here = Here(w, "Hugh")
    w.s["containers"][here.hands]["goods"]["timber"] = 10.0
    FM._fence(here, None, "fence", pid, par["name"], here.hands, 1.0, {}, {"fence": "wood"})
    assert abs(w.s["parcels"][pid]["fence"]["units"] - FENCES["wood"]["kept"] * need) < 1e-3
