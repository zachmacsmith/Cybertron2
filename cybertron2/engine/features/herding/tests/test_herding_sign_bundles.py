"""The sign bundles' test of calving (heard, leaving the afterbirth, and minding shows), moved into herding's folder: it calls herding's calve, which no engine code outside herding uses (DA-25 R5)."""

from cybertron2.engine import day as DY
from cybertron2.engine import perceive as PC
from cybertron2.engine.here import Here
from cybertron2.engine.features.herding import api as HO
from cybertron2.engine.world import World, load_spec
from cybertron2.engine.features.herding import state as _HESTATE   # its own module: not an interface name (DA-25 R5)


VALLEY = "cybertron2/specs/valley_s5.yaml"


def _world(weather="clear", spec=VALLEY, cold=False):
    s = load_spec(spec)
    s["weather"] = {d: weather for d in range(1, 8)}
    if cold:
        s["cold_days"] = list(range(0, 8))
    w = World(s)
    w.s["today"] = DY.blank_today()
    return w


# ---- 13. calving; 18. milking and minding
def test_calving_is_heard_and_leaves_the_afterbirth_and_minding_shows():
    w = _world()
    _HESTATE.calve(w, "millbrook", "cattle", w.d - 1)                                  # born in the night before today
    HO.watch(w, "millbrook", "cattle", w.d)
    texts = [f["text"] for f in PC.facts(Here(w, "Odo")) if "herd:cattle" in f["about"]]
    assert any("lowing low to her new calf" in t for t in texts) and any("afterbirth" in t for t in texts)
    assert any("minding the Millbrook cattle" in t for t in texts)
